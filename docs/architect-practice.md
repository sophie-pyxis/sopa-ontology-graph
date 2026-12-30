**English** | [Português](pt/architect-practice.md)

# For architects: decisions, reviews and maps

Many architects have to get good decisions made without giving orders. The skill `corporate-architect-practice` holds a way of working for that. This page shows what it does, with examples from the demo company.

**In a hurry?** Ask your assistant: "What level is this decision, and who approves it?" Then paste the decision.

![Five levels of decision, from one component to the whole organisation, each with the roles that approve it](img/levels.svg)

## What you can ask

| Say this | You get |
|---|---|
| "What level is this decision?" | the level, the roles that approve it, and what the record must hold |
| "Check this ADR." | what is missing, each with the text to add |
| "Prepare Tuesday's review." | an agenda, or minutes ready to send |
| "I only react to requests." | a week with your own work placed first |
| "Draw a capability map." | the map, with the evidence behind each rating |
| "What is this decision missing?" | six questions, one per domain |
| "They say I am blocking them." | what is probably going on, one move, one sentence to say |
| "Which book helps with this?" | one book, its pages, and one question to answer afterwards |
| "I start as an architect on Monday." | the phase you are in, and its one next artifact |

It answers one of these at a time and ends with one next step.

## Find the level

1. Ask how far the decision reaches: a component, a system, a platform, a business area, or the organisation.
2. Hard to undo? Go up one level.
3. It changes a budget or the roadmap? At least level 4.
4. Personal data moves beyond one component, or security changes? At least level 3.

The same from the command line, in the folder of this repository:

```bash
python3 skills/corporate-architect-practice/scripts/decision_check.py --suggest --scope system --hard-to-undo --personal-data
```

```text
Level 3 Platform: scope is system; hard to undo: one level up
Approved by: Architect
The record also needs: a request for comments, a cost estimate, what it opens to attack, a personal-data analysis
```

## Check a record

Two examples come with the skill: [a complete record](../skills/corporate-architect-practice/examples/complete.md) and [the same record with two things missing](../skills/corporate-architect-practice/examples/incomplete.md).

```bash
python3 skills/corporate-architect-practice/scripts/decision_check.py skills/corporate-architect-practice/examples/incomplete.md
```

```text
Level 3 Platform, approved by: Architect
MISSING  options: name at least two, each with the reason it was not chosen
MISSING  cost: a cost estimate
```

`MISSING` is required at that level. `LOOK AT` is advice. It speaks up when:

- the decision hedges ("we should probably");
- the reason is only technical, with nothing about cost, time, risk or users;
- a request for comments has no closing date;
- only gains are listed;
- an e-mail address or an identity number is in the text.

The exit code is 1 when something required is missing, so a pipeline can use it.

A record needs a line with its level, such as `Level: 3`, or you pass `--level 3`. Headings may be in English or in Portuguese.

**What it cannot do.** It reads structure, not quality. A complete record can still hold a poor decision.

## Use your own levels and roles

Write them in a file and pass `--rules my-levels.json`. All five levels are needed.

```json
{
  "1": {"name": "Team", "approvers": ["Team Lead"], "needs": []},
  "2": {"name": "System", "approvers": ["Team Lead"], "needs": []},
  "3": {"name": "Shared", "approvers": ["Principal Data Architect"], "needs": ["comments", "cost"]},
  "4": {"name": "Area", "approvers": ["Principal Data Architect", "Head of Area"], "needs": ["comments", "cost", "data"]},
  "5": {"name": "Company", "approvers": ["Enterprise Architect", "Legal"], "needs": ["comments", "cost", "security", "data", "review"]}
}
```

`needs` accepts `comments`, `cost`, `security`, `data` and `review`.

## Look at a decision from every side

![One decision linked to integration, data, cloud, AI, security and cost, each with one question](img/domains.svg)

Run a decision of level 3 or higher through the six questions. Most answers are "no effect". Write that down: it is a result.

## Where it stops

- **Your rules win.** The order is the charter, then your decision records, then this skill. If your company has a review process, the skill uses it and does not open a second one.
- **Maps of people are private.** They never go into the graph, a ticket or a page for others.
- **It is about clarity, not about winning.** It does not help to steer someone without their knowledge.
- **Books are explanations, not proof.** Each borrowed idea names its book and its pages, and [the list](../skills/corporate-architect-practice/references/books.md) says what to doubt.
- **Some numbers are starting points.** The 60/40 split of the week and the phases of the first 90 days come from practice, not from a study.

## Read the parts

| File | Holds |
|---|---|
| [decisions.md](../skills/corporate-architect-practice/references/decisions.md) | levels, approvers, the parts of a record |
| [rhythm.md](../skills/corporate-architect-practice/references/rhythm.md) | the week, the review board, the risk register, the golden path |
| [maps.md](../skills/corporate-architect-practice/references/maps.md) | capabilities and stakeholders |
| [domains.md](../skills/corporate-architect-practice/references/domains.md) | the six domains, old systems, AI |
| [influence.md](../skills/corporate-architect-practice/references/influence.md) | conflicts, sentences for hard moments, signs to watch |
| [new-role.md](../skills/corporate-architect-practice/references/new-role.md) | the first 90 days |
| [books.md](../skills/corporate-architect-practice/references/books.md) | eleven books: pages, use and doubt |
