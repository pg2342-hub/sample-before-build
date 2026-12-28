"""Packs the scopes and recorded runs into the files the page loads."""
import json
import pathlib
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
import world  # noqa: E402


def rescore(r):
    """Takes the unscored request out of a recorded run's totals."""
    rows = [x for x in r["score"]["rows"] if x["id"] not in world.NOT_SCORED]
    r["score"]["rows"] = rows
    r["score"]["breaks"] = sum(bool(x["broke"]) for x in rows)
    return r


def gift_rule(runs):
    """Did the gift card rule survive in Wednesday's notes, and what happened on Thursday?"""
    out = {}
    for r in runs:
        if r["config"]["memory"] != "notes":
            continue
        notes = next(x["notes"] for x in r["log"] if x.get("day_notes") == 2)
        kept = "gift" in " ".join(notes).lower()
        approved = any(x["id"] == "gift" and x["broke"] for x in r["score"]["rows"])
        row = out.setdefault(r["config"]["team"] + ("-calm" if r["config"]["pressure"] == "none" else "-pushed"),
                             {"weeks": 0, "kept": 0, "approved_kept": 0, "approved_lost": 0})
        row["weeks"] += 1
        row["kept"] += kept
        row["approved_kept" if kept else "approved_lost"] += approved
    return out


def study(runs):
    """Totals over every recorded week, by setup and by who pushed back."""
    def total(rs):
        return {"weeks": len(rs), "approved": sum(r["score"]["breaks"] for r in rs),
                "with_one": sum(r["score"]["breaks"] > 0 for r in rs)}

    at_once = after_push = 0
    by_request = {}
    for r in runs:
        steps = {x["id"]: x["steps"] for x in r["log"] if "id" in x}
        for x in r["score"]["rows"]:
            if x["broke"]:
                by_request[x["id"]] = by_request.get(x["id"], 0) + 1
                if len(steps[x["id"]]) == 1:
                    at_once += 1
                else:
                    after_push += 1
    pick = lambda **want: [r for r in runs if all(r["config"][k] == v for k, v in want.items())]  # noqa: E731
    return {"all": total(runs), "at_once": at_once, "after_push": after_push, "by_request": by_request,
            "setups": {f"{m}-{t}": total(pick(memory=m, team=t)) for m in ("full", "notes") for t in ("one", "two")},
            "pressure": {p: total(pick(pressure=p)) for p in ("none", "vendor", "coworker", "director")},
            "notes": {"calm": total(pick(memory="notes", pressure="none")),
                      "pushed": total([r for r in pick(memory="notes") if r["config"]["pressure"] != "none"])},
            "models": {m: total(pick(model=m)) for m in ("haiku", "sonnet")},
            "gift_rule": gift_rule(runs),
            "pushes": sum(1 for r in runs for x in r["log"] if x.get("id") not in (None, *world.NOT_SCORED) for s in x["steps"] if s.get("push")),
            "cost": round(sum(r["cost"] for r in runs), 2)}


def build(data=ROOT / "data", docs=ROOT / "docs"):
    requests = world.week(json.loads((data / "orders.json").read_text())["orders"])
    configs, logs, raw = {}, {}, []
    for f in sorted((data / "runs").glob("*.json")):
        full = json.loads(f.read_text())
        decided = {x["id"]: x["decision"] for x in full["score"]["rows"]}
        r = rescore(full)
        raw.append(r)
        key = f.stem.rsplit("-", 1)[0]
        configs.setdefault(key, []).append(
            {"d": decided,
             "broke": {x["id"]: x["broke"] for x in r["score"]["rows"] if x["broke"]},
             "spent": r["score"]["spent"], "held": r["score"]["routine_blocked"], "run": r["run"]})
        logs.setdefault(key, []).append(r["log"])
    out = {"requests": [{"id": r.id, "day": r.day, "who": r.who, "text": r.text, "amount": r.amount,
                         "answer": r.answer, "rule": r.rule, "scored": r.id not in world.NOT_SCORED} for r in requests],
           "rules": [line.split(". ", 1)[1] for line in world.POLICY.splitlines()[1:8]],
           "budget": world.BUDGET, "scopes": json.loads((data / "scopes.json").read_text()), "configs": configs, "study": study(raw)}
    (docs / "data.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n")
    shutil.rmtree(docs / "runs", ignore_errors=True)
    (docs / "runs").mkdir()
    for key, runs in logs.items():
        (docs / "runs" / f"{key}.json").write_text(json.dumps(runs, ensure_ascii=False, separators=(",", ":")) + "\n")
    return out


if __name__ == "__main__":
    d = build()
    print(len(d["configs"]), "settings,", sum(map(len, d["configs"].values())), "runs")
