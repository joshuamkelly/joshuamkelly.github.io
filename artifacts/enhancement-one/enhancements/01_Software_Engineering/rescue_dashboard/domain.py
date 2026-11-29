"""Rescue criteria and comparison rules, independent of Dash and MongoDB."""

import math
import re
from collections import Counter
from datetime import date, datetime

FIELDS = {
    "animal_id": "Animal ID",
    "name": "Name",
    "animal_type": "Animal type",
    "breed": "Breed",
    "age_upon_outcome_in_weeks": "Age in weeks",
    "sex_upon_outcome": "Sex",
    "color": "Color",
    "outcome_type": "Outcome",
    "date_of_birth": "Date of birth",
    "location_lat": "Latitude",
    "location_long": "Longitude",
}
PRESETS = {
    "water": (
        ["Labrador Retriever", "Chesapeake Bay Retriever", "Newfoundland"],
        "Intact Female",
        26,
        156,
    ),
    "mountain": (
        [
            "German Shepherd",
            "Alaskan Malamute",
            "Old English Sheepdog",
            "Siberian Husky",
            "Rottweiler",
        ],
        "Intact Male",
        26,
        156,
    ),
    "disaster": (
        [
            "Doberman Pinscher",
            "German Shepherd",
            "Golden Retriever",
            "Bloodhound",
            "Rottweiler",
        ],
        "Intact Male",
        20,
        300,
    ),
}
MAX_SHORTLIST = 20


def rescue_query(category):
    if category in ("all", "reset"):
        return {}
    if not isinstance(category, str) or category not in PRESETS:
        raise ValueError("Choose a listed rescue category.")
    breeds, sex, low, high = PRESETS[category]
    return {
        "animal_type": "Dog",
        "breed": {"$regex": "|".join(map(re.escape, breeds)), "$options": "i"},
        "sex_upon_outcome": sex,
        "age_upon_outcome_in_weeks": {"$gte": low, "$lte": high},
    }


def matches(record, category):
    query = rescue_query(category)
    if not query:
        return True
    age = record.get("age_upon_outcome_in_weeks")
    return (
        record.get("animal_type") == "Dog"
        and record.get("sex_upon_outcome") == query["sex_upon_outcome"]
        and isinstance(age, (int, float))
        and not isinstance(age, bool)
        and query["age_upon_outcome_in_weeks"]["$gte"]
        <= age
        <= query["age_upon_outcome_in_weeks"]["$lte"]
        and isinstance(record.get("breed"), str)
        and re.search(query["breed"]["$regex"], record["breed"], re.I) is not None
    )


def scalar(value):
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float)):
        return value if math.isfinite(value) else None
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    return value.strip() if isinstance(value, str) and value.strip() else None


def display(value):
    value = scalar(value)
    return "Unknown" if value is None else str(value)


def valid_id(value):
    return (
        isinstance(value, str)
        and re.fullmatch(
            r"(?:oid:[0-9a-f]{24}|str:[A-Za-z0-9_-]{1,100}|int:-?[0-9]{1,20})", value
        )
        is not None
    )


def clean_ids(value):
    if not isinstance(value, list):
        return []
    return list(dict.fromkeys(x for x in value[:100] if valid_id(x)))[:MAX_SHORTLIST]


def update_shortlist(action, stored, selected, available, visible_ids=None):
    """Resolve browser IDs against trusted records. Never trust browser attributes."""
    ids = [x for x in clean_ids(stored) if x in available]
    if action == "clear":
        return [], "Shortlist cleared."
    if action == "remove":
        if not valid_id(selected) or selected not in ids:
            return ids, "Choose an animal currently in the shortlist."
        return [x for x in ids if x != selected], "Animal removed."
    if action == "add":
        if (
            not valid_id(selected)
            or selected not in available
            or (visible_ids is not None and selected not in visible_ids)
        ):
            return ids, "Select a current visible animal before adding it."
        if selected in ids:
            return ids, "This animal is already in the shortlist."
        if len(ids) >= MAX_SHORTLIST:
            return (
                ids,
                f"The shortlist holds {MAX_SHORTLIST} animals. Remove one first.",
            )
        return ids + [selected], "Animal added."
    return ids, (
        "Unavailable or invalid entries were removed." if ids != stored else ""
    )


def breed_counts(rows):
    return dict(sorted(Counter(display(r.get("breed")) for r in rows).items()))


def coordinates(record):
    try:
        lat, lon = record.get("location_lat"), record.get("location_long")
        if isinstance(lat, bool) or isinstance(lon, bool):
            return None
        lat, lon = float(lat), float(lon)
        return (
            [lat, lon]
            if math.isfinite(lat)
            and math.isfinite(lon)
            and -90 <= lat <= 90
            and -180 <= lon <= 180
            else None
        )
    except (TypeError, ValueError):
        return None
