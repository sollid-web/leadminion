# Contributing

Small, checkable changes are welcome.

1. Keep the data synthetic. No real names, phones or listing text.
2. Run `make test` before opening a pull request. It needs no key and no network.
3. Report numbers only from commands you ran. Say which file in `ownerlead/results/` holds them.
4. Do not tune rules or prompts against `data/heldout.json`. If you must look at it, say so
   in the change and treat it as a development set from then on.
5. Keep code explicit and comments short. Each source file starts with a one-line
   explainer. No catch-all `utils.py`.
6. Put notes under "Unreleased" in [CHANGELOG.md](CHANGELOG.md).

Never commit `.venv/`, provider config folders, `.env` files or anything containing a key.
