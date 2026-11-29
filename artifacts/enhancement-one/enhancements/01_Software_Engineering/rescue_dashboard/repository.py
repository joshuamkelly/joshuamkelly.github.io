"""Read-only access to the configured collection and explicit fixture mode."""

import json
from pathlib import Path
from bson import ObjectId
from pymongo import MongoClient
from pymongo.errors import PyMongoError
from .domain import FIELDS, matches, rescue_query, scalar, valid_id


class DataUnavailable(RuntimeError):
    pass


def normalize(documents):
    records = []
    seen = set()
    for doc in documents:
        raw = doc.get("_id")
        if isinstance(raw, ObjectId):
            key = "oid:" + str(raw)
        elif isinstance(raw, str):
            key = "str:" + raw
        elif isinstance(raw, int) and not isinstance(raw, bool):
            key = "int:" + str(raw)
        else:
            raise DataUnavailable(
                "A record has a missing or unsupported database ID. Correct the data and reload."
            )
        if not valid_id(key) or key in seen:
            raise DataUnavailable(
                "Records contain invalid or duplicate database IDs. Correct the data and reload."
            )
        seen.add(key)
        records.append({"id": key, **{k: scalar(doc.get(k)) for k in FIELDS}})
    return records


class MongoRepository:
    def __init__(self, settings, client_factory=MongoClient):
        self.client = None
        try:
            self.client = client_factory(
                settings.mongo_uri,
                serverSelectionTimeoutMS=settings.timeout_ms,
                connectTimeoutMS=settings.timeout_ms,
                socketTimeoutMS=settings.timeout_ms,
            )
            self.collection = self.client[settings.database][settings.collection]
        except (PyMongoError, ValueError, TypeError):
            self.close()
            raise DataUnavailable(
                "Database configuration is invalid. Check the connection settings."
            ) from None

    def read(self, category="all"):
        query = rescue_query(category)
        try:
            return normalize(list(self.collection.find(query)))
        except PyMongoError:
            raise DataUnavailable(
                "Database unavailable. Check the connection and read permission, then click Reload data."
            ) from None

    def close(self):
        if self.client is not None:
            self.client.close()


class FixtureRepository:
    """Synthetic examples only. Never a silent fallback for a failed database."""

    def __init__(self, records=None):
        if records is None:
            records = json.loads(
                (
                    Path(__file__).parent.parent / "data" / "demo_animals.json"
                ).read_text()
            )
        self.records = records

    def read(self, category="all"):
        rescue_query(category)
        return normalize([r for r in self.records if matches(r, category)])

    def close(self):
        pass
