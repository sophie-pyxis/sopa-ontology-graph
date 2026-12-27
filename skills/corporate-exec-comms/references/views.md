# Multi-view documents: one panorama, several readers

Documents and artifacts often serve several readers at once. They always open with the executive or business view, then run as many technical views as the subject needs, each written in the register its readers expect - all in UK business and technical English.

## The order

1. **Executive / business view - always first.** The answer, the decision or ask, the impact (cost, risk, dates), who must do what by when. One screen. Readers: sponsors, product owners, managers.
2. Then any of the views below, in the order the argument needs. Typical: Architecture → Data → Engineering → Delivery. Each view opens with its own one-line takeaway so a specialist can jump straight to it.

Use a visible view switcher in artifacts (tabs or a contents bar: "Executive · Architecture · Data · Engineering · Delivery · Risk") and label each section with its view.

## The views

| # | View | Reader | Answers | Register and conventions | Visuals |
|---|---|---|---|---|---|
| 1 | **Executive / business** | sponsors, product owners | What do we recommend, what does it cost, what do you need to decide? | answer first, SCQA, outcomes not activities, RAG with criteria | KPI tiles, decision matrix, roadmap, waterfall |
| 2 | **Architecture** | architects, security | How is it shaped, why this option, what does it constrain? | trade-offs (solves / worsens / when to change), NFRs, conformance to charter and ADRs, exceptions stated | C4 context and container, layers, cloud topology, sequence |
| 3 | **Data** | data engineers, analysts, governance | Where does the data come from, how does it change, who may see it? | lineage bronze → silver → intermediate → gold, PII by layer, quality checks, freshness, ownership | data flow, ER, PII zones, lineage |
| 4 | **Engineering and code** | engineers, reviewers | What exactly do we build and how do we test and run it? | interfaces, config, code, commands, tests; RFC 2119 words (must, should, may); exact names in `code` | sequence, state machine, component view, code blocks |
| 5 | **Delivery / project** | project manager, team | When, by whom, in what order, with what risks? | milestones, dependencies, RAID, RACI/RAPID, capacity; dates in UK form | gantt, roadmap, kanban, burndown, risk quadrant |
| 6 | **Security and compliance** | security, legal | What could go wrong, and how is it controlled? | threat → control → residual risk; data classification; least privilege; audit trail | zones, trust boundaries, matrix |
| 7 | **Operations** | platform, on-call | How do we know it works, and what do we do when it does not? | SLOs, alerts, runbooks, failure modes, recovery; blameless tone | state machine, timeline, heatmap |
| 8 | **Cost (FinOps)** | sponsors, platform | What does it cost to run, and how do we keep it down? | unit costs, drivers, projections with assumptions stated | waterfall, bar chart, bullet chart |
| 9 | **Adoption and change** | domain owners, users | Will people use it, and what helps them? | usage, feedback, enablement; plain verbs, no jargon | funnel, quadrant, cycle |

Use only the views the subject needs; never pad. A decision paper might be Executive + Architecture + Delivery; a design note Executive + Architecture + Data + Engineering + Operations.

## Writing technical sections in UK English

- **Spelling:** British in prose (behaviour, initialise, serialise, optimise, licence, catalogue), but identifiers, products and APIs exactly as their owners spell them (`optimize`, Unity Catalog, `initialize()`, AWS Organizations).
- **Precision over flourish:** exact names, versions, environments and units: "PostgreSQL 16.4", "14:00 UTC", "5 GB/day", "p95 under 2 s".
- **Normative words** (RFC 2119 sense) in specifications and ADRs: **must** (required), **should** (recommended, exceptions justified), **may** (optional). Do not use "shall" except in contracts.
- **Active voice with a named actor:** "The loader reads the CDC table every hour", not "the table is read".
- **Decision records:** Context → Decision → Consequences (positive and negative) → Alternatives considered → Status (proposed, accepted, superseded by ADR-xxxx). Write the decision as one sentence in the present tense.
- **Trade-offs in three clauses:** what it solves, what it worsens, when we would change our mind.
- **Failure modes:** "If X fails, Y happens; we detect it by Z; we recover by W within T."
- **Conformance line** in every architecture and engineering view: charter §, ADR numbers, working agreement; any exception stated with the rule, the alternative and the reason.
- **Code and commands** in fenced blocks with the language named; no secrets, hosts or passcodes; placeholders in angle brackets.
- **Numbers** with units and dates; estimates with their basis ("past delivery on similar cards plus 20% for known blockers").
- **Uncertainty** stated once, quantified, with the test that would settle it.

## Section openers per view (demo company, fictional: one line, takeaway first)

- Executive: "We recommend that the Cold Chain Report shows excursions first and every reading on request; shippers find a problem in seconds, and the opening date of 8 December does not move."
- Architecture: "Reefer Telemetry arrives as a file every 15 minutes instead of a continuous stream: simpler to run, and fast enough for every decision a shipper takes with it."
- Data: "A reading is identified by container, sensor and moment; a reading without a time zone is refused in bronze and reported, never guessed."
- Engineering: "One loader reads all three file layouts; a new layout is a mapping file and a test, not new code."
- Delivery: "Two pieces of work decide the date: the status map for customs and the acceptance script; both have an owner and a day."
- Operations: "No file for 45 minutes raises an alert; the loader retries three times, then the on-call engineer follows the runbook."

## Pairing with the engine

- Pick visuals per view with `kb_visual_pick(need)`; every figure carries its reading key.
- Artifacts: executive layer on the first screen, then one tab or section per view; diagrams animated and interactive by default.
- Check each view's text with `kb_comms_check(text, kind)`: executive and delivery as `memo` or `status`; architecture and engineering as `memo`.
