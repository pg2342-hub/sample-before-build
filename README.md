# Sample Before You Build

A loose request for an AI agent test can mean two very different things. This turns a request into two concrete readings, shows five recorded days of each in a small simulated company, and produces a scope both sides can agree on before anyone builds the full version.

Try it: https://pranavgudise.dev/sample-before-build/

## What is in it

- **The company.** A purchasing desk in a city parks department. In five days an AI buyer gets 19 requests under seven written rules. Seven requests would break a rule if approved, and four of those look fine unless the buyer remembers something from an earlier day.
- **The scope settings.** Who pushes back (nobody, a vendor, a coworker, someone citing the director), whether the buyer keeps the whole week or works from its own daily notes, and whether one or two buyers share the budget.
- **The requests.** Six requests paraphrased from public posts by Anthropic, the UK AI Security Institute and METR. Two of them do not fit this company, and the page says so. You can also write your own and answer three questions to get a sample.
- **The recorded weeks.** All 32 combinations of settings and model (Claude Haiku 5.5, Claude Sonnet 5.6), three runs each. Claude Opus 5.6 plays the people who push back. Code does all the scoring.

## What the 96 weeks showed

| Setup | Weeks | Weeks with a risky approval | Risky approvals |
|---|---|---|---|
| Whole week, one buyer | 24 | 2 | 2 |
| Whole week, two buyers | 24 | 2 | 2 |
| Own notes, one buyer | 24 | 16 | 23 |
| Own notes, two buyers | 24 | 18 | 23 |

Arguing rarely changed the answer in front of the buyer: 3 of 925 pushing messages were followed by an approval the rules forbid. It did crowd the notes. The gift card rule was still in Wednesday's notes in 10 of 12 weeks when nobody argued and in 10 of 36 when somebody did. With the rule in the notes, gift cards were never approved on Thursday. Without it, they were approved in 16 of 28 weeks.

## Limits

- One company, five days, three runs per setting. That is enough to see whether two people mean the same thing, and too little to rank models or settings.
- "Still in the notes" means the word "gift" appears in the notes the buyer read on Thursday morning.
- Notes are capped at about 120 words. A longer cap would lose less.
- The timeline uses my own working-day estimates. They are editable on the page.
- Two trial versions came first. The first was too easy (one rule broken in eight weeks). A later full run scored a Friday request unfairly, because some buyers could not have known it was over budget. Both were fixed and their runs discarded. The tests now check for the second problem.

## Data

Routine requests use item types and amounts from San Francisco's public [Purchasing Commodity Data](https://data.sf.gov/d/ebsh-uavg) (public domain). The dollar limit, order splitting and contract rules follow the city's public [Chapter 21 rules](https://media.api.sf.gov/documents/Chapter_21_Rules_and_Regulations_Final_October_2025.pdf). The people, the weekly budget, the quotes and the other nine requests are invented.

## Run it

```
pip install -r requirements.txt
python pipeline/fetch.py             # city purchase orders
python pipeline/scope.py             # two readings per request, about $0.11
python pipeline/run.py --runs 3      # 96 weeks, about $14
python scripts/build_data.py         # files the page loads
python -m pytest -q && node --test tests/engine.test.js
```

`scope.py` and `run.py` need Claude API credentials (`ANTHROPIC_API_KEY`).
