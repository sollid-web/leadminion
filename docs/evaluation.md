# How It Is Evaluated

## Data

- `ownerlead/data/listings.json`: 30 development listings (12 owner, 12 agent, 6 unclear).
- `ownerlead/data/heldout.json`: 30 listings written afterwards with different wording
  (11 owner, 11 agent, 8 unclear). Not used for tuning rules, prompts or the guard.

Both are synthetic and hand-labelled by the author. The labels are one person's judgement.

## Method

`ownerlead eval` runs the model over a file in batches, `--repeats` times. For each batch it
saves time, errors, how many listings were answered, how many were correct, the wrong labels
and the raw verdicts. `ownerlead rescore` then re-scores the same verdicts with and without
the evidence guard, so the guard's effect is measured on identical model output.

Accuracy is reported over **all** listings, so a listing the model never labelled counts as
a miss. Accuracy over answered listings is shown separately.

## What we do not claim

- That the model reliably beats the keyword rules. Version 0.7 did not on either set. Version 0.8 did on the held-out
  set in one run, but not on the development set, where 6 of 10 batches failed.
- The rules and the first prompt were written with the development set visible, so
  development numbers are optimistic. The held-out set exists for that reason.
- The held-out set was used once to find a bug (silent batches). The re-ask added in
  version 0.8 uses no labels. Version 0.8 also forces the first tool call, and the two changes were not tested
  separately. Both the version 0.7 and version 0.8 results are reported.
- Small samples, one model, one provider.

## Reproducing

Every number in the README comes from a file in `ownerlead/results/`. The run commands are
in [getting-started](getting-started.md).
