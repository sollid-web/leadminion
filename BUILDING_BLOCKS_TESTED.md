# Building Blocks Tested

I built **ownerlead**, a small agent that reads real-estate listings and says who posted them: the owner, an agent, or "can't tell". Then it ranks the owner posts as leads, because that is what a real-estate agent actually wants to find. All the listings in this project are made up. No real people, no scraping.

I used OpenMinion 0.1.27 on Linux Mint with Python 3.12. This note is simple: for each piece of the SDK, what I used it for, what worked, and what didn't. When I say "I ran it", I ran it on my own machine and kept the output. When I say "sandbox only", I only checked it in a cloud workspace and haven't repeated it on my machine yet.

## What I used

**1. Agent plus a tool (works)**
This is the core of the project. The agent reads a few listings, then calls a small tool called `record_verdict` once per listing to write down its answer. I collect the answers in my own code, so I can check the tool really ran and the model isn't just talking.
What didn't work every time: in one batch of three listings the model never called the tool, so I got nothing back and no error. That's why my test run now counts a batch as incomplete if any listing has no answer.
Proof: `ownerlead/results/or-20b-tool-run1.json`

**2. Structured output (not tested properly)**
My first idea was to ask the SDK for a typed answer. I never got a clean test of it. On the free Groq plan, every request was rejected for being too big before the model even answered (more on that in the second note). So I can't say if it works well or badly. I'd rather say that than guess.

**3. A tool that needs permission (unit-tested only)**
I made a tool, `reveal_contact`, that shows a seller's contact details, and marked it dangerous so the SDK asks before running it. My code allows only that one tool, only once, and asks the human to type `y`. The rules around the approval are tested, 24 tests pass. I haven't yet watched a live model hit the approval prompt, so I'm not claiming that part.
Proof: `ownerlead/tests/test_core.py`

**4. Sessions (used, not shown)**
The contact-reveal agent runs in a session named after the city. I haven't shown a conversation continuing across turns, so I'm not counting it.

**5. Skills (works in my sandbox)**
I wrote the owner-vs-agent rules as a skill and used the SDK's command line to add it, check it, and approve it. All three steps worked. Two small things I learned: a new skill sits inactive until someone approves it, and to check a waiting skill you need to give its version code, not just its name. I did this in the cloud sandbox, not on my own machine yet.

**6. Scheduled tasks (sandbox only)**
There's a command to run something every day. It works, but only while the OpenMinion background service is running. I wrote a script for it but haven't run it on my machine.

**7. Setup for different model providers (works)**
I set up Groq, OpenRouter and Cortensor Portal with the built-in setup command. None of them stored my API key in the config file, which I checked each time. One odd thing: the doctor command calls Portal "openai". Harmless, just confusing.
Proof: the setup outputs I ran

**8. Time limits (matters a lot on Portal)**
By default a turn gets 90 seconds. Portal answers took 20 to 185 seconds, so every one of my first four Portal tests timed out. When I raised the limits it stopped. Easy fix, but the default surprised me.
Proof: `smoke_results.json`, `smoke2_results.json`

**9. The extra step OpenMinion does on its own**
The SDK normally tries to pull out "facts" from what you say, using an extra model call every turn. With my listing data, the small model kept answering it wrongly and got rejected. There's an official switch to turn it off, and I turned it off. It helped a little, but it wasn't the whole problem.

**10. Portal as the model (rough)**
Portal answered plain questions fine. But when I asked it to use a tool, 6 of 10 calls came back as an error (HTTP 502, "tool arguments don't match"), and the calls took between 41 and 185 seconds. In my strict test, 0 out of 2 runs passed. That's why my main runs are on OpenRouter. I'd still like to compare Portal on the same data if there's time.
Proof: `smoke2_results.json`, `portal_capture.jsonl`

## What I did not test
Subagents and handoffs, MCP, streaming, and resuming a turn. I didn't have time, and I didn't want to pretend.

## Try it yourself
```bash
python3 -m venv .venv && source .venv/bin/activate && pip install -e "./ownerlead[dev]"
make test                               # no model, no key needed
ownerlead baseline                      # simple keyword rules, no model
ownerlead baseline --data ownerlead/data/heldout.json
# with your own model set up (keys only in environment variables):
OPENMINION_CONFIG=/path/to/agents.json ownerlead eval --batch 3 --pause 2 --out ownerlead/results/run.json
ownerlead rescore ownerlead/results/run.json
```
