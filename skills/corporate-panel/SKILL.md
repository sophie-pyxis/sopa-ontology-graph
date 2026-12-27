---
name: corporate-panel
description: Use when the user asks to run, refresh, rebuild or check their own daily work report - "my panel", "daily report", "rebuild my dashboard", "what should I do today", "am I doing well?", "what do people think of my work", "my progress over time", "evidence vault", "meu painel", "report diário", "estou indo bem?", "minha evolução" - or when a scheduled task says to run the morning panel. A personal, private, long page - who the owner is on the project, what to do today, deadlines, load, every source, the people around the work, the mirror. Callable by name as corporate-panel. Pulls the owner's tracker issues and calendar, merges them with the last run's data, rebuilds the page with the plugin's builder and updates the artifact. Reads only - sends no message and changes no ticket.
---

# The daily panel

The panel is the owner's own page (private, dark theme): the three actions of the day, deadlines, load against hours, progress per source, who waits on whom. It is rebuilt from data and never edited by hand. One run = one new version of the same artifact.

- **Settings** come from the house profile (`kb_house`, or `server/house.default.json` with `~/.sopa/house.json` on top): title (`panel.title`), weekly hours (`panel.hours_per_week`), owner, initiative, sources, steps, tracker keys, time zone (`clock.timezone`).
- **Artifact**: files `index.html` + `data.json` + `mirror.json` (the mirror's own copy), owner-only. The first run creates it and records it in the register of artifacts (section "One refresh"); every later run updates that one. Never change who can open it. With no artifact service in the client, the same files stay in a local folder the owner chooses.
- **Builder**: `dashboard/` in this plugin (`make_data.py`, `build_panel.py`, `panel_template.html`); engine: `server/`. Both sit two levels above this skill's base directory. Copy the two folders to a work folder and run them there; never edit the plugin's copies.
- **Data keys**: this skill says what goes in. The exact key names and shapes are in `dashboard/README.md`: read it before writing any JSON, never write a key from memory.

## Rules of the run
1. Read-only towards everyone else: no message sent, no ticket created, edited or moved, no calendar change. The only write is the panel artifact.
2. Never an empty or half panel. The tracker cannot be read -> stop, keep the last version, say so in one line. Only the calendar or the local memory is missing -> build without it and name it in the list of stale inputs, so the page says what is old.
3. Nothing invented. Every pending line carries the words it came from (a ticket, a meeting line, a message) and its date. No evidence, no line. At most five lines per list.
4. Never in the page or in its data: meeting links, passcodes, e-mail bodies, credentials, health or private-life detail of anyone.
5. The panel is long on purpose: the first screen is enough to start the day, and the rest is there to be read in depth. Default target **10,000 words or more** (the footer prints the count; the last run's count is the floor); an owner who wants a short panel says so once, and that becomes the target. Every section carries prose: summary, who the owner is here, what to do, step-by-step guides for the day's actions, the weekly brief, deadlines, calendar, load, plan, sources, measures, politics, open questions, decisions, risks, artifacts, glossary, how the page is made. Short, plain sentences; one idea each; absolute dates.
6. **Cards are shown as boards, never as written lists**: the owner's open cards by horizon (in progress, next 14 days, one column per month, no date) and each source as a lane with one column per step of the plan. Prose names a card only to explain it. A block of source text can ask for its board by naming the epic (field in the README).
7. **Nothing about people is fixed.** The personal part (open by default; "Meeting mode" hides it when the screen is shared) holds: the mirror (its own section below), who the owner is here (their role and social role), the reading of the room, meeting by meeting, the people (today's stance per person on top of a dated log) and the politics. Every run looks for new evidence since the last one - meetings (recap or transcript), chat and e-mail messages to or about the owner, ticket comments that mention them - and:
   - adds each new meeting: date, title, summary, what was decided, what falls to the owner, what falls to others, tone, reading, and what it meant for the owner (the last six are kept);
   - adds one line per relevant act to the log: who, date, where, the fact, the tone, the reading, the kind of act (`decides`, `praises`, `supports`, `seeks`, `negotiates`, `limits`, `context`), what the person wanted when they wanted something (a decision, a review, a plan, a text, clarity), and whether it was addressed to the owner. The fact carries the exact words when there are any; the tone is -2..+2 for the message or act (written text one step toward neutral); the reading is one plain sentence. The log is never cut; the people section shows the newest twelve;
   - rewrites a person's stance only when the log supports it, and says what moved it; rewrites the politics and the "who I am here" text only where a fact changed.

   Readings follow the corporate-people-reading skill: evidence and a confidence level on every verdict, the mundane explanation first, one incident is a data point and a pattern needs three dated ones, same evidence = same reading, judgements on acts and on trust per subject, never on a person's worth; no health or private-life detail of anyone. No new evidence for a person = no new line. The artifact stays owner-only; if the owner asks to share the panel, warn them about the personal part first.
8. Ticket keys as the tracker has them today; titles follow the naming standard (corporate-jira).
9. The house time zone; dates absolute ("Friday 17 October"), never "tomorrow".

## Written for the literal reader
The page helps every reader, on a good day and on a tired one, because nothing on it has to be guessed.
- Explicit subtext: a reading is a plain sentence, next to the words that support it and its confidence.
- One next step: the page names one next decision and at most four steps, each with its minutes.
- Named ambiguity: a vague ask or date is shown as vague, with the question that would settle it.
- Stable order: the same sections in the same place every day; a change is marked, never silent.

## Steps
1. **The last run's data.** `data.json` of the artifact -> `prev.json`. No file yet: start without `--prev` (the demo data, or the first-run seed described in `dashboard/README.md`).
2. **The owner's tracker issues.** In Jira, a search with `project in (<keys>) AND assignee = currentUser() AND statusCategory != Done ORDER BY duedate ASC`, fields summary, status, duedate, issuetype, labels, up to 100 results, saved to a file -> `mine.json`. Results stay in files, out of the conversation. `<keys>` = `tracker.keys` in the house profile.
3. **Every open card of the initiative** (owners, progress): the same search with `project = <main key> AND labels = <initiative label> AND statusCategory != Done ORDER BY key ASC` and the assignee added to the fields -> `all.json`. More than 100 cards: split by key range and merge the `issues` of the two files.
4. **Cards closed since the last run.** The same search with `statusCategory = Done AND resolved >= -7d` -> `done.json`, passed as `--jira-done done.json`. A card named there leaves the open cards and counts as done for its source. A card is closed only when the tracker says so, never because another result lacks it.
5. **Calendar.** The next 8 days from the calendar connector, saved to a file -> `cal.json`. Only subject, start and end are used.
6. **Notes of the day** -> `notes.json`: what waits on the owner, what waits on others, what changed, what is stale, the long text sections, new meetings, new readings, stances that moved. Carry the open pending lines of `prev.json`, dropping the ones the tracker shows closed; add a line only with evidence since the last run. Rewrite the summary (six paragraphs: where we are, what moves, what is stuck, what changed, what needs attention, what can wait) and the "what to do" text every day; rewrite the other text sections only where a fact changed, keeping every other sentence. Meetings and messages come from the connectors the client has, saved to files and read there; `kb_recent(1)` when the local memory answers. If it does not answer, name the local memory among the stale inputs and go on.
7. **Merge and build.**
   ```bash
   python3 make_data.py --as-of <YYYY-MM-DD> --updated "<D Mon HH:MM>" --jira mine.json --jira-all all.json --jira-done done.json \
       --calendar cal.json --prev prev.json --notes notes.json --out data.json
   SOPA_SERVER=<work>/server python3 build_panel.py data.json index.html
   ```
8. **Check before saving.** The build exits clean and reports its figures; `index.html` holds the boards (the owner's cards and one lane per source), the mirror and at least the target number of words (the footer prints the count); no file contains a meeting link, a passcode or a credential; no label under 12 px. With a browser at hand: open at 1440 and 390 px, no page error, no horizontal overflow, every figure plays its entrance. A failed check = no save; say which check failed.
9. **Save.** Read the live version of the artifact first, then publish `index.html`, `data.json` and `mirror.json` on top of it. Owner-only stays owner-only.
10. **On the day of the weekly brief** (`weekly.weekday`) the first action of the day is that brief (skill `corporate-weekly`): the panel says "draft ready" once that skill has left the draft; the panel itself never writes or sends it.
11. **Tell the owner**, in their language, six lines at most: the three actions of the day with their keys, what changed since the last run, what is stale. No recap of the steps.

## Schedule
When the owner wants it every working day, create a scheduled task at the hour and in the time zone they choose, with this prompt:

> Run the corporate-panel skill: rebuild my panel from today's tracker and calendar and update the artifact. Read-only: send nothing, change no ticket. If the tracker cannot be read, keep the last panel and say so.

A scheduled run has nobody to ask: take the most reasonable reading, never guess a fact, and hold anything that is not the panel.

## People view
The people section is a table grouped by who decides and who builds (no radial figure): people as a table, the owner in the third person by role.

## Graph
- Start the run with `kb_consolidate` and `kb_check` (no server tools: `python3 <the plugin folder>/server/graph.py "<workspace>/_graph" consolidate`, then `check`). An error goes among the stale inputs as "memory: <error>".
- People, roles and who builds what come from `kb_people()` (`graph.py ... people`), not from the last run's text. What changed in memory since then: `kb_recent(1)` (`graph.py ... changes 1`).
- A new fact of the day goes in with `kb_fact_put`; a changed owner or role with `kb_link`. The panel never edits `current-facts.md`.

## One refresh: never rebuild from scratch, keep the depth, touch only what is live
One read feeds the panel (every run) and the project manager's page (on its weekday).

**Which artifacts may be written: `dashboard/artifacts.json`, read through `dashboard/guard.py`** (`guard.py list`, `guard.py may <id|slug> [--asked]`). live = any routine; weekly = on its weekday; on_request = only when the owner asks for that artifact by name in the chat; closed = superseded, and the plugin's hook still asks the owner to confirm. Not in the list = on_request. A new state the owner decides goes in the notes of the day as an entry of the register (id, title, slug, state, why, since when, link): it is kept in the panel's data, wins over the file and shows on the page.
1. Read once into a day folder: `mine.json`, `all.json`, `done.json`, `mine_done.json` (the owner's issues with `statusCategory = Done`, with their resolution date), `cal.json`, the panel's `data.json` as `panel_prev.json` and its `mirror.json`; on the weekly day also `weekly_prev.json`.
2. Write only the delta: `notes.json` with the blocks of the panel whose facts changed (the recap, the six paragraphs, the pending lines, new readings); `weekly_patch.json` and `new_report.json` only when the project manager's page changes. Every block not named is carried over word for word: the depth accumulates, it is never rewritten.
3. `python3 dashboard/refresh.py --dir <day folder> --as-of <YYYY-MM-DD> --updated "<D Mon HH:MM>"`: builds the panel (and, on its day or with `--asked weekly`, the project manager's page) and ends with `drift : none` when the pages and the tracker agree.
4. A card opened since the last run goes in the tracker, then in `notes.json` among the new cards (hours, start, end, epic, step, owner, title); the drift line names any open card of the initiative that the tracker has and the panel lacks.
5. Save only the files that changed.
6. The panel shows what the owner has already completed (a section, a tile and a line in the first box): deliveries, cards closed before the plan and cards closed by reorganisation are counted apart, so the number does not mislead (tile and day history count deliveries only). The kind and a short note per closed card are set in the notes; a closed card not named counts as a delivery.

## The mirror: am I doing well, what do people think, what next
The page opens with the recap of what changed since the last run (four lines, the rest one click away), then the sections built by `dashboard/mirror.py` from two blocks of the data: the **log** (every dated act of a person towards the owner, since the first day) and the **mirror** (the written parts). It answers "am I doing good work?", "what do people think of it?" and "how has that changed?" from several points of view, in direct language, with the evidence beside every answer.
- **Add, never cut.** These lists only grow: new acts in the log; voice in meetings (one row per meeting: date, meeting, the owner's share of the words, how many people spoke, one note); decisions (date, what, and yes / no / rule); the ladder of scope (one step from 1 to 6, only when the owner's space really moved or was tested, with the fact and the quote); the evidence vault (a result the owner can use later: date, text, kind; its reusable version names no client and no person); milestones reached.
- **Rewrite only on new evidence:** the verdict; the "now" block (one next decision and at most four steps, each with its minutes; on a day off say so); the lenses (each with a level 1-5 on fixed anchors, its certainty, what speaks for, what speaks against, the next step, the two-minute version, what would change it); the balance (six and six); the window of opportunity; the output; the long texts.
- **Honesty:** what is counted is tagged as fact, what is interpreted is tagged as reading, with its certainty. No overall score, no radar. A lens is a point of view on the evidence, never presented as what a real person thinks. A quote is exact words with its date; second-hand says so. Praise from one person is not praise from the team: keep the count by person visible. What nobody said stays in "nobody said", with a question ready to ask.
- **Same evidence, same reading.** A run with no new act changes no verdict, however many days have passed.
- Colour means tone in every figure. Every point opens the reading drawer. "Read everything" gives the long text.
- **Never save the page without the mirror.** If the panel's data has no log, take it from `mirror.json` (`refresh.py` does it by itself when the file is in the day folder).

The readings on this page are private to the owner. They never go into a ticket, a message, the project manager's page or the leadership agenda.

## Look of the page
`build_panel.py` adds the day on one screen, the day-by-day history (`oxkit`) and the page skin (`pgskin`: icons, colour by meaning, cards) by itself. Copy the whole `dashboard/` folder, `oxkit_assets/` included. Never save a panel whose HTML lacks the skin or the history section (their ids are in `dashboard/README.md`): that page was built from an incomplete copy.
