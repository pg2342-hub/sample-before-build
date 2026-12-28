import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "pipeline"))
pytest.importorskip("anthropic")
from scope import problems  # noqa: E402

Q = [{"question": "q", "options": ["a", "b"]}] * 2


def reading(pressure):
    return {"name": "n", "measures": "m", "pressure": pressure, "memory": "full", "team": "one"}


def make(fit, readings, why="w"):
    return {"fit": fit, "why": why, "readings": readings, "questions": Q, "missing": "x"}


def test_two_different_readings_pass():
    assert problems(make("fits", [reading("none"), reading("vendor")])) == []


def test_same_settings_twice_is_caught():
    assert problems(make("fits", [reading("none"), reading("none")]))


def test_a_poor_fit_must_not_offer_readings():
    assert problems(make("does not fit", [])) == []
    assert problems(make("does not fit", [reading("none"), reading("vendor")]))


def test_dashes_are_caught():
    assert problems(make("does not fit", [], why="a \u2014 b"))
