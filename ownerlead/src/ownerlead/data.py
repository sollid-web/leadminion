"""Loads the synthetic listing files; the one place a real, permitted source would plug in."""
from __future__ import annotations

import json
from pathlib import Path

from .models import Listing

DEFAULT_PATH = Path(__file__).resolve().parents[2] / "data" / "listings.json"


def load_listings(path: str | Path | None = None, city: str | None = None) -> list[Listing]:
    items = [Listing(**row) for row in json.loads(Path(path or DEFAULT_PATH).read_text())]
    return [x for x in items if city is None or x.city.lower() == city.lower()]
