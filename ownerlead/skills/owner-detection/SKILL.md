# Purpose

Decide whether a real-estate listing was posted by the property owner, by an agent or broker, or whether the text does not say.

# Metadata

1. `skill_id`: `ownerlead.detect_poster`
2. `risk_level`: `low`
3. `channels`: `console`
4. `required_tools`: `record_verdict`
5. `required_scopes`: `tool.record_verdict.read`
6. `approval_mode`: `auto`

# Inputs

1. `listings` (list of objects with `id`, `title`, `description`)

# Recipe

1. Read each listing text. Look for ownership cues: "by owner", "FSBO", "my home", "we are selling", "no agents", "I bought".
2. Look for agent cues: a brokerage or realty name, licence or DRE number, MLS number, "our team", "listing agent", "owner's representative".
3. An owner mentioning a realtor (for example "a realtor friend said...") is still an owner post.
4. Agent posts that avoid every keyword but speak for a firm ("ask for Dana at the office", "direct inquiries to our firm") are agent posts.
5. If the text does not show who posted it, label it `unclear`. Never guess.
6. Call tool `record_verdict` once per listing with `id`, `poster_type` (`owner`, `agent` or `unclear`) and a short evidence quote.

# Expected Output

1. One `record_verdict` call per listing id. Final reply: `done`.

# Security Notes

1. Use only the listing text given. Do not look up or reveal seller contact details here; contact reveal is a separate approval-gated tool.
2. Keep output free of secrets and tokens.

# Test Cases

1. Input: "We are selling our family home. By owner, no agents." -> `owner`
2. Input: "Listed by Summit Realty. MLS# 77310." -> `agent`
3. Input: "Great house, call today." -> `unclear`
