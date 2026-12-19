<h1 align="center">ownerlead</h1>

<p align="center">
  <strong>An owner-posted listing finder, and a reliability test for small hosted models, built on the OpenMinion 0.1 Python SDK.</strong>
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/python-3.11%2B-blue">
  <img alt="License" src="https://img.shields.io/badge/license-Apache--2.0-blue">
  <img alt="Tests" src="https://img.shields.io/badge/tests-24%20passing-brightgreen">
  <img alt="Data" src="https://img.shields.io/badge/data-synthetic%20only-6B7280">
</p>

Real-estate agents want listings posted by the **owner**, not by another agent. `ownerlead`
labels each listing `owner`, `agent` or `unclear` with an evidence quote, ranks the owner
leads, and asks a human before it reveals any contact detail. It was built for
Cortensor Hackathon #5, and its main job is to **measure** how far a small hosted model can
be trusted with that work, using the SDK's own building blocks.

**Demo video:** [Watch on YouTube](https://youtu.be/k2ARDOsbxkQ)

## Read This First

1. [At a Glance](#at-a-glance) for what this is and is not.
2. [Install](#install) and [Quick Start](#quick-start) to run it in a few minutes, with no key.
3. [Results](#results) for the honest numbers.
4. [Documentation](#documentation) for the deeper write-ups, including
   [Building Blocks Tested](BUILDING_BLOCKS_TESTED.md) and [What We Learned](WHAT_WE_LEARNED.md).

## At a Glance

| | |
| --- | --- |
| Package | `ownerlead` (CLI command: `ownerlead`) |
| Built on | `openminion` 0.1.x (`Agent`, `@tool`, `approval_callback`). Provider config file passed to `Agent` (`config_path`), provider-neutral |
| Python | 3.11+ |
| Data | Synthetic only: 30 development and 30 held-out hand-labelled listings |
| Model used for the results | `openai/gpt-oss-20b` through OpenRouter, tool mode |
| Not the claim | That the model reliably beats keyword rules. Version 0.7 did not; version 0.8 did on the held-out set in one run, but not on the development set. See [Results](#results) |

All data is invented (fake names, `555-01xx` and `555-02xx` phone numbers). There is no
scraping, no real person's details, and no attempt to get around any site's protections.
`data.py` is the single place where a real, permitted source would plug in.

## Install

```bash
git clone https://github.com/sollid-web/leadminion.git
cd leadminion
python3 -m venv .venv && source .venv/bin/activate
pip install -e "./ownerlead[dev]"
```

Or as an isolated command-line app:

```bash
pipx install "git+https://github.com/sollid-web/leadminion.git#subdirectory=ownerlead"
```

## Quick Start

These three commands need no API key and no network:

```bash
make test        # 24 deterministic tests
make baseline    # keyword-rules accuracy on the development set
make baseline-heldout   # the same rules on unseen wording
```

To run the model you need a provider config for OpenMinion. See
[docs/getting-started.md](docs/getting-started.md). Keys are read from your environment and
never stored in this repository.

```bash
export OPENMINION_CONFIG=/path/to/your/agents.json
ownerlead eval --data ownerlead/data/heldout.json --batch 3 --pause 2 --out ownerlead/results/my-run.json
ownerlead rescore ownerlead/results/my-run.json --data ownerlead/data/heldout.json
ownerlead leads --city Riverton --reveal ask      # asks you before any contact is shown
```

## What It Provides

- A baseline of keyword rules, so any model result has something honest to be compared with.
- A model path that records one verdict per listing through a tool of its own, re-asking only
  for listings the model left unlabelled.
- An **evidence guard**: an `owner` label survives only if its quote is really in the listing
  and states ownership. Otherwise it is downgraded to `unclear`.
- An evaluation harness: repeated runs, per-batch timing and failures, raw verdicts saved so
  results can be re-scored offline.
- An approval gate: contact details sit behind a `dangerous=True` tool and a human decision.

## What It Does Not Provide

- Real listings, scraping, or contact data of real people.
- A claim that the model reliably beats simple rules. Version 0.7 lost to them on both sets; version 0.8 beat them on the
  held-out set in a single run, but not on the development set, where 6 of 10 batches failed.
- Skills and scheduled runs as Python API: in OpenMinion 0.1 those are CLI and operator
  surfaces by design. The scripts in `ownerlead/scripts/` use them from the shell.

## Results

Numbers below are copied from files in `ownerlead/results/`. Method and caveats are in
[FINDINGS.md](ownerlead/FINDINGS.md).

| Set | Keyword rules | Model alone | Model + evidence guard |
| --- | --- | --- | --- |
| Development, 30 listings x 3 runs, version 0.7 | 28/30 (0.933) | 61/90 (0.678) | 64/90 (0.711) |
| Development, 30 listings, version 0.8, run 1 (6 of 10 batches failed) | 28/30 (0.933) | 12/30 (0.400) | 11/30 (0.367) |
| Held-out, 30 unseen listings, version 0.7 | 10/30 (0.333) | 7/30 (0.233) | 9/30 (0.300) |
| Held-out, version 0.8 | 10/30 (0.333) | 26/30 (0.867) | 26/30 (0.867) |

Note on version 0.8: the held-out set was used once to find a bug; two changes in v0.8 (re-ask and forced first tool call)
not tested separately; one run; guard added nothing here.

Note on the version 0.8 development runs: in run 1, 3 batches ended in `TurnTimeoutError` and 3 in `ProviderError` (the
provider's host name could not be resolved); all count as misses. Run 2 was done because run 1 had network and provider
errors, but it was cut off by the deadline after 3 of 10 batches. Run 3 was cut off by a time limit after 8 of 10 batches. No accuracy
is reported for either. In run 3 one batch stayed silent after all 3 attempts, so version 0.8 does not fully remove silent batches.

- In version 0.7, when the model answers, it is mostly right: on the development runs the guard leaves 64 of
  its 66 answers correct. The larger problem is that it often does not answer at all
  (24 of 29 development misses and 21 of 23 held-out misses are listings it never labelled).
- The keyword rules fall from 0.933 to 0.333 on unseen wording. A good-looking baseline on the
  data it was written against is not evidence that it works.
- The version 0.8 re-ask result is in [FINDINGS.md](ownerlead/FINDINGS.md).

## Repository Map

| Path | Purpose |
| --- | --- |
| `ownerlead/src/ownerlead/` | The package: classifier, guard, evaluation, leads, CLI |
| `ownerlead/data/` | Synthetic listings, development and held-out, with their generators |
| `ownerlead/results/` | Raw evaluation files and logs from real runs |
| `ownerlead/skills/` | An OpenMinion skill for owner detection (CLI surface) |
| `ownerlead/scripts/` | Shell scripts for skill install and scheduled runs |
| `ownerlead/tests/` | Deterministic tests |
| `docs/` | Getting started, how it works, how it is evaluated |

## Development

```bash
make test
```

Contributor rules are in [CONTRIBUTING.md](CONTRIBUTING.md). Security reports go through
[SECURITY.md](SECURITY.md). Changes are listed in [CHANGELOG.md](CHANGELOG.md).

## Documentation

- [Getting started](docs/getting-started.md)
- [How it works](docs/how-it-works.md)
- [How it is evaluated](docs/evaluation.md)
- [Building Blocks Tested](BUILDING_BLOCKS_TESTED.md)
- [What We Learned](WHAT_WE_LEARNED.md)
- [Findings with evidence](ownerlead/FINDINGS.md)

## License

Apache-2.0, see [LICENSE](LICENSE). This project is not affiliated with the OpenMinion or
Cortensor maintainers.
