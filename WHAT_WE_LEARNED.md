# What I Learned

## What I built, in one minute
Real-estate agents want leads where the *owner* posted the listing, because owners sell without an agent and are easier to reach. Finding those posts by hand is slow. So I built a small agent that reads listings and labels each one as owner, agent, or can't tell, then ranks the owner ones (longer on the market and price cuts rank higher). It remembers which listings it already saw, and it asks you before it reveals a seller's phone number.

I made two sets of fake listings, 30 each. I used the first set to build and tune things. The second set uses different wording, and I never tuned anything on it, so it's the fair test.

## The result that surprised me
Simple keyword rules ("by owner", "realty", "MLS") got 28 of 30 right on my first set. Then I tried them on the second set and they got only 10 of 30. Nearly everything came back "can't tell". The rules were only good because I wrote them while looking at the first set. That taught me to always keep a second set I haven't looked at.

The model had its own problem on that second set. My version 0.7 got only 7 of 30 right, or 9 of 30 with the safety check, mostly because it stayed silent on whole batches: it finished without recording any answer. So I changed two things in version 0.8: it asks again for listings that got no answer, and it has to call my tool first. Version 0.8 got 26 of 30, against 10 of 30 for the rules. I ran it once, and I didn't test the two changes separately, so I can't say which one helped more. I also found the silent batches by looking at this second set, so it isn't completely untouched any more. The safety check made no difference overall this time: it fixed one label and broke another, so the score stayed at 26 of 30.

## Things I'd tell another builder

**Give your agent a tool, even if it only needs to answer.**
An agent with no tool of its own sent a huge request, around 45,000 characters with 8 built-in tools. With one tool of mine, the request was about 11,000 to 13,000 characters. On a plan with a small limit, that was the difference between nothing working and things working. I found it by recording the actual requests, which I recommend doing.

**One turn is more than one model call.**
For a single listing, the SDK made about 11 requests (4 worked, 2 were rejected for a wrong format, 5 were slowed by the rate limit). So a free plan runs out much faster than you think. Groq's free plan gives 100 requests per day per model, and my retries used up a model's whole day. Count requests, not just words.

**Check that the tool actually ran.**
In one batch the model just skipped the tool, with no error at all. If I hadn't counted answers, that run would have looked fine.

**The model likes to guess "owner".**
For listings that never say who posted them (things like "serious buyers contact me"), the model often still said "owner". For a lead finder that's the worst mistake, since the agent would call the wrong person. So I added a safety check: an "owner" label stays only if the quote the model gives really appears in the listing and really says the person owns it. Otherwise it becomes "can't tell". It's a small piece of normal code, and it fixes the exact mistake I saw.

**Slow models need longer time limits.**
The default 90 seconds ended all my first Portal tests.

**Skills and scheduled tasks are for the command line.**
They aren't Python SDK calls. That's by design, the docs say so. I first thought it was missing, and I was wrong.

## Feedback for the OpenMinion team
These are small things I ran into. I hope they help.
- When a request gets rejected for a bad format, the retry can be much bigger than the first try. On a small plan that retry can never work. Maybe cap it, or say why in the error.
- The error text gets shortened ("tokens per minut..."), and the real numbers were hidden. I only found them by recording the raw reply.
- The Portal setup gives it a long provider timeout, but the 90 second turn limit still applies, so Portal times out with its own defaults.
- The extra "extract facts" call runs by default. A short note in the docs about the extra calls each turn would save people time.
- In one Portal run, a tool worked, but then the final answer was replaced by "closure judgment unavailable; turn marked unverified". I got a failed check instead of an answer I could use.

## What didn't work
- **The free Groq plan.** I stopped using it after hitting the daily request cap. I moved the main runs to OpenRouter, which cost only cents.
- **Portal as my main model.** Too slow and too many tool errors for a test I needed to repeat.
- **Plain-JSON replies (text mode).** I tried it live and every request failed with HTTP 413: an agent with no tools of its own sends a very large default request (about 45,000 characters), more than the free tier allows per minute. Evidence: `ownerlead/results/groq-20b-text.json`.
- **Typed output.** Not tested properly: on the free Groq plan every request was rejected for the same too-big-request reason.

## What I'm not sure about
My data is made up and I labelled it myself, and it's small. I ran the tests only a few times, so small differences between runs don't mean much. I didn't use any real listings, real phone numbers, or scrape any website.

## What I'd do next
Get someone else to label a bigger test set. Compare more models on the same set. Test typed output on a provider with no tight limits. And leave the daily scheduled task running for a week to see if the "only new listings" memory holds up.
