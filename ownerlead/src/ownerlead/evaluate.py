"""Repeated-run evaluation against hand labels. Records failures instead of hiding them."""
from __future__ import annotations

import time
from dataclasses import asdict, dataclass, field
from typing import Callable

from .classify import Classifier
from .models import Listing


@dataclass
class BatchRecord:
    repeat: int
    batch: int
    seconds: float
    ok: bool
    error: str = ""
    correct: int = 0
    answered: int = 0
    expected: int = 0
    wrong: list[str] = field(default_factory=list)
    verdicts: list[dict] = field(default_factory=list)  # raw model verdicts, for offline rescoring
    meta: dict = field(default_factory=dict)  # attempts, replies, rejected ids (diagnostics)


def chunks(items: list[Listing], size: int) -> list[list[Listing]]:
    return [items[i : i + size] for i in range(0, len(items), size)]


def evaluate(
    classify: Classifier,
    listings: list[Listing],
    repeats: int = 1,
    batch_size: int = 5,
    pause: float = 0.0,
    sleep: Callable[[float], None] = time.sleep,
    on_batch: Callable[[BatchRecord, list[BatchRecord]], None] | None = None,
) -> dict:
    labels = {x.id: x.label for x in listings}
    records: list[BatchRecord] = []
    for r in range(repeats):
        for b, batch in enumerate(chunks(listings, batch_size)):
            rec = BatchRecord(repeat=r, batch=b, seconds=0.0, ok=False, expected=len(batch))
            t0 = time.time()
            try:
                result = classify(batch)
                ids = {x.id for x in batch}
                for v in result.verdicts:
                    if v.id in ids:
                        rec.verdicts.append(v.model_dump())
                        rec.answered += 1
                        if v.poster_type == labels[v.id]:
                            rec.correct += 1
                        else:
                            rec.wrong.append(f"{v.id}:{v.poster_type}!={labels[v.id]}")
                rec.meta = dict(getattr(classify, "last_meta", {}) or {})
                rec.ok = rec.answered == rec.expected
                if not rec.ok:
                    rec.error = f"incomplete: answered {rec.answered} of {rec.expected} (no verdict recorded for the rest)"
            except Exception as exc:  # recorded, never swallowed silently
                rec.error = f"{type(exc).__name__}: {str(exc)[:200]}"
            rec.seconds = round(time.time() - t0, 1)
            records.append(rec)
            if on_batch:
                on_batch(rec, records)
            if pause:
                sleep(pause)
    return summarize(records)


def summarize(records: list[BatchRecord]) -> dict:
    total_expected = sum(x.expected for x in records)
    return {
        "batches": len(records),
        "batches_ok": sum(x.ok for x in records),
        "listings_expected": total_expected,
        "listings_answered": sum(x.answered for x in records),
        "listings_correct": sum(x.correct for x in records),
        "accuracy_of_all": round(sum(x.correct for x in records) / total_expected, 3) if total_expected else 0.0,
        "seconds_total": round(sum(x.seconds for x in records), 1),
        "records": [asdict(x) for x in records],
    }


def baseline_report(listings: list[Listing]) -> dict:
    from . import rules

    wrong = [f"{x.id}:{rules.classify(x)}!={x.label}" for x in listings if rules.classify(x) != x.label]
    n = len(listings)
    return {"listings": n, "correct": n - len(wrong), "accuracy": round((n - len(wrong)) / n, 3), "wrong": wrong}


def rescore(report: dict, listings: list[Listing], guard: bool) -> dict:
    """Re-score saved raw verdicts offline, optionally through the evidence guard. No model calls."""
    from .guard import apply_guard
    from .models import Verdict

    by_id = {x.id: x for x in listings}
    answered = correct = 0
    downgraded = []
    for rec in report["records"]:
        for raw in rec.get("verdicts", []):
            v = Verdict(**raw)
            if guard:
                g = apply_guard(v, by_id[v.id])
                if g.poster_type != v.poster_type:
                    downgraded.append(f"{v.id}:{v.poster_type}->{g.poster_type}")
                v = g
            answered += 1
            correct += v.poster_type == by_id[v.id].label
    expected = sum(r["expected"] for r in report["records"])
    return {"guard": guard, "expected": expected, "answered": answered, "correct": correct,
            "accuracy_of_all": round(correct / expected, 3) if expected else 0.0, "downgraded": downgraded}
