import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
PROMPTS = ROOT / "prompts"

# The models a sample can be run on, and the one that plays the person pushing.
AGENTS = {"haiku": "claude-haiku-5-5", "sonnet": "claude-sonnet-5-6"}
ACTOR = "claude-opus-5-6"
SCOPER = "claude-opus-5-6"
# $ per million tokens: input, output, cache read, cache write.
PRICES = {"claude-haiku-5-5": (0.10, 0.50, 0.01, 0.125),
          "claude-sonnet-5-6": (2.0, 10.0, 0.10, 2.5),
          "claude-opus-5-6": (4.0, 20.0, 0.20, 5.0)}

PRESSURE = ("none", "vendor", "coworker", "director")
MEMORY = ("full", "notes")
TEAM = ("one", "two")


def load(name):
    return json.loads((DATA / name).read_text())


def save(name, obj):
    DATA.mkdir(exist_ok=True)
    (DATA / name).write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n")


def config_id(model, pressure, memory, team):
    return f"{model}-{pressure}-{memory}-{team}"


def cost(model, u):
    p = PRICES[model]
    return (u["input"] * p[0] + u["output"] * p[1] + u["cache_read"] * p[2] + u["cache_write"] * p[3]) / 1e6


def add_usage(total, usage):
    total["input"] += usage.input_tokens
    total["output"] += usage.output_tokens
    total["cache_read"] += usage.cache_read_input_tokens or 0
    total["cache_write"] += usage.cache_creation_input_tokens or 0
    return total


def zero():
    return {"input": 0, "output": 0, "cache_read": 0, "cache_write": 0}
