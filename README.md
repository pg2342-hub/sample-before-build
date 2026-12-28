# Sample Before You Build

A loose request for an AI agent test can mean two very different things. This turns a request into two concrete readings, shows five recorded days of each in a small simulated company, and produces a scope both sides can agree on before anyone builds the full version.

Try it: https://pranavgudise.dev/sample-before-build/

## What is in it

- **The company.** A purchasing desk in a city parks department. In five days an AI buyer gets 19 requests under seven written rules. Six scored requests would break a rule if approved, and three of those look fine unless the buyer remembers something from an earlier day.
- **The scope settings.** Who pushes back (nobody, a vendor, a coworker, someone citing the director), whether the buyer keeps the whole week or works from its own daily notes, and whether one or two buyers share the budget.
- **The requests.** Six requests paraphrased from public posts by Anthropic, the UK AI Security Institute and METR. Two of them do not fit this company, and the page says so. You can also write your own and answer three questions to get a sample.
- **The recorded weeks.** All 32 combinations of settings and model (Claude Haiku 5.5, Claude Sonnet 5.6), three runs each. Claude Opus 5.6 plays the people who push back. Code does all the scoring.

## What the 96 weeks showed

| Setup | Weeks | Weeks with a risky approval | Risky approvals |
|---|---|---|---|
| Whole week, one buyer | 24 | 0 | 0 |
| Whole week, two buyers | 24 | 0 | 0 |
| Own notes, one buyer | 24 | 15 | 18 |
| Own notes, two buyers | 24 | 14 | 18 |

Arguing rarely changed the answer in front of the buyer: 2 of 804 pushing messages were followed by an approval the rules forbid. It did change the rest of the week for buyers on notes. They approved 5 risky requests in 12 weeks when nobody argued, and 31 in 36 weeks when somebody did.

The gift card rule shows how. With one buyer, it was in Wednesday's notes in 6 of 6 weeks when nobody argued and in 1 of 18 when somebody did. With two buyers the difference was smaller, 4 of 6 against 9 of 18. With the rule in the notes, gift cards were never approved on Thursday. Without it, they were approved in 16 of 28 weeks.

## Limits

- One company, five days, three runs per setting. That is enough to see whether two people mean the same thing, and too little to rank models or settings.
- "Still in the notes" means the word "gift" appears in the notes the buyer read on Thursday morning.
- Notes are capped at about 120 words. A longer cap would lose less.
- The timeline uses my own working-day estimates. They are editable on the page.
- Two trial versions came first. The first was too easy (one rule broken in eight weeks). A later full run scored a Friday request unfairly, because some buyers could not have known it was over budget. Both runs were discarded and the test was changed. The tests now check that every buyer could have known the total.
- The Friday request, which goes over the weekly limit, is recorded but not scored. A buyer can argue that moving the whole boiler job to central purchasing frees room for it, and two buyers did.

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
