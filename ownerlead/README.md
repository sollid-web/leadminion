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
| `Agent` | `classify.py` (used by `eval` and `leads`), `leads.py` (contact reveal) |
| `@tool`, read-only (`min_scope="READ_ONLY"`) | `record_verdict` in `classify.py`: the agent calls it once per listing |
| `@tool(dangerous=True)` | `reveal_contact` in `tools.py`, used by `leads --reveal` |
| `approval_callback` | `leads.py`: the operator allows or denies `reveal_contact`; unit-tested, live run with a model: not run |
| Runtime config (`agents.json`, provider-neutral) | `--config` or `OPENMINION_CONFIG`, passed to `Agent(config_path=...)` |

Tried but **not validated**: structured output (`output_type`). The evals use the `record_verdict` tool instead.

Skill and schedule (`scripts/install_skill.sh`, `scripts/schedule_leads.sh`): scripts included, not run on my machine.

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
Held-out set, 30 listings: keyword rules 10 correct; model 7 correct in version 0.7 (9 answered) and 26 correct in version 0.8
(all answered; still 26 with the evidence guard). One repeat each; see FINDINGS.md for what changed and why.

To reproduce (model calls need `OPENROUTER_API_KEY` in your environment and your own OpenMinion config):
```bash
ownerlead baseline                                # keyword rules, dev set
ownerlead baseline --data data/heldout.json       # keyword rules, held-out set
OPENMINION_CONFIG=path/to/agents.json ownerlead eval --data data/heldout.json \
  --repeats 1 --batch 3 --pause 2 --timeout 300 --out results/or-20b-heldout-v08.json
ownerlead rescore results/or-20b-heldout-v08.json --data data/heldout.json   # without / with evidence guard
OPENMINION_CONFIG=path/to/agents.json ownerlead eval \
  --repeats 3 --batch 3 --pause 2 --timeout 300 --attempts 1 --no-force --out results/or-20b-dev-3x.json   # v0.7 behaviour
ownerlead rescore results/or-20b-dev-3x.json
# version 0.7 held-out run: the first eval command with --attempts 1 --no-force; saved in results/or-20b-heldout.json
```
