**English** | [Português](../docs/pt/dashboard.md)

# Dashboard: three pages from data files

| Page | For whom | Built by |
|---|---|---|
| Panel | the owner only: what to do today, dates, load, sources, people, the mirror | `make_data.py`, then `build_panel.py` |
| Weekly page | the project manager: a report to copy, and a plain guide to the project | `build_weekly.py` |
| Leadership agenda | the leadership review: one page, the newest week on top | `build_leadership.py` |

Each page is one HTML file with its data beside it. Python 3.11 or later, standard library only. The hook (`guard.py`) also runs on Python 3.9. Names come from the house profile (`server/house.default.json`, overridden by `~/.sopa/house.json`).

To see all three with invented data, follow [the demo pages](../demo/dashboard/README.md).

## Files

| File | What it does |
|---|---|
| `refresh.py` | One command for the panel and the weekly page: builds what may be written today, then checks that the pages and the tracker agree |
| `make_data.py` | Merges the day's tracker results, calendar and notes with the last `data.json` |
| `build_panel.py`, `panel_template.html` | The panel |
| `build_weekly.py`, `weekly_template.html` | The weekly page |
| `build_leadership.py` | The leadership agenda, template included |
| `mirror.py`, `mirror.css`, `mirror.js` | The mirror: the personal sections that open the panel |
| `oxkit.py`, `oxkit_assets/` | The overview, next steps, progress, history; drawings and icons |
| `pgskin.py` | Icons, colour by meaning, cards. Adds no words |
| `guard.py`, `artifacts.json` | Which artifacts may be written, and when; the hook that asks first |
| `common.py` | Names, dates and how a tracker issue is read |

## Design principles

These hold on every page, for every reader.

- One next step first. Each action says why it matters and what to do in the first two minutes.
- Absolute dates, with the month in letters.
- What is counted is tagged **fact**. What is interpreted is tagged **reading**, with its confidence.
- Every reading of a person or of the work says what would change it.
- Figures have a title that states the result, a "how to read" line and a source.
- Motion can be switched off on the page, and stops when the system asks for reduced motion.
- **Meeting mode** hides every personal part before a screen is shared.

Keep the panel private. It holds notes about colleagues: write only what you could defend to the person, with a date and the exact words.

## Which artifacts may be written

`artifacts.json` here is a demo. Put your own in `~/.sopa/artifacts.json`: its `items` replace the demo ones.

```json
{"items": [{"id": "panel", "slug": "your-slug-or-uuid", "title": "My panel", "state": "live", "why": "daily", "since": "2025-09-15"}]}
```

| State | Who may write |
|---|---|
| `live` | any routine |
| `weekly` | a routine on its `weekday` (0 = Monday; default `weekly.weekday` in the house profile), or on request |
| `on_request` | only when the owner asks. This is also the state of anything not in the list |
| `closed` | only when the owner asks, and the hook asks for a confirmation |

`refresh.py` looks for the ids `panel`, `weekly` and `board`. The hook reads the file only, so a closed artifact must be in the file; a state set in the panel's notes changes the page and `refresh.py`, not the hook. The hook runs in clients that support Claude Code hooks.

## The day folder of `refresh.py`

| File | Content |
|---|---|
| `mine.json`, `all.json` | open issues of the owner; open cards of the initiative (epics may be included) |
| `done.json`, `mine_done.json` | cards closed in the last days; the owner's closed issues, with `resolutiondate` |
| `cal.json` | list of `{subject, start: {dateTime}, end: {dateTime}, isCancelled?, calendarOwnerResponse?}` |
| `panel_prev.json`, `weekly_prev.json`, `board_status_prev.json` | the data files as last published |
| `mirror.json` | optional copy of the mirror, used when `panel_prev.json` has lost its log |
| `notes.json`, `weekly_patch.json`, `new_report.json`, `board_news.json` | optional: only what changed |

A tracker file is `{"issues": [{"key", "fields": {"summary", "status": {"name", "statusCategory": {"key"}}, "duedate", "issuetype": {"name"}, "labels", "assignee": {"displayName"}, "resolutiondate"}}]}`. A card counts for the initiative when it carries the label `initiative.label`. An epic names its source at the end of its title: `Platform / Initiative / Source`.

First run: use `make_data.py` without `--prev`, with `--board` (`{"cards": [{"k", "h", "start", "end", "ep", "st", "owner", "t"}]}`) and `--notes`.

## Panel data (`data.json`)

Written by `make_data.py`. Dates are `YYYY-MM-DD`.

| Key | Shape |
|---|---|
| `as_of`, `updated`, `tz`, `sources`, `stale` | the day, the time shown, the time zone, what was read, what could not be read |
| `me` | `{hours_per_week, time_off: [[from, to]], holidays: [date]}` |
| `issues` | `[{key, summary, status: prog or todo, due, type: task or epic, hours, start, end, board}]` |
| `epics` | `{epic key: source name}` |
| `cards` | `{key: {hours, start, end, ep, st, owner, t, design?}}`; `st` is a step of the plan, `owner` a first name in lower case, `design` is `a` or `b` |
| `initiative` | `{cards, hours, by_owner: {name: [cards, hours]}, in_progress, done}` |
| `sources_progress`, `source_done`, `steps` | progress per source; cards done per source; the steps |
| `waiting_on_me` | `[{who, what, why, how, since, link?}]`; `how` is the first two minutes |
| `waiting_on_others` | `[{who, what, since, due?}]` |
| `agenda` | `[{date, start, end, title}]` |
| `milestones` | `[{date, label}]` |
| `people` | `[{name, role, ask, ring}]`; ring 1 decides, ring 2 builds or supports |
| `changes` | `[text]` |
| `completed` | `{cards: [{key, summary, date, kind, note}], kind: {key: delivered, before or reorg}, note: {key: text}, numbers: [text], outside: [text], design_a: [n, of], design_b: [n, of]}` |
| `sections` | `[{id, title, lead, priv?, blocks: [{h, p: [], ul: [], ol: [], dl: [[term, text]], table: {head, rows}, lane: epic key, note}]}]` |
| `meetings` | `[{date, title, summary, decided: [], for_me: [], for_others: [], tone, reading, outcome_for_me}]`, the last six |
| `people_reading` | `{title, lead, how_to_read, people: [...], extra: [blocks]}` |
| `log`, `mirror`, `artifacts_reg`, `days` | see below; `days` is the history, one block per day |
| `themes`, `takeaways` | optional: `[{name, words}]` to group cards; `{figure id: text}` to replace the line under a figure |

Section ids: `summary`, `me`, `todo`, `scripts`, `weekly`, `deadlines_txt`, `week_txt`, `load_txt`, `plan`, `sources_txt`, `kpis`, `politics`, `questions`, `decisions`, `risks`, `artifacts`, `glossary`, `rules`, `how`. `meetings`, `room` and `people_txt` are built from the data.

A person in `people_reading`: `{name, role, for_you, power, wants, asks, stance, confidence, moved, trust, how, care, pending, change, log: [{date, where, fact, tone, reading}]}`. `confidence` is `low`, `medium`, `medium to high` or `high`. `stance` is free text; these words place it on the scale: against, critical, undecided, neutral, leaning, at times, growing, support.

### Keys of `notes.json`

Any key above that a person writes (`waiting_on_me`, `milestones`, `sections` and so on) replaces the old value; `sections` and `completed` are merged. These add to what is there:

| Key | Adds |
|---|---|
| `cards_new` | cards, in the shape of `cards` |
| `meetings_new` | meetings |
| `readings_new` | log entries, with `name` in place of `who`; they go to the log and to the person |
| `stances` | `{name: {stance, confidence, moved, ...}}`, only where the evidence moved it |
| `log`, `mirror`, `artifacts_reg` | entries, lists and states |

### The log and the mirror

Log entry: `{id, date, who, where, fact, tone, reading, act, sought, to_me, person?, quote?}`. The log is never cut.

- `tone`: -2 to +2. `to_me`: 1 when it was addressed to the owner.
- `act`: `decides` (hands you a decision), `praises`, `supports`, `seeks`, `negotiates`, `limits`, `context`.
- `sought`: `decision`, `review`, `plan`, `text`, `clarity`, or empty.
- Exact words go in `fact` between double quotes.

| Mirror key | Shape |
|---|---|
| `verdict` | `{t, s, why, confidence, would_change}` |
| `now` | `{t, s, steps: [[what, detail, minutes]]}` |
| `ladder` (grows), `ladder_next`, `scale` | `[{d, n, t, f, q}]`: date, step 1 to 6, title, fact, quote; `{n, t, f}`; six step names (optional) |
| `voice` (grows) | `[{d, r, p, n, o}]`: date, meeting, your share of the words in %, people who spoke, note |
| `decisions` (grows) | `[{d, t, v}]`; `v` is `yes`, `no`, `not yet` or `rule` |
| `vault` (grows) | `[{d, t, text, proof, kind}]`; `text` names no client and no person |
| `milestones_done` (grows) | `[[date, text]]` |
| `live` | `{v, of, s, rows: [[date, text, tag]]}` |
| `lenses` (merged by id) | `[{id, ic, name, q, v, level: 1 to 5, confidence, for: [], against: [], txt: [], step, min2, change}]`; `ic` is an icon of `oxkit_assets/icons.svg` |
| `anchors` | five names for the levels (optional) |
| `balance` | `{title, for: [[title, text]], against: [[title, text]]}` |
| `window` | `{open: [text], unheard: [[text, where]], unseen: [[text, where]], unsaid: [{who, when, what, ask, note}]}` |
| `texts` | long texts of the drawer, by figure: `ladder`, `heat`, `mat`, `flow`, `rule`, `voice`, `mural`, `bal`, `life`, `m-step`, `m-tone` |

`verdict`, `now`, `ladder`, `voice`, `lenses`, `balance`, `window` and `vault` are required once `log` and `mirror` exist. Without them, leave both out: the panel is built without the mirror.

## Weekly data

| Key | Shape |
|---|---|
| `as_of`, `updated`, `state` | `state`: `preview`, `draft`, `confirmed` or `sent` |
| `report` | `{week_of, week_label, status, kind, glance, target, attention, coming: [{when, what}], this_week: [], watch: [{label, text, src}], ahead: [], target_date or targets: [{when, what}], plain}`. `glance`, `attention` and the lines are `{text, src}`; `src` is shown on demand and never copied. 180 to 300 words in all |
| `history` | earlier reports, newest first, each with `sent` |
| `sources_done` | `{source: cards done}` |
| `jira` | computed from `all.json`: `cards`, `in_progress`, `to_do`, `no_owner`, `owners`, `per_source`, `done` |
| `milestones`, `epics`, `initiative_key` | `[{date, label}]`; `[{k, n}]`; the key of the initiative |
| `status_why` | `{answer, why: [], turns_at_risk: [], who}`; `{cards}`, `{in_progress}` and `{done}` are filled in |
| `with_you` | `[{state, what, detail, from}]`; state: `open`, `in progress`, `to confirm`, `every week` or `done` |
| `questions` | `[{q, background, also, say}]` |
| `sources` | `[{name, what, who, now, next, tracker}]` |
| `uses` | `[{name, short, what, sources}]` |
| `glossary` | `[{term, means, write}]` |
| `people` | `[{name, role, group: decides, builds or supports, looks_after, now, tracker}]`; `tracker: true` counts the person's cards |
| `roles_matrix` | `{rows, cols, cells: {"row\|col": word}, values: {}}`; words: `owns`, `does`, `owns and does`, `consulted`, `informed` |
| `steps_about`, `title_example`, `tracker_changes`, `cadence`, `about` | optional texts |

## Leadership data

A folder with `data.json` and `weeks/<date>.json`. Never rewrite a week once its review is held.

`data.json`: `title`, `what`, `as_of`, `updated`, `milestones: [{date, label, note}]`, `milestones_source`, `steps` (default: the house steps), `rag_criteria: [[g, a or r, name, text]]`, `roles`, `kpis: [{id, name, measures, from}]`, `kpi_stages: [{id, label, note}]`.

A week: `date`, `state` (`agenda` or `held`), `rag` (`green`, `amber`, `red`), `why`, `title`, `headline`, `brief: {progress, problem, ask}`, `tiles: [{v, l, n}]`, `wins: [{t, so, who, stream}]`, `started: [{t, next, who}]`, `kept: [{what, by, state: done, on course or moved, note}]`, `people: [{name, role, did, made}]`, `pace: {label, from, to, done, of, title}`, `sources: [{name, done, doing, rag, note, next}]`, `lowlights`, `risks: [{label, l, i, top, cause, event, effect, owner, plan, review}]` (`l` and `i` from 1 to 3), `asks: [{who, what, by}]`, `topics: [{t, why, position}]`, `plans: [{what, who, by}]`, `kpis: {title, here, values}`.

The builder stops on a page with a meeting link or a passcode, and on a bare "design": leadership reads "architecture design".
