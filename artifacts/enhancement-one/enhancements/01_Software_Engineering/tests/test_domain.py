import pytest
from rescue_dashboard.domain import (
    rescue_query,
    matches,
    update_shortlist,
    display,
    coordinates,
    breed_counts,
    clean_ids,
)
from rescue_dashboard.repository import FixtureRepository


@pytest.mark.parametrize(
    "category,expected",
    [("water", [1, 2, 8]), ("mountain", [3, 4, 12]), ("disaster", [3, 5, 6, 12])],
)
def test_filters(category, expected):
    assert [r["animal_id"] for r in FixtureRepository().read(category)] == [
        f"DEMO{i:03}" for i in expected
    ]


@pytest.mark.parametrize("category", ["water", "mountain", "disaster"])
def test_boundaries(category):
    q = rescue_query(category)
    r = {
        "animal_type": "Dog",
        "breed": q["breed"]["$regex"].split("|")[0].replace("\\", ""),
        "sex_upon_outcome": q["sex_upon_outcome"],
    }
    low, high = q["age_upon_outcome_in_weeks"].values()
    for age in (low, high):
        assert matches({**r, "age_upon_outcome_in_weeks": age}, category)
    for age in (low - 1, high + 1, None, "52", True, float("nan")):
        assert not matches({**r, "age_upon_outcome_in_weeks": age}, category)
    for key, val in [
        ("animal_type", "Cat"),
        ("sex_upon_outcome", "Spayed Female"),
        ("breed", None),
        ("breed", "Poodle"),
    ]:
        assert not matches({**r, "age_upon_outcome_in_weeks": low, key: val}, category)


@pytest.mark.parametrize("bad", ["anything", None, {}, [], 42])
def test_bad_category(bad):
    with pytest.raises(ValueError):
        rescue_query(bad)


def test_reset():
    repo = FixtureRepository()
    assert repo.read("reset") == repo.read("all") and len(repo.read()) == 12


def test_shortlist():
    available = {r["id"]: r for r in FixtureRepository().read()}
    a, b = "str:demo-01", "str:demo-08"
    ids, _ = update_shortlist("add", [], a, available)
    ids, _ = update_shortlist("add", ids, b, available)
    assert ids == [a, b]
    assert update_shortlist("add", ids, a, available) == (
        ids,
        "This animal is already in the shortlist.",
    )
    ids, _ = update_shortlist("remove", ids, a, available)
    assert ids == [b]
    assert update_shortlist("remove", ids, a, available)[0] == ids
    assert update_shortlist("clear", ids, None, available)[0] == []


@pytest.mark.parametrize("bad", [None, "", {}, 42, "str:missing", {"$ne": None}])
def test_empty_invalid_selection(bad):
    assert update_shortlist("add", [], bad, {"str:a": {}}, [])[0] == []


def test_tampered_state_and_hidden_selection():
    available = {"str:a": {}, "str:b": {}}
    assert clean_ids({"id": "str:a"}) == []
    assert update_shortlist(
        "refresh", ["str:a", "str:a", "str:missing", None], None, available
    )[0] == ["str:a"]
    assert update_shortlist("add", [], "str:a", available, ["str:b"])[0] == []
    assert update_shortlist("add", [], "str:a", available, ["str:b", "str:a"])[0] == [
        "str:a"
    ]


@pytest.mark.parametrize(
    "value", [None, "", "  ", float("nan"), float("inf"), [], {}, True]
)
def test_missing(value):
    assert display(value) == "Unknown"


def test_counts_zero():
    assert display(0) == "0"
    assert breed_counts([{"breed": "Lab"}, {"breed": "Lab"}, {}]) == {
        "Lab": 2,
        "Unknown": 1,
    }
    assert breed_counts([]) == {}


@pytest.mark.parametrize(
    "lat,lon,expected",
    [
        (0, 0, [0.0, 0.0]),
        ("30", "-97", [30.0, -97.0]),
        (91, 0, None),
        (0, -181, None),
        (None, 0, None),
        (float("nan"), 0, None),
        (True, 0, None),
    ],
)
def test_locations(lat, lon, expected):
    assert coordinates({"location_lat": lat, "location_long": lon}) == expected


def test_shortlist_capacity_and_deleted_record():
    available = {f"str:a{i}": {} for i in range(21)}
    ids = list(available)[:20]
    result, message = update_shortlist("add", ids, "str:a20", available)
    assert result == ids and "20 animals" in message
    del available[ids[0]]
    assert update_shortlist("refresh", ids, None, available)[0] == ids[1:]
