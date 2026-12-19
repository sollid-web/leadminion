.PHONY: test baseline baseline-heldout

test:
	cd ownerlead && python -m pytest -q

baseline:
	cd ownerlead && ownerlead baseline

baseline-heldout:
	cd ownerlead && ownerlead baseline --data data/heldout.json
