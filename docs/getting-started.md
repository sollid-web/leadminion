# Getting Started

## 1. Run without a model (no key, no network)

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e "./ownerlead[dev]"
make test
make baseline
make baseline-heldout
```

## 2. Run with a model

You need an OpenMinion provider config (`agents.json`) for any hosted model that supports
tool calls. The results in this repository used `openai/gpt-oss-20b` through OpenRouter.
Create the config with `openminion setup`, keep it outside this repository, and pass it with
`OPENMINION_CONFIG` or `--config`.

Set the key in your own shell. Never paste it into a file in this repository:

```bash
read -s OPENROUTER_API_KEY && export OPENROUTER_API_KEY
```

Turn automatic fact extraction off in the config (`brain.auto_fact_extraction.enabled=false`):
it adds an extra model call every turn, which only costs quota in a classification job.

## 3. Evaluate

```bash
ownerlead eval --data ownerlead/data/heldout.json --batch 3 --pause 2 --timeout 300 \
  --out ownerlead/results/my-run.json
ownerlead rescore ownerlead/results/my-run.json --data ownerlead/data/heldout.json
```

`eval` prints one line per batch and saves after each batch, so an interrupted run keeps
what it finished. `rescore` re-scores saved verdicts with and without the evidence guard and
needs no model.

## 4. Find leads, with a human in the loop

```bash
ownerlead leads --city Riverton --reveal ask
```

The agent ranks owner leads. Revealing a contact detail asks you first. `--reveal deny`
never reveals, and `--reveal allow` reveals one contact without asking, for scripted runs.

## 5. Optional operator surfaces

`ownerlead/scripts/install_skill.sh` installs the owner-detection skill into an OpenMinion
sandbox home. `ownerlead/scripts/schedule_leads.sh` creates a scheduled task, which only
runs while `openminion daemon` runs.

## Troubleshooting

| Symptom | Likely cause |
| --- | --- |
| HTTP 413 on every call | The request is larger than a free tier's token-per-minute limit. Use tool mode, which is the default. |
| `TurnTimeoutError` | The default turn limit is short for slow hosted models. Raise `runtime.chat_turn_timeout_seconds`. |
| HTTP 429 | Provider rate or daily request limit. Raise `--pause`, or use another model or provider. |
| Batches with no verdicts | The model did not call the recording tool. See [evaluation](evaluation.md). |
