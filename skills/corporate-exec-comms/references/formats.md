# Formats: when, how, and what to pair them with

Every format below follows the same spine: answer first, grouped support, owned and dated actions, a visual where a picture beats a paragraph. Run `kb_comms_check(text, kind)` with the kind given in brackets.

---

## 1. Teams/Slack post (kind: message)

**When:** a quick update, a nudge, a short ask, a link to something bigger.
**House header (always):** the first line is the topic in square brackets, a hyphen and `Action required`:

```
[Clearance states] - Action required
```

- The label is always **Action required**; line 2 then says exactly what is needed, from whom, by when. Recaps keep their own bracketed title (`[Meeting Recap, 14 October]`).
- Keep the topic short and stable so the thread is easy to find again. Example (demo company): `[Clearance states]`, `[Arrival Board]`, `[Pilot calendar]`.

**Shape:** header line, then 2-6 lines. Line 2 is the point. Bold or a short label helps scanning on a phone. Example (demo company):

```
[Clearance states] - Action required
Idris, please choose the wording shippers will see for the five clearance states by 5pm UTC on Wednesday 22 October.
Three options for each state are in the table, with my preference marked: <artifact link>
If the date passes, we will build with the marked options and you can still change the text until Friday 28 November.
```

- One ask per post. If there are three asks, write three lines, each starting with the person's name.
- No "Hi, hope you're well" preamble in channels; a warm closing line is fine ("Thank you, all.").
- Visual: link the living artifact or attach one exhibit; never paste a long table.

## 2. Request email or ticket (kind: email)

**When:** asking another team for access, a review, data, a change (DBA, network, security, a source owner).
**Subject:** purpose + ask + date - "Action required by Fri 24 Oct: sample of 200 corrected manifests (staging)". UK-friendly labels: "Action required", "Decision needed", "For information", "For review".
**Shape:**
1. The ask in one sentence (what, by when).
2. Why it matters (one or two lines; the decision or plan it unblocks).
3. Exactly what is needed (bullet list: host, database, role, scope, environment), acceptance criteria.
4. Who to contact, and what happens next.
5. Close: "Many thanks in advance" / "Kind regards".

Phrases: "Could I ask you to…", "I'd be grateful if you could…", "Would you be able to… by…?", "For the avoidance of doubt, the sample may be anonymised."
Never put passwords, keys or meeting passcodes in the request. Visual: a sequence diagram of the request path or the state of each ticket.

## 3. Meeting recap (kind: recap)

See `recap.md`. Send within 24 hours, the same day for fast-moving work. Decisions apart from actions; every action "Name: action by date".

## 4. Status report (kind: status)

**When:** weekly or fortnightly progress to a sponsor or steering group.
**Shape:**
1. **Overall: Amber** - one line why, one line on the path to green (owner, date).
2. Areas rated separately (Red / Amber / Green against written criteria; no "mostly green").
3. Done since last report (3-5 outcomes, not activities).
4. Next period (3-5 outcomes with dates).
5. Risks and issues needing attention (cause → event → effect, owner, mitigation, date).
6. Decisions or help needed (who, by when).

RAG rules: write the criteria down once (e.g. Green = on plan; Amber = at risk, recoverable within the phase; Red = off plan, needs a decision or resources). Red or Amber always comes with a path to green, an owner and a date.
Visuals: progress bars with RAG dots, burndown or burnup, kanban snapshot, risk quadrant.

## 5. Decision paper (kind: decision)

**When:** someone must choose between options (architecture, scope, sequencing, spend). UK board convention: every paper says what it is **for**.
**Cover block.** Example (demo company): should the Cold Chain Report show every reading or only the excursions?
```
Paper for: Decision        Decision needed by: Thursday 23 October 2025
Owner (R): Nadia Reyes     Decides (D): Priya Raman     Input (I): Idris, Owen     Agree (A): Security
```
**Body (SCQA, one to two pages):**
1. **Recommendation** - one paragraph the reader can accept or reject ("I recommend we… because…").
2. **Situation and complication** - what is agreed, what changed, the question that follows.
3. **Options** - including "do nothing"; for each: what it solves, what it worsens, cost, risk, when we would change our mind.
4. **Why the recommendation wins** - 2-4 grouped reasons with evidence.
5. **Risks and mitigations**, **dependencies**.
6. **What happens next** if approved (owners, dates) and if not.

Phrase the ask so the decider can say yes or no. Visuals: decision matrix (Harvey balls, weights), options cards, before/after compare, cost waterfall.

## 6. Escalation note (kind: escalation)

**When:** something is blocked and needs a more senior hand; escalate early, factually, without blame.
**Shape:**
1. **The ask** - what you need, from whom, by when.
2. **Impact** - what slips, by how much, cost or risk, who is affected.
3. **What has been tried** - dates, people, outcomes.
4. **Options** - with your recommendation.
5. **If nothing changes** - the consequence and the date it bites.

Tone: measured and specific. "I'm conscious this needs your intervention" rather than "urgent!!". Visuals: timeline of the delay, sequence of the request path, fishbone of causes.

## 7. Steering committee deck (kind: deck)

**When:** SteerCo, quarterly or monthly exec reviews, a proposal presented live.
**Build:** write the ghost deck first (action titles only), test that the titles alone tell the story, then build each slide.
**Order:** title → executive summary (the whole answer) → 3-6 sections, one per key line → decisions needed → next steps (owners, dates) → appendix.
**Each slide:** sentence headline that states the takeaway (assertion), visual evidence below, source line, reading key; one message per slide.
Visuals: KPI tiles, roadmap, gantt, risk quadrant, waterfall, decision matrix, C4 context.

## 8. Narrative memo / pre-read (kind: memo)

**When:** a complex proposal that deserves real reading (Amazon-style narrative), or a briefing before a big meeting.
**Shape:** 2-6 pages of full prose with topic sentences; the answer in the first paragraph; sections that follow the key lines; FAQs at the end for anticipated objections; 2-4 exhibits embedded where they prove a point. Readers read it in the first minutes of the meeting, so it must stand alone.

## 9. Design note or ADR for executives (kind: memo)

**When:** a new architecture, a change to the usual route, an exception to the charter or an ADR.
**Shape:** decision in one sentence → context → options considered → consequences (good and bad) → conformance (charter §, ADR numbers, exceptions proposed) → next steps. Validate with the corporate-standards skill.
Visuals: C4 context/container, layers, data flow with PII by layer, cloud topology.

## 10. Stakeholder update (kind: email)

**When:** fortnightly or monthly to wider stakeholders.
**Shape:** three headline outcomes → one chart of progress → what is coming → where we need help. Keep it to one screen; link the living artifact for depth.

## 11. RAID entry (kind: message)

Write risks as cause → event → effect: "Because the customs authority changes its code list twice a year (cause), a code we do not know may arrive after the freeze (event), leaving some declarations without a clear state on the tracker (effect)." Add owner, likelihood × impact, mitigation, review date. Issues: what happened, impact, owner, next step, date.

## 12. Post-incident review (kind: memo)

Blameless. Impact and current status first; timeline (one time zone, named); root cause (5 whys or fishbone); what went well; actions with owners and dates. Visuals: timeline, fishbone.

## 13. Article or LinkedIn/DEV post (kind: article)

The insight in the first two lines; one argument developed with evidence; a practical takeaway; original diagrams only (never client data, names or contract terms). UK spelling throughout; sentence case title; no hashtag clutter (three at most).

---

## 14. Weekly leadership pack (kind: status)

**When:** the agenda of a weekly leadership or sponsor meeting that is also its record: shared before, presented there, completed after. The meeting is also where the team's work is seen and its people are credited, the author included.
**Why this shape (sources.md, "Leadership updates, progress and recognition"):** progress in meaningful work is the strongest positive event of a working day, so delivered work is shown first and shown as progress; recognition works when it is specific, timely, authentic and spread fairly; a report with only good news is not believed; a fixed order every week builds trust; last week's plans must reappear as this week's progress.
**Order, the same every week:**
1. **The answer:** headline (governing thought), overall RAG with one line why, then three lines: Progress, Problem, Ask. A decider can stop here.
2. **Progress: what we delivered.** Outcomes, not activities; one line each, dated; under each, what it makes possible and who is credited (name and part played). Then the running total since the start, and **we said, we did**: each commitment of the last meeting with its state (done, on course, moved) and the evidence.
3. **Recognition: who made it happen.** One card per person, the same shape for everyone, alphabetical: what the person did (specific and dated) and what it made possible (situation, behaviour, impact). Partner teams count. No adjectives about the person, no ranking, no reading of anyone; the author appears in the third person, in the same card as the others.
4. **Position:** the pace against the calendar and where each workstream stands.
5. **Problems:** what has not moved yet, plainly, then the risks as cause -> event -> effect with owner, mitigation and review date.
6. **Asks:** decisions and help needed: what, from whom, by when.
7. **Plans:** the strategy topics (why it matters, position) and the commitments for the next period, each with an owner and a date; they come back next week under "we said, we did".
8. **KPIs**, then, after the meeting, **what was decided**.
**Rules:** every credit and every recognition line rests on a dated fact (a ticket, a pull request, a message, a recap); nothing is credited that is not done; the same people are not credited by habit: a week without a contribution has no card; amber or red needs the owner's OK. Never: hours, staffing, commercial terms, readings of people, private details.
Visuals: tiles, cumulative columns of outcomes, a we-said-we-did table, recognition cards, pace bars, a workstream grid, a risk quadrant, a KPI stepper. Builder: `dashboard/build_leadership.py`.

## Opening and closing moves (all formats)

| Move | UK business phrasing |
|---|---|
| Follow-up | "Further to our conversation this morning, …" / "Following on from Tuesday's design review, …" |
| Purpose | "I'm writing to ask for…" / "A short note to confirm…" / "For decision: …" |
| Ask | "Could you…", "I'd be grateful if you could…", "Please could you… by Friday?" |
| Propose | "I'd suggest we…", "My recommendation is…", "On balance, I'd favour…" |
| Flag | "Just to flag that…", "I'm conscious that…", "One point to be aware of:" |
| Disagree | "I see it slightly differently:", "I'm not sure that holds, because…", "I'd question whether…" |
| Default | "Unless I hear otherwise by Friday, I'll proceed with…" |
| Close | "Happy to discuss.", "Do let me know if anything is unclear.", "Many thanks.", "Kind regards," / "Best regards," / "Cheers," (team) |
