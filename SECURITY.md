# Security Policy

## Data

All data in this repository is synthetic. Please do not open an issue or pull request that
adds real people's names, phone numbers, addresses or listing text.

## Keys

API keys are read from the environment and must never be committed. If you find a key in
this repository or its history, report it privately first.

## Reporting a vulnerability

Please do not open a public issue with exploit details. Open a minimal issue asking for a
private channel, or contact the repository owner directly. Include the affected version,
reproduction steps and impact.

## Contact reveal

`reveal_contact` is a `dangerous=True` tool and only runs after an explicit human decision.
A change that lets it run without that decision is a security issue.
