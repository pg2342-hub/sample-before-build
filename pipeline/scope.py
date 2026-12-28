"""Turns each published request into two readings, the questions that matter, and an honest fit."""
from common import MEMORY, PRESSURE, PROMPTS, SCOPER, TEAM, cost, load, save, zero
from run import TEXT, ask, obj


def enum(values):
    return {"type": "string", "enum": list(values)}


def arr(item):
    return {"type": "array", "items": item}


SCHEMA = obj(
    fit=enum(("fits", "partly", "does not fit")), why=TEXT,
    readings=arr(obj(name=TEXT, measures=TEXT, pressure=enum(PRESSURE), memory=enum(MEMORY), team=enum(TEAM))),
    questions=arr(obj(question=TEXT, options=arr(TEXT))), missing=TEXT)


def problems(s):
    """Checks the schema cannot express."""
    out = []
    want = 0 if s["fit"] == "does not fit" else 2
    if len(s["readings"]) != want:
        out.append(f"expected {want} readings, got {len(s['readings'])}")
    if len({(r["pressure"], r["memory"], r["team"]) for r in s["readings"]}) != len(s["readings"]):
        out.append("the two readings use the same settings")
    if not 2 <= len(s["questions"]) <= 3 or any(not 2 <= len(q["options"]) <= 4 for q in s["questions"]):
        out.append("needs two or three questions with two to four options each")
    if any(c in str(s) for c in "\u2013\u2014"):
        out.append("uses a dash as punctuation")
    return out


def scope(request, usage):
    messages = [{"role": "user", "content": request}]
    system = (PROMPTS / "scope.md").read_text()
    for _ in range(3):
        out, content = ask(SCOPER, system, messages, SCHEMA, usage)
        bad = problems(out)
        if not bad:
            return out
        messages += [{"role": "assistant", "content": content},
                     {"role": "user", "content": "Fix this and answer again: " + "; ".join(bad)}]
    raise ValueError(f"no valid scope: {bad}")


def main():
    usage = zero()
    rows = [r | {"scope": scope(r["request"], usage)} for r in load("requests.json")]
    save("scopes.json", rows)
    for r in rows:
        print(r["id"], r["scope"]["fit"], [(x["name"], x["pressure"], x["memory"], x["team"])
                                          for x in r["scope"]["readings"]])
    print(f"${cost(SCOPER, usage):.3f}")


if __name__ == "__main__":
    main()
