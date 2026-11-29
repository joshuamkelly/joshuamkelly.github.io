"""Opt-in, read-only integration test using a known test collection."""

import os
import pytest
from rescue_dashboard.config import Settings
from rescue_dashboard.repository import MongoRepository
from rescue_dashboard.domain import matches


@pytest.mark.integration
@pytest.mark.skipif(
    not os.getenv("RESCUE_TEST_MONGODB_URI"), reason="No live test MongoDB URI supplied"
)
def test_live_reads():
    repo = MongoRepository(
        Settings(
            os.environ["RESCUE_TEST_MONGODB_URI"],
            os.getenv("RESCUE_TEST_DATABASE", "aac_test"),
            os.getenv("RESCUE_TEST_COLLECTION", "animals"),
        )
    )
    try:
        rows = repo.read()
        assert rows, "Supply a known nonempty test collection."
        for category in ("water", "mountain", "disaster"):
            assert {r["id"] for r in repo.read(category)} == {
                r["id"] for r in rows if matches(r, category)
            }
    finally:
        repo.close()
