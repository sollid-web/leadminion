"""Typed records shared by the baseline, the model path and the evaluation."""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel

PosterType = Literal["owner", "agent", "unclear"]


class Listing(BaseModel):
    """One listing. All data in data/listings.json is synthetic."""

    id: str
    city: str
    title: str
    description: str
    price: int
    days_listed: int
    price_reduced: bool = False
    contact_name: str
    contact_phone: str
    label: PosterType  # hand-labelled ground truth


class Verdict(BaseModel):
    id: str
    poster_type: PosterType
    evidence: str


class BatchResult(BaseModel):
    verdicts: list[Verdict]
