"""Command line entry point: baseline, eval, rescore and leads."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from .data import load_listings
from .evaluate import baseline_report, evaluate, summarize


def run_leads(a) -> int:
    from .classify import make_openminion_classifier
    from .evaluate import chunks
    from .leads import make_decider, rank_leads, reveal_via_agent
    from .store import SeenStore

    city_listings = load_listings(city=a.city)
    store = SeenStore(a.db)
    fresh_ids = set(store.new_ids([x.id for x in city_listings]))
    fresh = [x for x in city_listings if x.id in fresh_ids]
    print(f"{a.city}: {len(city_listings)} listings, {len(fresh)} new since last run", flush=True)
    classify = make_openminion_classifier(a.config, a.agent, timeout_seconds=a.timeout)
    types: dict[str, str] = {}
    for batch in chunks(fresh, a.batch):
        try:
            for v in classify(batch).verdicts:
                types[v.id] = v.poster_type
        except Exception as exc:  # reported; those listings stay "new" for the next run
            print(f"batch failed ({type(exc).__name__}); will retry next run", flush=True)
    store.mark(types)
    ranked = rank_leads(fresh, types)
    for item, score in ranked:
        print(f"{score:3d}  {item.id}  {item.title}  ({item.days_listed}d{', price cut' if item.price_reduced else ''})")
    if a.reveal and ranked:
        top = ranked[0][0]
        print(reveal_via_agent(top.id, make_decider(a.reveal), a.config, a.agent,
                               session_id=f"ownerlead-{a.city.lower()}", timeout_seconds=a.timeout))
    return 0


def main() -> int:
    p = argparse.ArgumentParser(prog="ownerlead", description="Owner-posted lead finder (synthetic data)")
    sub = p.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("baseline", help="keyword-rules accuracy, no model needed")
    b.add_argument("--data", default=None, help="listings json (default: data/listings.json)")
    r = sub.add_parser("rescore", help="re-score a saved eval json offline, with and without the evidence guard")
    r.add_argument("results")
    r.add_argument("--data", default=None)
    e = sub.add_parser("eval", help="model accuracy over repeated runs")
    e.add_argument("--data", default=None, help="listings json (default: data/listings.json)")
    e.add_argument("--repeats", type=int, default=1)
    e.add_argument("--batch", type=int, default=5)
    e.add_argument("--pause", type=float, default=0.0, help="seconds between batches (rate limits)")
    e.add_argument("--mode", choices=["tool", "text", "structured"], default="tool",
                   help="tool: agent calls a @tool per listing (default); text: plain JSON reply; structured: SDK output_type")
    e.add_argument("--attempts", type=int, default=3, help="re-ask for listings left unlabelled, up to N tries")
    e.add_argument("--no-force", action="store_true", help="do not force the first tool call")
    e.add_argument("--timeout", type=float, default=240.0, help="seconds allowed per batch")
    e.add_argument("--out", default="results/eval.json")
    e.add_argument("--config", default=os.getenv("OPENMINION_CONFIG"))
    e.add_argument("--agent", default=os.getenv("OPENMINION_AGENT"))
    ld = sub.add_parser("leads", help="classify NEW listings in a city, rank owner leads, optionally reveal one contact")
    ld.add_argument("--city", required=True)
    ld.add_argument("--batch", type=int, default=3)
    ld.add_argument("--reveal", choices=["ask", "allow", "deny"], default=None,
                    help="after ranking, reveal the top lead's contact through the approval gate")
    ld.add_argument("--db", default="var/seen.db")
    ld.add_argument("--timeout", type=float, default=400.0)
    ld.add_argument("--config", default=os.getenv("OPENMINION_CONFIG"))
    ld.add_argument("--agent", default=os.getenv("OPENMINION_AGENT"))
    a = p.parse_args()

    listings = load_listings(getattr(a, "data", None)) if a.cmd != "leads" else []
    if a.cmd == "rescore":
        from .evaluate import rescore

        saved = json.loads(Path(a.results).read_text())
        for g in (False, True):
            print(json.dumps(rescore(saved, listings, g)))
        return 0
    if a.cmd == "baseline":
        print(json.dumps(baseline_report(listings), indent=2))
        return 0
    if a.cmd == "leads":
        return run_leads(a)
    from .classify import make_openminion_classifier

    Path(a.out).parent.mkdir(parents=True, exist_ok=True)

    def progress(rec, records):
        status = "ok" if rec.ok else f"FAILED {rec.error[:90]}"
        print(f"[repeat {rec.repeat} batch {rec.batch}] {rec.seconds}s {status} correct {rec.correct}/{rec.expected}", flush=True)
        Path(a.out).write_text(json.dumps(summarize(records), indent=2))  # saved after every batch

    report = evaluate(
        make_openminion_classifier(a.config, a.agent, timeout_seconds=a.timeout, mode=a.mode,
                                   max_attempts=a.attempts, force=not a.no_force),
        listings, a.repeats, a.batch, a.pause, on_batch=progress,
    )
    Path(a.out).write_text(json.dumps(report, indent=2))
    print({k: v for k, v in report.items() if k != "records"})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
