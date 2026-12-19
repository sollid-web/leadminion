# How It Works

```
listings -> batch -> Agent (one tool: record_verdict) -> verdicts
                                   |                         |
                       re-ask only for ids still missing     v
                                                       evidence guard
                                                             |
                                    ranking (owner only) -> approval gate -> contact
```

## Classifier (`classify.py`)

Each batch of listings is sent to an OpenMinion `Agent` that has one tool, `record_verdict`
(id, poster type, evidence quote). The tool is a nested closure, so each batch collects its
own verdicts. The first tool call is forced. If some listings were not recorded, only those
are asked again, up to `--attempts` times. A batch is complete only when every listing
has a verdict.

The Agent has a tool of its own on purpose. Without one, the SDK sends a much larger default
routing request that exceeded a free tier's token limit in every call we measured.

## Evidence guard (`guard.py`)

An `owner` verdict must carry a quote that is a substring of the listing and states
ownership ("by owner", "I am selling my home" and similar). If not, the verdict is downgraded
to `unclear`. Agent verdicts only need a quote that exists in the text. The patterns were
written before any held-out model run.

## Ranking (`scoring.py`, `leads.py`)

Only owner leads are scored: a base of 50, plus days listed (capped), plus a bonus for a
price cut, up to 100. New listings are tracked in a local SQLite store so a repeat run does
not re-process what it has seen.

## Approval gate (`tools.py`, `leads.py`)

Listing search and scoring are read-only tools. `reveal_contact` is `dangerous=True`, so the
SDK calls the `approval_callback` before it runs. The callback is a human prompt by default.
A test checks the tool is flagged dangerous.

## Baseline (`rules.py`)

Fixed keyword rules. They exist only to give the model result something to be compared with.
They are not used to decide anything in the agent path.
