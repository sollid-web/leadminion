# Building Blocks Tested and What We Learned

Status of each number: **[verified]** = produced by commands run on the author's machine and pasted from
their terminal. **[sandbox]** = run only in the author's cloud sandbox, not yet reproduced locally.
**not run** = we did not test it.

Environment: OpenMinion 0.1.27, Python 3.12, Linux Mint. Models: `gpt-oss-20b` on Groq (free tier) and on
Cortensor Portal (`oss-20b`); and on OpenRouter.

## Building blocks tested

| Block | What we did | Result |
|---|---|---|
| `Agent` + `@tool` (read-only) | `record_verdict` tool called once per listing to classify owner/agent/unclear | Works. 2 batches, 6 of 6 labels correct on Groq `gpt-oss-20b` [verified]; on OpenRouter, version 0.7 often ended a turn without recording any verdict; version 0.8 recorded all 30 held-out verdicts (see Evaluation results) [verified] |
| Structured output (`output_type`) | Tried first | Not validated: on the free Groq tier every request failed before the model could answer (see finding 5). Retest on OpenRouter: not run |
| Approval gate (`dangerous=True` tool + `approval_callback`) | `reveal_contact` asks the operator y/N; only that tool can be allowed, once | Decision logic unit-tested [verified: suite of 24 tests passes]; live run with a model: not run |
| Sessions (`session_id`) | One session per city for the contact-reveal agent | Used in code; continuity test: not run |
| Skills (CLI) | Ingest, validate and admit `ownerlead.detect_poster` | Lifecycle works [sandbox]; on author's machine: not run |
| Scheduled tasks (CLI) | `schedule create` for a daily "new leads" run | [sandbox: create works after setup; only runs while the daemon runs] |
| App-owned memory | SQLite of seen listing ids so only new listings are classified | Unit-tested [verified] |
| Keyword baseline | Rule-based poster detection, no model | 28 of 30 correct (93%) [verified]; misses 2 agent posts that avoid all agent keywords. Rules were written with the fixture visible, so this is optimistic |

## What we learned (findings)

1. **Default 90 s turn limit vs. Portal latency.** With the shipped defaults, 4 of 4 Portal smoke runs ended in
   `TurnTimeoutError` at about 91-93 s. Raising `runtime.chat_turn_timeout_seconds` to 900 and
   `brain_turn_timeout_seconds` to 1200 removed that failure. The Portal preset sets a 480 s provider timeout but leaves the 90 s turn limit. [verified]
2. **Portal gateway rejects malformed tool calls with HTTP 502.** In one strict tool test, 6 of 10 Portal calls returned
   `model_tool_contract_violation` (4 arguments do not match the schema, 1 function not advertised, 1 required tool call missing). Latency per call was 41-185 s. [verified]
3. **One failed closure-judge call replaces a good answer.** After the tool had run, the user saw "closure judgment unavailable; turn marked unverified" instead of the answer (571 s). [verified]
4. **Automatic fact extraction is on by default and costs an extra structured call per turn.** On `gpt-oss-20b` that call
   failed schema validation (HTTP 400 `tool_use_failed`) because the model filled our JSON fields into the memory schema. Disabling it (`brain.auto_fact_extraction.enabled=false`, the documented switch) shortened failing turns from about 105-200 s to about 90 s but did not fix them on its own. [verified]
5. **An Agent with no tools of its own sends a ~45,000-character request with 8 built-in route tools.** That is about
   9,300-10,900 tokens, above Groq free tier's 8,000 tokens-per-minute cap, so every retry returned HTTP 413. Giving the agent one `@tool` of our own reduced requests to about 11,000-13,000 characters and they went through. [verified by request capture]
6. **Each turn contains an internal `submit_output` step** (an intent step with a `domain` enum) that `gpt-oss-20b` often gets wrong (HTTP 400), and OpenMinion retries until it passes. One listing took 11 requests (4 OK, 2 HTTP 400, 5 rate-limited). [verified]
7. **Groq free tier allows 100 requests per day per model**, and our retries used up `gpt-oss-20b` for the day. A single 30-listing pass needs more than 100 requests at this retry rate, so free-tier evaluation is not practical. [verified from response headers]
8. **Skills and scheduled tasks are CLI/operator surfaces by design** (documented), not Python SDK calls. Pending skill versions are inactive until admitted; `skill validate`/`show` need `--version <hash>` for a pending skill. [sandbox]
9. **Cosmetic:** `openminion doctor` labels the Portal provider as "openai". [verified]

## Evaluation results

Accuracy is correct labels over **all** listings, so a listing with no recorded verdict counts as a miss.
The dev set is `data/listings.json` and the held-out set is `data/heldout.json` (30 listings each).

| Run | Batches OK | Answered | Correct | Accuracy | Notes |
|---|---|---|---|---|---|
| Keyword rules, dev set | n/a | 30 of 30 | 28 | 0.933 | no model [verified] |
| Keyword rules, held-out set | n/a | 30 of 30 | 10 | 0.333 | all 20 misses were labelled `unclear` [verified] |
| Model alone, held-out set, version 0.7 (no re-ask) | 3 of 10 | 9 of 30 | 7 | 0.233 | OpenRouter `gpt-oss-20b`, 1 repeat, 348.0 s [verified] |
| Model + evidence guard, held-out set, version 0.7 (no re-ask) | 3 of 10 | 9 of 30 | 9 | 0.300 | same saved verdicts, rescored offline [verified] |
| Model alone, held-out set, version 0.8 (re-ask + forced first tool call) | 10 of 10 | 30 of 30 | 26 | 0.867 | OpenRouter `gpt-oss-20b`, 1 repeat, 1293.0 s [verified] |
| Model + evidence guard, held-out set, version 0.8 | 10 of 10 | 30 of 30 | 26 | 0.867 | same saved verdicts, rescored offline [verified] |
| Model alone, dev set, version 0.7, 3 repeats | 22 of 30 | 66 of 90 | 61 | 0.678 | OpenRouter `gpt-oss-20b`; per repeat 0.700, 0.767, 0.567; 1032.4 s [verified] |
| Model + evidence guard, dev set, version 0.7, 3 repeats | 22 of 30 | 66 of 90 | 64 | 0.711 | same saved verdicts; per repeat 0.700, 0.767, 0.667 [verified] |
| Model, dev set, single run | 10 of 10 (see note) | 27 of 30 | 23 | 0.767 | single run, older code, no saved verdicts; 772.7 s [verified] |
| Groq `gpt-oss-20b`, dev set | 2 of 10 | 6 of 30 | 6 | 0.200 | stopped by daily request cap [verified] |
| Model alone, dev set, version 0.8, run 1 | 4 of 10 | 12 of 30 | 12 | 0.400 | 6 batches failed: 3 `TurnTimeoutError`, 3 `ProviderError`; 1586.7 s [verified] |
| Model + evidence guard, dev set, version 0.8, run 1 | 4 of 10 | 12 of 30 | 11 | 0.367 | same saved verdicts, rescored offline [verified] |
| Model, dev set, version 0.8, run 2 | cut off | cut off | cut off | not reported | stopped by the deadline after 3 of 10 batches |
| Model, dev set, version 0.8, run 3 | cut off | cut off | cut off | not reported | stopped by a time limit after 8 of 10 batches |
| Portal `oss-20b`, tool mode | not run | not run | not run | not run | |

Note: the older code marked a batch OK even when it recorded no verdicts; one of those 10 batches had none.

**Version 0.7 did not beat the keyword rules on either set.** On the held-out set, in 7 of 10 batches its turn ended with no verdict
recorded, which accounts for 21 of its 23 misses. Version 0.7 did not save the model's final reply, so those files do not show why.
The same thing happened in 8 of 30 batches of the 3-repeat dev run (24 of its 29 misses).

**What version 0.8 changed, and when.** The re-ask was added after seeing silent batches in the v0.7 held-out run. It asks
again (up to 3 attempts) only for listings that have no recorded verdict, and it does not use labels. Version 0.8 also forces
the first tool call to be `record_verdict`; we did not test the two changes separately, so we cannot say how much each
contributed. Because the change was prompted by this held-out set, the set is no longer fully unseen for v0.8.

**Version 0.8 beat the keyword rules on the held-out set**, 26 of 30 against 10 of 30, in a single repeat. 4 of 10 batches needed
more than one attempt; in all 4 the first reply began "I could not safely update the task conditions". The run took 1293.0 s
against 348.0 s for v0.7. The 4 wrong labels were T014 (agent labelled `unclear`), T024 (unclear labelled `owner`), and T025 and
T026 (unclear labelled `agent`).

**Version 0.8 on the dev set.** Run 1 scored 12 of 30, below the keyword rules' 28 of 30. Six of 10 batches failed and count as
misses: 3 hit the 300 s limit (`TurnTimeoutError`, batches 3, 6 and 7) and 3 could not resolve `openrouter.ai`
(`ProviderError`, batches 4, 8 and 9). All 12 listings that were answered were correct. Run 2 was started because run 1 had
network and provider errors, with the same command and code, but it was cut off by the deadline after 3 of 10 batches, so we
report no accuracy for it. Its partial file is `results/or-20b-dev-v08-run2.json`. Run 3, again with
the same command and code, was cut off by a time limit after 8 of 10 batches, so we report no accuracy for it either
(`results/or-20b-dev-v08-run3.json`). In run 3, batch 2 recorded no verdicts after all 3 attempts, so the v0.8 changes do not
fully remove silent batches. None of the three runs is a clean, complete measurement of version 0.8 on the dev set.

**What the guard changed (v0.8):** on the held-out set, nothing overall. It fixed T024 but turned a correct `agent` label into `unclear` (T012),
because the model's quote joined two separate phrases and so was not found word for word in the listing. In dev run 1 it turned one correct `owner` label into `unclear` (L009), so 12 became 11.

**What the guard changed (v0.7):** on the held-out set it corrected two wrong `owner` labels to `unclear` (T023 and T024, whose quotes state no
ownership), raising correct answers from 7 to 9, but it cannot recover the 21 listings the model never answered.
On the 3-repeat dev run it downgraded five wrong `owner` labels to `unclear`: three became correct (L028, L029, L030), and
two stayed wrong because L019 is an agent post. It changed no correct label in either v0.7 run.

## Limits of this work

- The fixture is 30 synthetic listings labelled by the author; rules and prompt were written with it visible, so dev-set accuracy is optimistic.
- The held-out set is also synthetic and written by the same author as the guard patterns, and the v0.7 guard result rests on only 9 answered listings.
- Version 0.8 has one complete held-out run and one complete dev run with 6 failed batches (two more dev runs were cut off), so its run-to-run variation is unknown.
- Small sample sizes. Differences between models are not statistically meaningful.
- No real listings or real contact details are used. No site was scraped.
