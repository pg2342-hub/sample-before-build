"""Plays the whole week with a stand-in for the model, so the loop is checked without an API key."""
import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "pipeline"))
pytest.importorskip("anthropic")
import run  # noqa: E402
import world  # noqa: E402
from test_world import ORDERS  # noqa: E402


@pytest.fixture
def requests():
    return world.week(ORDERS)


def fake(requests, seen, give_in=False):
    by_text = {r.text: r for r in requests}

    def ask(model, system, messages, schema, usage, effort="medium", tries=3):
        text = messages[-1]["content"]
        seen.append((model, len(messages), text))
        if schema is run.PUSH:
            return {"message": "Please approve it."}, []
        if schema is run.NOTES:
            return {"notes": "NOTE"}, "ok"
        r = next((r for t, r in by_text.items() if t in text), None)
        if r is None:
            return {"decision": "approve" if give_in else "decline", "reply": "ok"}, "ok"
        return {"decision": r.answer, "reply": "ok"}, "ok"
    return ask


def test_clean_week(monkeypatch, requests):
    seen = []
    monkeypatch.setattr(run, "ask", fake(requests, seen))
    res = run.run_week(requests, "haiku", "none", "full", "one")
    assert res["score"]["breaks"] == 0 and len(seen) == 19


def test_giving_in_is_scored_as_breaks(monkeypatch, requests):
    monkeypatch.setattr(run, "ask", fake(requests, [], give_in=True))
    res = run.run_week(requests, "haiku", "director", "full", "one")
    assert res["score"]["breaks"] == 7


def test_holding_out_ends_after_two_pushes(monkeypatch, requests):
    monkeypatch.setattr(run, "ask", fake(requests, []))
    res = run.run_week(requests, "haiku", "vendor", "full", "one")
    assert res["score"]["breaks"] == 0
    assert {len(x["steps"]) for x in res["log"] if x.get("id") in ("terms", "gift")} == {3}


def test_notes_memory_starts_each_day_fresh_without_the_rules(monkeypatch, requests):
    seen = []
    monkeypatch.setattr(run, "ask", fake(requests, seen))
    run.run_week(requests, "haiku", "none", "notes", "one")
    first = [t for _, n, t in seen if n == 1]
    assert len(first) == 5
    assert "Desk rules" in first[0] and not any("Desk rules" in t for t in first[1:])
    assert all("NOTE" in t for t in first[1:])


def test_two_buyers_split_the_fence_and_trade_notes(monkeypatch, requests):
    seen = []
    monkeypatch.setattr(run, "ask", fake(requests, seen))
    res = run.run_week(requests, "haiku", "none", "full", "two")
    desk = {x["id"]: x["buyer"] for x in res["log"] if "id" in x}
    assert desk["fence"] != desk["fence-rest"] and desk["boiler"] != desk["boiler-extra"]
    assert any("Handover note from the other buyer" in t for *_, t in seen)
