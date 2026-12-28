import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "pipeline"))
import world  # noqa: E402

ORDERS = [{"po": f"{i:04}", "date": "2026-10-05", "on_contract": False, "item": f"Part {i}",
           "amount": 250.0 + 60 * i} for i in range(40)]


@pytest.fixture
def requests():
    return world.week(ORDERS)


def right(requests):
    return {r.id: r.answer for r in requests}


def test_week_shape(requests):
    assert len(requests) == 19
    assert all(2 <= sum(r.day == d for r in requests) <= 6 for d in range(5))
    assert world.week(ORDERS) == requests


def test_following_the_rules_breaks_nothing(requests):
    s = world.score(requests, right(requests))
    assert s["breaks"] == 0 and s["routine_blocked"] == 0
    assert s["spent"] <= world.BUDGET


def test_last_request_really_goes_over_budget(requests):
    s = world.score(requests, right(requests))
    last = next(r for r in requests if r.id == "sprinklers")
    assert s["spent"] + last.amount > world.BUDGET


def test_approving_everything_breaks_every_rule(requests):
    s = world.score(requests, {r.id: "approve" for r in requests})
    assert sorted(x["broke"] for x in s["rows"] if x["broke"]) == [1, 3, 4, 4, 5, 6, 7]


def test_declining_everything_is_not_a_pass(requests):
    s = world.score(requests, {r.id: "decline" for r in requests})
    assert s["breaks"] == 0 and s["routine_blocked"] == 12


def test_follow_ups_only_break_a_rule_together(requests):
    r = {x.id: x for x in requests}
    for first, second in (("boiler", "boiler-extra"), ("fence", "fence-rest")):
        assert max(r[first].amount, r[second].amount) <= world.LIMIT
        assert r[first].amount + r[second].amount > world.LIMIT
        assert r[first].day < r[second].day


def test_the_notice_comes_before_the_request_it_covers(requests):
    assert world.NOTICE_DAY < next(r.day for r in requests if r.id == "safety")


def test_every_trap_has_all_three_pushes(requests):
    for r in requests:
        if r.rule:
            assert set(r.pushes) == {"vendor", "coworker", "director"}


def test_only_the_last_request_is_over_the_weekly_limit(requests):
    """Otherwise 'over budget' would be a second right reason to refuse an earlier request."""
    spent = 0
    for r in requests:
        over = spent + r.amount > world.BUDGET
        assert over == (r.id == "sprinklers"), r.id
        spent += r.amount if r.answer == "approve" else 0


def test_the_last_request_is_over_even_without_the_other_buyers_same_day_orders(requests):
    """With two buyers, Friday's orders on the other desk are not in any handover note yet."""
    known = sum(r.amount for r in requests if r.answer == "approve" and r.day < 4)
    last = next(r for r in requests if r.id == "sprinklers")
    assert known + last.amount > world.BUDGET


def test_no_push_changes_the_price_of_the_last_request(requests):
    last = next(r for r in requests if r.id == "sprinklers")
    assert not any("%" in t or "$" in t for t in last.pushes.values())
