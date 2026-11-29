from unittest.mock import MagicMock
import pytest
from bson import ObjectId
from pymongo.errors import ConnectionFailure, OperationFailure, InvalidURI
from rescue_dashboard.config import Settings
from rescue_dashboard.repository import (
    MongoRepository,
    FixtureRepository,
    DataUnavailable,
    normalize,
)
from rescue_dashboard.app import create_app
from rescue_dashboard.callbacks import load_table, process_shortlist
from rescue_dashboard.presentation import chart, animal_map, comparison


def test_config(monkeypatch):
    monkeypatch.delenv("MONGODB_URI", raising=False)
    monkeypatch.setenv("RESCUE_DEMO", "0")
    with pytest.raises(ValueError, match="Set MONGODB_URI"):
        Settings.from_env()
    monkeypatch.setenv("RESCUE_DEMO", "1")
    assert Settings.from_env().demo
    assert "private-value" not in repr(Settings(mongo_uri="private-value"))


@pytest.mark.parametrize(
    "key,value",
    [
        ("RESCUE_DEMO", "true"),
        ("MONGODB_DATABASE", "bad/name"),
        ("MONGODB_COLLECTION", "$bad"),
        ("MONGODB_TIMEOUT_MS", "0"),
        ("MONGODB_TIMEOUT_MS", "invalid"),
    ],
)
def test_bad_config(monkeypatch, key, value):
    monkeypatch.setenv("RESCUE_DEMO", "1")
    monkeypatch.setenv(key, value)
    with pytest.raises(ValueError):
        Settings.from_env()


def test_normalize():
    oid = ObjectId()
    r = normalize(
        [
            {
                "_id": oid,
                "name": " A ",
                "private_note": "hidden",
                "breed": {},
                "age_upon_outcome_in_weeks": 0,
            }
        ]
    )[0]
    assert r["id"] == "oid:" + str(oid) and "private_note" not in r
    assert (
        r["name"] == "A" and r["breed"] is None and r["age_upon_outcome_in_weeks"] == 0
    )
    rows = normalize([{"_id": 1}, {"_id": "1"}])
    assert rows[0]["id"] != rows[1]["id"]


@pytest.mark.parametrize(
    "docs", [[{}], [{"_id": None}], [{"_id": "$bad"}], [{"_id": "a"}, {"_id": "a"}]]
)
def test_bad_ids(docs):
    with pytest.raises(DataUnavailable):
        normalize(docs)


@pytest.mark.parametrize(
    "error", [ConnectionFailure("private-value"), OperationFailure("private-value")]
)
def test_db_failure(error):
    factory = MagicMock()
    client = factory.return_value
    collection = client.__getitem__.return_value.__getitem__.return_value
    collection.find.side_effect = error
    repo = MongoRepository(Settings("mongodb://localhost"), factory)
    for _ in range(2):
        rows, msg = load_table(repo, "water")
        assert (
            rows == [] and "Database unavailable" in msg and "private-value" not in msg
        )
    factory.assert_called_once()
    repo.close()
    client.close.assert_called_once()


def test_bad_uri():
    with pytest.raises(DataUnavailable) as err:
        MongoRepository(
            Settings("bad"), MagicMock(side_effect=InvalidURI("private-value"))
        )
    assert "private-value" not in str(err.value)


def test_mongo_query_empty():
    factory = MagicMock()
    collection = factory.return_value.__getitem__.return_value.__getitem__.return_value
    collection.find.return_value = []
    repo = MongoRepository(Settings("mongodb://localhost"), factory)
    assert repo.read("water") == []
    assert collection.find.call_args.args[0]["age_upon_outcome_in_weeks"] == {
        "$gte": 26,
        "$lte": 156,
    }
    assert "No animals match" in load_table(repo, "water")[1]


def test_server_values_filter_persistence_sorting():
    repo = FixtureRepository()
    rows = repo.read()
    key = rows[0]["id"]
    ids, msg, component, options = process_shortlist(
        repo, "add", [], [key], [{"id": key, "name": "forged"}], "all", None
    )
    assert ids == [key] and "forged" not in str(component) and "River" in str(component)
    assert (
        process_shortlist(
            repo, "refresh", ids, [], repo.read("mountain"), "mountain", None
        )[0]
        == ids
    )
    assert (
        process_shortlist(repo, "add", [], [key], [{"id": key}], "mountain", None)[0]
        == []
    )
    assert process_shortlist(repo, "add", [], [key], list(reversed(rows)), "all", None)[
        0
    ] == [key]


def test_outage_shortlist():
    repo = MagicMock()
    repo.read.side_effect = DataUnavailable("Database unavailable.")
    assert process_shortlist(repo, "add", ["str:a"], ["str:b"], [], "all", None)[0] == [
        "str:a"
    ]
    assert process_shortlist(repo, "remove", ["str:a"], [], [], "all", "str:a")[0] == []
    repo.reset_mock()
    assert process_shortlist(repo, "clear", ["str:a"], [], [], "all", None)[0] == []
    repo.read.assert_not_called()


def test_presentation():
    rows = FixtureRepository().read()
    assert sum(chart(rows)["data"][0]["values"]) == 12 and chart([])["data"] == []
    assert "No animals" in str(animal_map([], None))
    assert "Location unavailable" in str(animal_map(rows, "str:demo-12"))
    row = rows[0]
    assert animal_map(list(reversed(rows)), row["id"]).center == [
        row["location_lat"],
        row["location_long"],
    ]
    assert "Select a visible" in str(animal_map(rows, "str:missing"))
    assert "Unknown" in str(comparison(["str:demo-07"], {r["id"]: r for r in rows}))


def test_http_callback():
    app = create_app(Settings(demo=True), FixtureRepository())
    client = app.server.test_client()
    for url in ("/", "/_dash-layout", "/_dash-dependencies"):
        assert client.get(url).status_code == 200
    key = next(k for k in app.callback_map if "data-status" in k)
    outputs = [
        {"id": o.component_id, "property": o.component_property}
        for o in app.callback_map[key]["output"]
    ]
    r = client.post(
        "/_dash-update-component",
        json={
            "output": key,
            "outputs": outputs,
            "inputs": [
                {"id": "rescue", "property": "value", "value": "water"},
                {"id": "reload", "property": "n_clicks", "value": 0},
            ],
            "state": [],
            "changedPropIds": ["rescue.value"],
        },
    )
    assert r.status_code == 200
    assert len(r.get_json()["response"]["animals"]["data"]) == 3
    assert r.get_json()["response"]["animals"]["selected_row_ids"] == []
