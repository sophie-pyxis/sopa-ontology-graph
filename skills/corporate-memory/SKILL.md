---
name: corporate-memory
description: Use first, before answering, whenever a request touches the user's work - its platform, initiative, sources, architecture rules, ticket keys, project people, or "our" decisions, meetings, plans, risks and artifacts ("what did we decide", "who builds X", "what changed", "o que mudou", "quem decide", "lembra disso", "remember this"). Queries the local sopa memory, applies its truth model and language rules, and saves confirmed conclusions back to it.
---

# Work memory (sopa)

SOPA = Shape-validated Ontology with Provenance and As-of facts. A local, always-current memory of the owner's work, on their own machine: a knowledge graph (ontology, entities, typed relations, current facts FT-xxx) held in memory, the workspace (sources Fxxx, decisions DEC-xxx, risks, questions, conflicts), the platform repo (ADRs, platform standards, reference, runbooks, designs), the charter (principles, reference), living-artifact snapshots (ART-xx), the skills catalogue, curated notes. Millisecond answers: query freely.

- **Names** (company, platform, owner, initiative, people, sources, tracker keys) come from the house profile: `kb_house`, or `server/house.default.json` with the user's `~/.sopa/house.json` on top.
- **First start.** The memory is seeded with a demo workspace: a fictional company and fictional people. Say so when an answer rests on it. `kb.py init --empty` starts the user's own.

## The workspace
| Folder | Holds |
|---|---|
| `sources/` | raw notes and transcripts, one id each (`F001`...) |
| `context/` | background: glossary, people, systems |
| `analysis/` | `current-facts.md` (a view written from the graph), `decisions/DEC-xxx` |
| `roadmap/` | plan, milestones, risks |
| `artifacts/` | snapshots of living documents and pages (`ART-xx`) |
| `platform-repo/docs/adr/` | architecture decision records |
| `_graph/` | the graph itself: `*.jsonl` and `ontology.json` |

## Language
- Talk to the user in the language they write in; `owner.language` in the house profile is the default.
- Everything else in English. Memory files, notes and facts: token-dense English (below). Anything other people read (team messages, recaps, emails, tickets, artifacts, diagram labels, publications): UK business English in the executive register, not simplified - follow the corporate-exec-comms skill and check with `kb_comms_check(text, kind)`; chat messages open with `[Topic] - Action required`.
- Visuals: pick with `kb_visual_pick(need)`, render with `kb_diagram`; every figure carries a reading key (corporate-visuals).
- Data is token-dense: one fact per line, telegraphic, ASCII operators (`->`, `=>`, `>=`, `!=`, `~`, `w/`, `@YYYY-MM-DD`); one-line records beat tables, YAML and JSON. Unicode math symbols cost more: avoid.

## Before answering
1. A who / what / which / when question: `kb_graph(question)`. From the graph in memory, about 2 ms: the entities the question names with their typed relations, then the best facts (graph proximity x authority x recency x status x priority). English or Portuguese. `at="YYYY-MM-DD"` answers as of that day. One entity: `kb_card(name)`. Who is who: `kb_people()`. How two things connect: `kb_path(a, b)`.
2. A topic to work on: `kb_context(topic)`: token-budgeted brief (`budget` default 1800) - GRAPH (relations), FACTS (current), RULES (charter, ADRs, repo), PASSAGES cut to relevant sentences, each tagged `[ID @as_of authority STATUS]`.
3. Need more? `kb_get(ID|path, section)` - one section, not the whole file. IDs: `F012`, `DEC-003`, `ADR-0004`, `ART-02`.
4. Narrow questions: `kb_facts(query|topic)`, `kb_search(query, tags, sources)`.
5. Change questions ("what changed", "before", "what was it in", "o que mudou", "antes", "como era em"): `kb_recent(days)` (files and governed graph writes), `kb_history(ref)`, `history=true`, or `at=`.
6. Documents that mention an entity: `kb_entity(name)`, `kb_related(ref)`.

## Truth model
- The charter is read live, not from memory: `kb_charter_rule(name, section)` for the text of a rule, `kb_charter_check(text)` for its design check, `kb_charter_sync` to fast-forward its clone when the house profile points at a git repo (the charter only; the platform repo is pulled only when the owner asks).
- Rule layers for designs and code: charter -> ADRs, platform standards and working agreement -> this plugin's house rules (executive communication, visual standard, many kinds of figure). A lower layer adds or tightens, never contradicts; detail in corporate-artifact-to-repo `references/rule-layers.md`.
- Precedence: charter > ADRs + platform standards > repo docs > DEC decisions > analysis > raw sources. A lower layer wins only through a declared exception or an explicit decision; else flag the conflict.
- Newest fact per topic wins; the older is history. Labels SUPERSEDED, HISTORICAL, PARTIAL, ON-HOLD, DISPUTED, REPLACED mean: do not present as current.
- Answer from tool output; cite IDs or paths. Never claim memory holds something without calling the tools. Memory vs conversation disagree -> say so; prefer the newer, higher-authority item.
- The graph (`<workspace>/_graph`) is the memory of record for facts, entities and relations. `analysis/current-facts.md` is a view written from it.
- Stored = only what was stated, with its source and date. What follows from it (`within`, `works_on`) is derived on read and marked `(derived)`: say "follows from" when an answer rests on one.

## Keeping memory current (same session)
- A decision changes a fact -> `kb_fact_put(key, text, refs, as_of)`. Same key = the current fact is closed and kept as history (newest wins). A fact that stops holding with no successor -> `kb_fact_close(id, why)`.
- Who does what changed -> `kb_link(source, relation, target, ref)`; `end=true` ends a relation. A new role = `kb_link(person, "has_role", role, ref)`: it closes the old role. A new thing -> `kb_entity_put(name, type, aliases, about)`. A person's role is a relation, never part of `about`.
- A standing rule the owner set (always / never) -> `kb_fact_put(..., priority=1)`, or `kb_fact_pin(id, 1)` for a fact that exists. A pinned rule is lifted when the question uses a word of its key, so give it a key that names its topic (`design.roles`, not `rule.7`).
- Never edit `current-facts.md` by hand. If it happens, the edit is taken in on the next read (changed line = new version, new line = new fact, deleted line comes back) and the edited file is kept in `_graph/backup/`.
- Before ending a session that wrote memory: `kb_check()`. Fix every error; tell the owner the warnings that need them.
- After reading or editing a living artifact (document, deck, page): `kb_artifact_put(ART-xx|url, markdown, version)` to snapshot it; new artifact -> pass `title` + `url`.
- Durable conclusion the owner confirmed that is not a fact line -> `kb_note(text, topic)` in English. Never secrets, credentials or personal data (health, finances, private details of others).

## Graph layer
- Store: `<workspace>/_graph/` = `ontology.json`, `nodes.jsonl`, `edges.jsonl`, `facts.jsonl`, `log.jsonl`, `history.jsonl`, `backup/`. Append-only; two clocks (when it holds, when it was written); nothing deleted; writes only through the tools, each checked against the ontology, logged and locked.
- Ontology: `kb_ontology()` (entity types under a few supertypes, link types, derived relations such as `within`, `works_on` and `decides_by_role`, shapes, tracker binding, competency questions). A relation may carry a note (`kb_link(..., note="gives the go or no-go, at the design review")`). To extend or curate it, follow the corporate-ontology skill.
- Checks: `kb_check()` = shapes (date + source on every fact, one current fact per key, one role per person, a builder, a data architect who designs it and an epic for every source of the initiative, no loops, stale dated facts, retired or sensitive wording, credentials), pitfalls of the ontology itself, and the competency questions with their expected answers.
- Upkeep: `kb_consolidate()` at the start of a daily routine (one line per id, earlier versions to `history.jsonl`).
- Never in the graph: secrets, health or private-life detail of anyone, readings of people (verdicts, stance, trust). Those stay in personal-tagged files.
- Without the server tools (the client was not restarted yet, or a session without them), the same from a shell on the owner's machine:
  `G="<workspace>/_graph"; P="<the plugin folder>/server/graph.py"`
  `python3 "$P" "$G" search "<question>" [--at YYYY-MM-DD]` · `card <name>` · `path <a> <b>` · `people` · `check` · `changes 7`
  `python3 "$P" "$G" fact <key> "<text>" <ref,ref> [as_of]` · `close <id> "<why>"` · `pin <id> 1` · `link <from> <relation> <to> <ref>` · `entity <name> <type> "<about>"`
  then `python3 "$P" "$G" sync "<workspace>/analysis/current-facts.md"` so the view and the index follow.

## Layers, automatic relations and the internal notation
Every save builds the layers by itself. `kb_fact_put` returns `layer`, `rests_on`, `nodes_added`, `linked`, `not_linked`, `near`.

| Layer | Holds | Read from the refs (examples of the form) |
|---|---|---|
| source | what a document, repo file, ticket or meeting says | `Fxxx`, `ART-xx`, a repo path, a meeting with its date, `chat ...` |
| input | what the owner stated or decided | `Owner-chat YYYY-MM-DD` |
| research | what was read outside the project | a URL, `arxiv:...` |
| rules | the guardrails: charter, ADRs, working agreement, decisions of record, and our own standing rules | `charter ...`, `ADR-0004`, `working-agreement`, `DEC-xxx`; any fact with priority 1 |
| work | tickets, pull requests, status and pace | `<KEY>-123`, `PR-7` |
| inference | a conclusion drawn from other facts | stored with `derived_from` + `confidence`; shown as INFERRED |
| personal | for the owner only | keys in `personal_keys` |

- **Every datum carries an absolute time, and order is decided by it.** Save a fact with the moment it happened: `as_of = "2025-10-14T15:40+00:00"` for a message, a meeting line, an approval, a merge; a day only when the time of day is unknown. Take the moment from the source (the message's own timestamp, the transcript's clock, the commit date), never from when you happen to read it. Every record also carries the moment it was written, with its offset, to the millisecond. Before using two facts that disagree, `kb_order(a, b)`: it says which is newer and by which clock. A fact that happened before the current one on its key is kept as history and does not replace it; to correct on purpose, pass `supersedes`. Times in text for people follow the communication skill; in memory they are ISO 8601 with an offset. A fact saved with a day only gets its time later from the source: `kb_fact_when(fact_id, as_of, source)` sets the moment and records where it came from ("chat message", "meeting end, calendar", "merge commit"), keeping the text and the id. A decision taken in a meeting is timed at the meeting's end. What has no source for its time stays a day: never invent a time of day.
- **Tests of the plugin are short**: `python3 server/selftest.py`, one run, 5 seconds at most. Run it after any change to the engine and report its one line.
- **Refs are the join.** Write a ref in its canonical form and the fact is tied to that node: a meeting as its name and date (`Design review 2025-10-14`), a rule as `ADR-0004` or `charter <file> §n`, a ticket as its key, a pull request as `PR-7`, a paper as its URL. Facts from different layers meet at the nodes they share; `kb_layers` shows how.
- **Notation inside a fact** (dense, ASCII, one statement per clause, `;` between clauses):
  - `A -relation-> B` states a typed relation between two entities the graph knows. It is stored as a relation; a relation name the ontology lacks is learned. Use the ontology's own names first (`builds`, `designs`, `decides`, `part_of`, `tracked_by`, `depends_on`, `governed_by`, `evidenced_by`, `derived_from`, `contradicts`).
  - `=` definition or value · `=>` therefore · `->` leads to or becomes · `!=` is not · `~` about · `>=` `<=` bounds · `w/` with · `@YYYY-MM-DD` when · `(was: ...)` what it replaced · `?` never: a fact holds no question.
  - Names exactly as the graph has them (`kb_card` to check), so the fact is tied to its entities.
  - Example (demo company): `Reefer Telemetry lands as 15-minute files (was: continuous stream); Reefer Telemetry -governed_by-> ADR-0004`.
- **Keep the stated words.** A decision or an instruction keeps a few of the speaker's own words in quotes inside the fact: the dense form is for reading fast, the quote is the record.
- **Inference is its own layer.** A conclusion you draw is saved with `derived_from = [fact ids]` and `confidence` (0-1], never as a stated fact. `kb_check` warns when a premise is no longer current. Use `kb_graph(query, layer="inference")` to read only conclusions, `layer="rules"` to read only guardrails.
- **`near`** lists current facts on other keys that say something close. Read them: supersede the one that is replaced, close the one that no longer holds, or state `A -contradicts-> B` and take the conflict to the owner.
- **Speed.** `kb_bench` gives milliseconds per search and per reload. Reference nodes (meetings, tickets, rules, links) live in the graph only, so a save never forces the document index to be read again.
- **Consolidation** (`kb_consolidate`, start of a daily routine): one line per id, older versions to history, reference nodes for every current fact, then the check. After it: read `kb_layers`, write the inferences the day supports, curate what the ontology learned.

## Memory routing
- Use one store as the source of truth for work facts: this one. On work facts it wins over any other memory the client keeps.
- The client's own memory suits what belongs in every chat: the user's preferences, language, standing rules.
- The same fact in two stores drifts apart. If another memory tool is also connected, write work facts here only, and check here before relying on a copy.

## Visuals
For any diagram, icon or visual use the corporate-visuals skill: `kb_visual_pick` (which visual answers the question), `kb_diagram` (templates + spec -> page | board | svg | docs | slides | mermaid, each with its reading key) and `kb_icons` (official/free icons with licence notes).

## Artifact standard
Dark theme · polished, pleasant design · visual first: C4 (context, container, component), TOGAF views and capability maps, an industry service landscape where business capabilities matter (for example BIAN in banking), sequence/flow, lineage, timelines, infographics, interactive visualisers, illustrative images (original SVG or licensed library; no copyrighted or brand imagery, no photos of real people) · executive layer first (context in 2-3 lines, then the decision or ask), then architecture at principal data + enterprise architect depth, conformant with charter + ADRs (cite `<file> §n`); validate with the `corporate-standards` skill.

## Rules that travel with the memory
- `personal`-tagged results and facts marked `PERSONAL` concern the owner's role, positioning, staffing or readings: use them for the owner, never in team-facing text.
- People tables and role contracts come from `kb_people()` and `kb_card(<source>)`, never from prose: team-facing text names the role, not the person.
- Before writing or reviewing a design, an architecture page or a pull request description: `kb_graph("design roles")`. Three rules: the data architect is always named as a role and is the one role that gives the go or no-go (the enterprise architect rules on exceptions; never "enterprise architect (approval)"); people-view cells in words (owns, does, owns and does, consulted, informed); a missing value is a named input chip, never a bare placeholder.
- Repos are read as on disk; the server never pulls the platform repo. Pull only when the owner asks: clean tree, `git pull --ff-only`. `kb_status` shows repo heads.

## If the tools are missing
The server runs on the user's machine, started by their client. No `kb_*` tool -> say in one line that the local memory is offline, ask the user to check that the `sopa` MCP server is running (restart the client), and continue with the files and connectors available. With a shell on that machine and no `kb_*` tool, the graph still answers through the command line above.

## Evidence-based rules (sources: `references/evidence.md`)
- Order the context: the facts that decide the answer go first, and the single most important one is restated last. Models use the start and end of a long context better than the middle, and accuracy falls as the context grows: trim passages before adding more.
- One fact per line, self-contained: subject, value and date inside the line, so it still makes sense when retrieved alone. Fine-grained units retrieve better than passages.
- Two dates: `as_of` is when the fact became true; the graph stamps when it was recorded by itself. "As of" questions use the first (`at=`); "what changed" questions use the second (`kb_recent`).
- Supersede, never delete: a replaced fact keeps its text, the day it stopped holding and the id that replaced it, so point-in-time questions still work.
- Never delete has one exception: personal data or a secret saved by mistake. Closing the fact is not enough, because the text stays in every copy. Tell the user at once, and follow "Delete" in the plugin's `docs/privacy.md`, which lists the copies. Do it only when they say yes.
- Before a fact goes into team-facing text, re-read its source line and cite the id. Do not restate it from an earlier answer in the same chat.
- Agreement is not evidence: when the user's message and the memory disagree, show both lines and say which is newer and which has higher authority. Do not side with the message by default.
