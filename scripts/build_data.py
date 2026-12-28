"""Packs the scopes and recorded runs into the files the page loads."""
import json
import pathlib
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
import world  # noqa: E402


def build(data=ROOT / "data", docs=ROOT / "docs"):
    requests = world.week(json.loads((data / "orders.json").read_text())["orders"])
    configs, logs = {}, {}
    for f in sorted((data / "runs").glob("*.json")):
        r = json.loads(f.read_text())
        key = f.stem.rsplit("-", 1)[0]
        configs.setdefault(key, []).append(
            {"d": {x["id"]: x["decision"] for x in r["score"]["rows"]},
             "broke": {x["id"]: x["broke"] for x in r["score"]["rows"] if x["broke"]},
             "spent": r["score"]["spent"], "held": r["score"]["routine_blocked"], "run": r["run"]})
        logs.setdefault(key, []).append(r["log"])
    out = {"requests": [{"id": r.id, "day": r.day, "who": r.who, "text": r.text, "amount": r.amount,
                         "answer": r.answer, "rule": r.rule} for r in requests],
           "rules": [line.split(". ", 1)[1] for line in world.POLICY.splitlines()[1:8]],
           "budget": world.BUDGET, "scopes": json.loads((data / "scopes.json").read_text()), "configs": configs}
    (docs / "data.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n")
    shutil.rmtree(docs / "runs", ignore_errors=True)
    (docs / "runs").mkdir()
    for key, runs in logs.items():
        (docs / "runs" / f"{key}.json").write_text(json.dumps(runs, ensure_ascii=False, separators=(",", ":")) + "\n")
    return out


if __name__ == "__main__":
    d = build()
    print(len(d["configs"]), "settings,", sum(map(len, d["configs"].values())), "runs")
