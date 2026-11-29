"""Environment configuration without embedded credentials."""

import os
import re
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Settings:
    mongo_uri: str = field(default="", repr=False)
    database: str = "aac"
    collection: str = "animals"
    timeout_ms: int = 3000
    demo: bool = False

    @classmethod
    def from_env(cls):
        mode = os.getenv("RESCUE_DEMO", "0")
        if mode not in ("0", "1"):
            raise ValueError("RESCUE_DEMO must be 0 or 1.")
        uri = os.getenv("MONGODB_URI", "")
        if mode == "0" and not uri.startswith(("mongodb://", "mongodb+srv://")):
            raise ValueError("Set MONGODB_URI or use RESCUE_DEMO=1 for synthetic data.")
        database = os.getenv("MONGODB_DATABASE", "aac")
        collection = os.getenv("MONGODB_COLLECTION", "animals")
        if not all(
            re.fullmatch(r"[A-Za-z0-9_-]{1,64}", s) for s in (database, collection)
        ):
            raise ValueError(
                "Database and collection names must use letters, numbers, underscores, or hyphens."
            )
        try:
            timeout = int(os.getenv("MONGODB_TIMEOUT_MS", "3000"))
            if not 100 <= timeout <= 30000:
                raise ValueError
        except ValueError:
            raise ValueError(
                "MONGODB_TIMEOUT_MS must be between 100 and 30000."
            ) from None
        return cls(uri, database, collection, timeout, mode == "1")
