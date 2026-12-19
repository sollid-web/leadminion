from ownerlead import rules, scoring
from ownerlead.data import load_listings
from ownerlead.evaluate import baseline_report, chunks, evaluate
from ownerlead.models import BatchResult, Verdict
from ownerlead.store import SeenStore


def test_fixture_is_synthetic_and_labelled():
    ls = load_listings()
    assert len(ls) == 30
    assert all(x.contact_phone.startswith("555-01") for x in ls)
    assert all(x.contact_name.endswith("Example") for x in ls)
    assert {x.label for x in ls} == {"owner", "agent", "unclear"}
    assert len({x.id for x in ls}) == 30


def test_rules_baseline_is_good_but_not_perfect():
    r = baseline_report(load_listings())
    assert 0.5 < r["accuracy"] < 1.0  # traps in the fixture must fool a keyword rule


def test_rules_miss_disguised_agent_posts():
    wrong = {w.split(":")[0] for w in baseline_report(load_listings())["wrong"]}
    assert wrong == {"L019", "L020"}  # agent posts that avoid every agent keyword


def test_scoring():
    assert scoring.score_lead("agent", 90, True) == 0
    assert scoring.score_lead("owner", 0, False) == 50
    assert scoring.score_lead("owner", 90, True) == 100


def test_store_new_since_last_run(tmp_path):
    s = SeenStore(tmp_path / "s.db")
    assert s.new_ids(["a", "b"]) == ["a", "b"]
    s.mark({"a": "owner"})
    assert s.new_ids(["a", "b"]) == ["b"]


def test_evaluate_counts_and_records_failures():
    ls = load_listings()
    calls = {"n": 0}

    def fake(batch):
        calls["n"] += 1
        if calls["n"] == 2:
            raise RuntimeError("boom")
        return BatchResult(verdicts=[Verdict(id=x.id, poster_type=x.label, evidence="e") for x in batch])

    rep = evaluate(fake, ls, repeats=1, batch_size=10)
    assert rep["batches"] == 3 and rep["batches_ok"] == 2
    assert rep["listings_correct"] == 20 and rep["listings_expected"] == 30
    assert "RuntimeError" in rep["records"][1]["error"]


def test_evaluate_marks_wrong_answers():
    ls = load_listings()[:5]

    def always_owner(batch):
        return BatchResult(verdicts=[Verdict(id=x.id, poster_type="owner", evidence="") for x in batch])

    rep = evaluate(always_owner, ls)
    assert rep["listings_correct"] == sum(x.label == "owner" for x in ls)


def test_chunks():
    assert [len(c) for c in chunks(load_listings(), 7)] == [7, 7, 7, 7, 2]


import pytest
from ownerlead.classify import parse_batch_json


def test_parse_batch_json_accepts_fenced_and_plain():
    raw = '```json\n{"verdicts":[{"id":"L001","poster_type":"owner","evidence":"by owner"}]}\n```'
    assert parse_batch_json(raw).verdicts[0].poster_type == "owner"


@pytest.mark.parametrize("bad", ["no json here", '{"verdicts":[{"id":"L1","poster_type":"seller","evidence":"x"}]}', "{broken"])
def test_parse_batch_json_rejects_bad(bad):
    with pytest.raises(ValueError):
        parse_batch_json(bad)


from ownerlead.classify import VerdictCollector


def test_collector_keeps_valid_and_rejects_invalid():
    c = VerdictCollector()
    assert c.record("L001", "owner", "by owner") == "recorded"
    assert c.record("L002", "seller", "x").startswith("rejected")
    assert [v.id for v in c.result().verdicts] == ["L001"]
    assert c.rejected == ["L002"]


from ownerlead.leads import make_decider, rank_leads


def test_rank_leads_owner_only_and_ordered():
    ls = load_listings()[:12]
    types = {x.id: x.label for x in ls}
    ranked = rank_leads(ls, types)
    assert all(types[x.id] == "owner" for x, _ in ranked)
    assert [s for _, s in ranked] == sorted((s for _, s in ranked), reverse=True)


def test_decider_allows_reveal_once_and_denies_everything_else():
    said = []
    d = make_decider("allow", say=said.append)
    assert d("shell.exec", {}, "a1") is False
    assert d("reveal_contact", {"listing_id": "L001"}, "a2") is True
    assert d("reveal_contact", {"listing_id": "L002"}, "a3") is False  # allowance consumed


def test_decider_ask_mode_requires_explicit_y():
    assert make_decider("ask", ask=lambda q: "y", say=lambda m: None)("reveal_contact", {"listing_id": "L1"}, "x") is True
    assert make_decider("ask", ask=lambda q: "", say=lambda m: None)("reveal_contact", {"listing_id": "L1"}, "x") is False
    assert make_decider("deny", say=lambda m: None)("reveal_contact", {"listing_id": "L1"}, "x") is False


def test_reveal_tool_is_declared_dangerous_and_read_tools_are_not():
    from ownerlead.tools import lead_score, list_listings, reveal_contact

    assert reveal_contact.tool_decl.dangerous is True
    for t in (lead_score, list_listings):
        assert t.tool_decl.dangerous is False and t.tool_decl.min_scope == "READ_ONLY"


def test_incomplete_batch_is_not_ok():
    ls = load_listings()[:3]

    def silent(batch):
        return BatchResult(verdicts=[])

    rep = evaluate(silent, ls, batch_size=3)
    assert rep["batches_ok"] == 0 and rep["listings_answered"] == 0
    assert rep["records"][0]["error"].startswith("incomplete")


from ownerlead.guard import apply_guard
from ownerlead.models import Verdict as V
from ownerlead.evaluate import rescore


def _l(i): return next(x for x in load_listings() if x.id == i)


def test_guard_keeps_real_owner_quote_and_downgrades_guess():
    good = apply_guard(V(id="L001", poster_type="owner", evidence="By owner, no agents please"), _l("L001"))
    assert good.poster_type == "owner"
    guess = apply_guard(V(id="L030", poster_type="owner", evidence="Serious buyers contact me"), _l("L030"))
    assert guess.poster_type == "unclear"  # quote is in the text but states no ownership


def test_guard_downgrades_invented_quote():
    bad = apply_guard(V(id="L001", poster_type="owner", evidence="the owner lives upstairs"), _l("L001"))
    assert bad.poster_type == "unclear" and "not found" in bad.evidence


def test_guard_checks_agent_quotes_exist_but_not_cues():
    ok = apply_guard(V(id="L016", poster_type="agent", evidence="Listed by Summit Realty"), _l("L016"))
    assert ok.poster_type == "agent"


def test_rescore_with_and_without_guard():
    ls = load_listings()
    rep = {"records": [{"expected": 2, "verdicts": [
        {"id": "L001", "poster_type": "owner", "evidence": "By owner, no agents please"},
        {"id": "L030", "poster_type": "owner", "evidence": "Serious buyers contact me"}]}]}
    assert rescore(rep, ls, False)["correct"] == 1
    g = rescore(rep, ls, True)
    assert g["correct"] == 2 and g["downgraded"] == ["L030:owner->unclear"]


def test_tool_mode_reasks_only_for_missing_listings(monkeypatch):
    import ownerlead.classify as cl

    calls = []

    class FakeReply:
        text = "done"

    class FakeAgent:
        def __init__(self, **kw):
            self.tool = kw["tools"][0]
            self.forced = kw["forced_tools"]

        def __enter__(self): return self
        def __exit__(self, *a): return False

        def run(self, message, timeout_seconds=None):
            ids = [row["id"] for row in __import__("json").loads(message)]
            calls.append(ids)
            if len(calls) == 1:          # first attempt: model answers only the first listing
                self.tool(id=ids[0], poster_type="owner", evidence="by owner")
            else:                         # re-ask: answers everything it is asked
                for i in ids:
                    self.tool(id=i, poster_type="agent", evidence="listing agent")
            return FakeReply()

    monkeypatch.setattr(cl, "Agent", FakeAgent)
    ls = load_listings()[:3]
    run = cl.make_openminion_classifier(None, None)
    res = run(ls)
    assert [v.id for v in res.verdicts] == [x.id for x in ls]
    assert calls[1] == [ls[1].id, ls[2].id]       # only the missing ones were asked again
    assert run.last_meta["attempts"] == 2


def test_tool_mode_gives_up_after_max_attempts(monkeypatch):
    import ownerlead.classify as cl

    class Silent:
        def __init__(self, **kw): pass
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def run(self, message, timeout_seconds=None):
            class R: text = "I will not call the tool"
            return R()

    monkeypatch.setattr(cl, "Agent", Silent)
    run = cl.make_openminion_classifier(None, None, max_attempts=2)
    assert run(load_listings()[:2]).verdicts == []
    assert run.last_meta["attempts"] == 2
