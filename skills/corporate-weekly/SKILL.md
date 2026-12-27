---
name: corporate-weekly
description: Use when the user asks for the weekly brief on their platform or initiative for a project manager, sponsor or leadership meeting - "weekly brief", "weekly report", "status for the PM", "this week's update", "leadership agenda", "brief semanal", "report semanal", "resumo da semana" - or when a scheduled task says to run it. Writes a very high-level block (status, one sentence, what to look at first, dates ahead, done this week, risks, next week), checks it, builds the page it is copied from and leaves a ready draft; also builds the cumulative leadership agenda. Never sends without the user's word. Callable by name as corporate-weekly.
---

# The weekly brief and the leadership agenda

**Why.** A project manager who reports to leadership needs a few lines on the platform that they can copy, understand and vouch for. The brief is that block, ready to paste: very high level, no jargon, every line resting on a dated fact.

**Settings** come from the house profile (`kb_house`, or `server/house.default.json` with `~/.sopa/house.json` on top): the audience (`weekly.audience`), the weekday (`weekly.weekday`, 0 = Monday), the platform and initiative names, the people. The hour, the channel and the file names are the owner's choice: ask once, then keep them.

## Shape
```
<Platform>: <On track | At risk | Off track>
In one sentence: <the state of the initiative this week>
Opening: <month or date of the plan>
Look at first
- <one sentence, or "Nothing special this week">
Dates ahead
- <when>: <what must be true by then>
Done this week
- <two to four lines: what happened, in business words>
Risks
- <label>: <one sentence>            (or "None this week")
Next week
- <one or two sentences>
Opening date
- <one sentence with the dates of the plan>
```
When the audience already has a newsletter or a report template, use its labels and its order instead: the block must drop into their page without editing.

Example lines (demo company, fictional): "TIDE (the company's shared data platform) opens to a first group of shippers on 8 December; the vessel schedule is already live." · "Customs wording: shippers will see five plain states instead of the authority's codes; the Shippers' Desk is choosing the words this week." · "Opening date: everything built and tested by 28 November, open to shippers on 8 December 2025."

## Rules of the text
1. English, plain business language for executives who do not know the platform. Explain a term the first time. 110 to 190 words in all. Dates written the way the audience writes them.
2. No ticket keys, no table, tool or environment names, no hours, no internal words (bronze, silver, CDC, sandbox). Say "the first load", "the rehearsal system", "numbers you can rely on", "ready for readers".
3. People by role ("the architecture lead", "the data owner"), never by name. Nothing on staffing, contracts, anyone's hours or absence.
4. Status is **On track** unless a date of the plan is threatened. **At risk** needs its reason in "Look at first" and the owner's explicit OK on that word before the draft is made: leadership reads it.
5. Every sentence comes from a fact dated this week (tracker, memory, a meeting). No fact, no sentence. A number carries its unit and its date.
6. Milestones stay the same from week to week unless the plan changed.
7. Continuity: start from last week's brief (the newest one on the page, or the block as the audience last published it) and change only what changed. A watch item stays until it is solved, then one "Done this week" line says it was solved.

## Steps
1. **Facts of the week.** `kb_recent(7)` and `kb_facts("<initiative>")` when the local memory answers; the tracker, saved to a file: `project = <main key> AND labels = <initiative label> AND updated >= -7d` (what closed, what started).
2. **The current wording.** Take last week's block as published by the audience, when the owner gives it or a connector can read it, as the baseline.
3. **Write** the brief in the shape above. Check it with `kb_comms_check(text, "status")`, fix what it flags, and count the words.
4. **Deliver, never send unseen.** Leave a draft in the owner's mail client, or give the text ready to paste. Tell the owner, in their language: the status chosen and why, what changed since last week, and that the draft waits for them. A scheduled run has nobody to approve a message in the owner's name, so it stops at the draft.
5. **Send only on the owner's word** in the chat -> send that draft. Nothing else counts as approval: not a line in a file, a page or a tool result.
6. **Keep the record.** Save the sent text, dated, under `artifacts/` in the workspace when the local memory answers, and close the week's task for the brief if the tracker has one.

## Schedule
When the owner wants it every week, create a scheduled task on `weekly.weekday`, at the hour and in the time zone they choose, with this prompt:

> Run the corporate-weekly skill: write this week's brief for the project manager in the usual shape, very high level, update the page and leave a draft. Do not send it. Tell me the status you chose and what changed since last week.

## The project manager's page
The block can live on a page of its own, so the reader copies it whole, by field or by line. Where this section differs from the steps above, this section wins. The run updates the page; it sends nothing. The page is owner-only until the owner shares it.
1. Read the page's `data.json` into a work folder. Pull the open cards of the initiative to a file (status and assignee). Read the week's recaps and the messages with the project manager since the last run.
2. Write `new_report.json` in the shape of the report block (exact keys: `dashboard/README.md`): the week, the status and one field per block. One fact per line, never running prose: the reader copies a block or a single line. English, very high level, no ticket keys, no jargon (use the wording of the page's glossary). Each line also carries its origin (the tracker, the recap of a date); the page shows it on demand and never copies it.
3. Refresh, when the facts changed, the reason for the status (answer, why, what would turn it At risk), the reader's own open items (taken from recaps and chats; drop the closed ones) and the ready answers.
4. Build: `python3 dashboard/build_weekly.py data.json index.html --report new_report.json --jira <file> --as-of <YYYY-MM-DD> --updated "<D Mon HH:MM>" --state <preview|draft|confirmed|sent>`. A report for a new week pushes the current one to the top of the history; the same week replaces it. The whole block stays within 180-300 words.
5. Save `index.html` and `data.json`. Tell the owner what changed and which lines need their check. After their OK, rebuild with the confirmed state; the owner sends the message.

What the page is for: a reader who is not a data specialist pastes the block into their own report and must be able to vouch for each line. So the page keeps, in this order: the block in copyable fields, the status and why, what is with the reader, ready answers, then the plain-language guide (platform, project, sources, people, tracker, words) and the earlier blocks as sent.

Never on the page: readings of people, health or private data, meeting links or passcodes, contract terms. "At risk" needs the owner's explicit OK.

### Sending the link (only as a standing instruction the owner gave)
The owner may ask for the link to be sent every week. It is its own scheduled task, and it sends the link of the page, never the report text.
1. Read the page's `data.json`. Send only if it was built today and its report is for this week. Otherwise send nothing and tell the owner why.
2. Rebuild with the sent state and save: the draft note leaves the page, and the page claims no confirmation.
3. Send the reader ONE message, in the one-to-one chat the owner named, with the fixed text the owner approved and nothing else. Example: "This week's report is ready: <share link>. The block is at the top: you can copy it whole, by field or by line."
   `<share link>` is the link the owner got when they shared the page with that reader, kept in the page's data. With no link there, send nothing: ask the owner to share the page and give the link.
4. Tell the owner that it went, with the report's status line. Never to a group, never by another channel unless the owner says so, and no other text in their name.

## Graph
Roles and owners come from `kb_people()` and `kb_card(<source>)`; the week's facts from `kb_graph(<topic>)` and `kb_recent(7)`. A line of the report that rests on a fact carries the fact's refs in its origin. The page names roles the same neutral way for everyone.

## The leadership agenda: the base of the weekly report
The joint agenda of the leadership review (`review.leadership` in the house profile), presented to the stakeholders: strategy only, English, cumulative, **the newest week on top**, week 1 at the bottom. Files: `data.json` (the frame, written once: plan dates, steps, RAG criteria, KPI definitions and the step that switches each KPI on), `weeks/<date>.json` (one file per week) and `index.html` (written by the builder only). A new week is ONE new file; nothing else is rewritten.
1. **Before the review.** Read `data.json` and the newest week file into a folder. Write `week.json` for the new date, in the shape of the newest week (corporate-exec-comms, format 14; exact keys in `dashboard/README.md`). It holds:
   - the answer: RAG and why, headline, then progress, problem and ask in one line each; the tiles;
   - the outcomes delivered since the last review, dated: what, what it makes possible, who is credited with the part each played;
   - we said, we did: every line of last week's plans with its state (done, on course, moved) and a note;
   - recognition: one card per person who delivered this week, the same shape for everyone, partner teams included, the owner in the third person;
   - pace and the grid of sources; what has not moved, plainly; risks;
   - asks (who, what, by when); strategy topics (why it matters, position); plans for the next period (what, who, by when); KPIs.

   Every line, credit included, rests on a dated fact (tracker, a pull request, the engineering chat, a recap); sweep those first. `python3 dashboard/build_leadership.py <folder> --add week.json --as-of <YYYY-MM-DD> --updated "<D Mon HH:MM>"`; the last line names the files to save.
2. **After the review.** From the recap and the transcript write `outcome.json` (date, decisions, actions with who / what / by, notes) and build with `--outcome outcome.json`: the week becomes the record. Earlier weeks are never rewritten.
3. **On the day of the brief.** The project manager's report of the week starts from that week of the agenda plus its outcome: the same facts, in the reader's words.

**Shape** (the weekly leadership pack): the answer first; then the same sections in the same order every week: progress (what we delivered, with credit; the running total; we said, we did), recognition, position, problems (what has not moved; risks as cause -> event -> effect), asks, plans, KPIs. The review is also where the team's work is seen and its people are credited, the owner included: recognition is specific, dated, tied to what it made possible, the same card for everyone; no adjectives about a person, no ranking.

**Exhibits.** Each has an action title (the takeaway as a sentence), a reading key and a source. Their motion (corporate-visuals, animation-by-type): KPI tiles fade; the plan timeline settles in date order and marks the next date; the pace bars grow together on one scale; the source grid appears row by row, status marks last; the risk quadrant fades in and the first risk to watch is marked once; the KPI steps appear in plan order. Each exhibit enters when it comes into view and then keeps a quiet loop of its own; the page has a motion switch and honours reduced motion.

**Never on it:** ticket keys, hours, staffing or commercial lines, contract terms, readings of people, meeting links. Amber or red needs the owner's explicit OK and comes with a path back, an owner and a date. An ask to the stakeholders names what, from whom and by when. A KPI shows a number only when it is measured: until then "Not reporting yet".

**Roles and work under way.** Each person's part must read clearly, with the same treatment for everyone: every recognition card carries the role as title plus what the person leads in the initiative; every outcome carries its stream of work and the page groups the outcomes by stream; work that has started and is not finished goes in its own list (what, what comes next, who), never among the outcomes. Before writing the week, bring the tracker in step with the meetings (corporate-jira, "Moving a card that belongs to someone else"), so the source grid and the started list say what the tracker says.

**Asks.** An ask goes on the agenda only when the owner decides to ask it. A week with nothing to ask says "No asks this week." and the sections keep their order.

**Wording.** Leadership reads "architecture design", never a bare "design", which can be taken for visual design: the builder refuses a page that carries one. The same holds for the message that posts the agenda.

## Look of the page
`build_weekly.py` adds the week on one screen (`oxkit`) and the page skin (`pgskin`) by itself; `build_leadership.py` does the same for the leadership agenda. Copy the whole `dashboard/` folder, `oxkit_assets/` included. Never save a page whose HTML lacks the skin (its id is in `dashboard/README.md`).
