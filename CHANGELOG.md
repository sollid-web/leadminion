# Changelog

## Unreleased

### Added
- Re-ask for listings the model left unlabelled (up to 3 tries), a forced first tool call,
  and per-batch diagnostics (`attempts`, silent replies). Added after the version 0.7
  held-out run showed 7 of 10 silent batches. Uses no labels.
- Root-level documentation: README, CONTRIBUTING, SECURITY, `docs/`.

## 0.7
- Raw model verdicts saved per batch so results can be re-scored offline.
- A batch counts as complete only if every listing got a verdict.
- Held-out set of 30 unseen synthetic listings, never used for tuning.

## 0.3
- Tool mode: verdicts are recorded through a tool of the package's own. An agent with no
  tools sends a very large routing request on the SDK's default path, which the free tiers
  rejected.

## 0.1
- Synthetic fixture of 30 labelled listings, keyword baseline, scoring, seen-listings store,
  evidence guard, approval-gated contact reveal.
