# ownerlead: owner-posted real-estate lead finder (OpenMinion 0.1 SDK)

Real-estate agents struggle to find listings posted by the **owner** (not another agent). This agent labels
each listing as `owner`, `agent` or `unclear`, with an evidence quote, then ranks owner leads by how long they
have been listed and whether the price was cut.

**All data is synthetic**: 30 hand-labelled listings in `data/listings.json` (invented names, `555-01xx` phones).
No real person's details and no site scraping are in this repo. The loader (`data.py`) is the single place a real,
permitted source would plug in.

## SDK building blocks used
| Block | Where |
|---|---|
| `Agent` + `output_type` (Pydantic structured output) | `classify.py` |
| `@tool` (read-only, idempotent) | `tools.py` |
| `APIRuntime` config via `OpenMinionConfig` / `agents.json` (provider-neutral) | `cli.py --config` |
| Timeouts per turn (`timeout_seconds`) | `classify.py` |

## Setup
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
openminion setup --no-chat --provider groq --model openai/gpt-oss-20b   # key via env GROQ_API_KEY, never committed
pytest                       # deterministic tests, no model, no key
ownerlead baseline           # keyword-rules baseline, no model
ownerlead eval --repeats 3 --batch 5 --pause 20 --out results/groq-20b.json
```
Set `OPENMINION_CONFIG` or pass `--config` to choose the provider config. Keys are read from your environment.

## Evaluation design
`eval` runs the model over the fixture in batches, `--repeats` times, and records per batch: time, errors,
answered/correct counts and the wrong labels. Failures are recorded, not hidden. The keyword baseline
(`rules.py`) is the bar the model must beat. Caveat: the rules and the prompt were written with the fixture
visible, so dev-set numbers are optimistic. `data/heldout.json` is a separate 30-listing held-out set.

## Results
Numbers and their caveats are in [FINDINGS.md](FINDINGS.md); raw per-batch output is in [`results/`](results/).
To reproduce (model calls need `OPENROUTER_API_KEY` in your environment and your own OpenMinion config):
```bash
ownerlead baseline                                # keyword rules, dev set
ownerlead baseline --data data/heldout.json       # keyword rules, held-out set
OPENMINION_CONFIG=path/to/agents.json ownerlead eval --data data/heldout.json \
  --repeats 1 --batch 3 --pause 2 --timeout 300 --out results/or-20b-heldout.json
ownerlead rescore results/or-20b-heldout.json --data data/heldout.json   # without / with evidence guard
OPENMINION_CONFIG=path/to/agents.json ownerlead eval \
  --repeats 3 --batch 3 --pause 2 --timeout 300 --out results/or-20b-dev-3x.json
ownerlead rescore results/or-20b-dev-3x.json
```
