**English** | [Português](pt/tools.md)

# Tools reference

The server has 39 tools. This page is written by `scripts/build_docs.py` from the descriptions in `server/kb.py`; do not edit it by hand.

An argument with `=` is optional and shows its default.

## Ask

Read the memory.

### `kb_context(topic, budget=1800, history=False)`

Start here. Token-budgeted brief on a topic: current facts (FT-xxx), then rules (charter, ADRs, repo), then the best passages cut to their relevant sentences, each tagged with as-of date, authority and status. Superseded material appears only with history=true or a history-type question.

### `kb_graph(query='', k=8, budget=700, history=False, at='', layer='')`

Fastest answer, from the knowledge graph held in memory (about 2 ms): the entities the question names with their typed relations (who builds, designs, tracks, has which role; derived ones are marked), then the best facts, ranked by graph proximity (personalised PageRank from what the question names) x authority x recency x status x priority. Works in English or Portuguese. Empty query = the most connected nodes, the pinned rules and the newest facts. A change question ("o que mudou", "antes", "what changed") or history=true opens with CHANGES: what was replaced or ended, newest first. at="YYYY-MM-DD" answers as of that day: the relations and facts that held then.

### `kb_facts(query='', topic='', k=12, history=False)`

Current facts ledger (one line each, newest wins). query ranks by relevance; topic filters by prefix (e.g. design, pilot, env, role); history=true adds what each fact replaced.

### `kb_search(query, k=8, tags=None, sources=None, include_personal=True, history=False)`

Hybrid search (BM25 + multilingual embeddings) ranked by relevance x authority x recency x status. tags: facts, meetings, communications, tracker, reference-docs, current-state, standards, decisions, analysis, roadmap, adr, repo-reference, runbooks, designs, repo-config, charter-docs, skills, artifacts, curated, personal. sources: workspace, platform-repo, charter, artifacts, skills, notes.

### `kb_get(ref, section=None, max_chars=12000)`

Full text of one document by path, file name fragment or ID (F003, DEC-004, ADR-0004, ART-01). section narrows to matching headings: prefer it over the whole file.

### `kb_card(name, history=False, at='')`

Everything the graph holds on one entity: type (for a person: role and company, read from relations), aliases, typed relations (history=true adds the ended ones with their dates; at="YYYY-MM-DD" shows that day) and its best facts.

### `kb_people()`

Who is who, read from the graph (never from prose): one line per person with role @ company and what they build, design, know, decide (directly, or through the role held today: decides_by_role), who they report to and the epics they work on. Use it for people tables and role contracts; team-facing text names the role, not the person, and a design always names the data architect as a role.

### `kb_path(a, b)`

How two entities are connected through typed relations (shortest chain, up to 4 steps).

### `kb_entity(name)`

Graph card for an entity, system, environment, person (by role) or ID: aliases, defining doc, newest mentions, co-occurring entities and matching current facts.

### `kb_related(ref)`

Neighbours of a document or ID: what it mentions, who cites it, what links to it.

### `kb_order(a, b)`

Which of two facts is newer, and by which clock: the moment each happened (as_of with its time), or, when that cannot be told (same day, no time of day), the moment each was written. Use it before trusting one of two facts that disagree.

## Follow change

What is new, and what it replaced.

### `kb_recent(days=7)`

What changed in the last N days: files with +added/-removed lines and the first changed line, then the governed writes to the graph (facts put, replaced or closed, relations, hand edits of the view that were taken in).

### `kb_history(ref)`

Versions of a living file (doc, artifact snapshot, decision) with short diffs, plus passages a newer version replaced.

### `kb_layers()`

The layers of the memory and how they connect: facts per layer (source, input, research, rules, work, inference, personal), the nodes they rest on (rules, episodes, tickets, findings), entities shared between layers, pairs of entities named together, communities (entities that hang together) and what the ontology learned from use.

## Write

Every write is checked against the ontology and logged. Nothing is deleted.

### `kb_fact_put(key, text, refs, as_of='', section='', supersedes='', priority=0, layer='', derived_from=[], confidence=0.0)`

Assert a fact the owner confirmed: key = topic (e.g. design.rfc), text = token-dense English, refs = where it comes from (DEC-xxx, Fxxx, Owner-chat, a repo path). The current fact with the same key (or the id in supersedes) is closed and kept as history: newest wins. priority 1 = standing rule (lifted when the question is on its topic, i.e. uses a word of its key; listed by an empty kb_graph), 3 = background. Refuses a fact without refs or one that looks like a credential. Never store secrets or health data. A fact flagged PERSONAL in an answer (keys listed in the ontology's personal_keys) is for the owner only: never in team-facing text. Every save builds the layers by itself: the fact's layer is read from its refs (Owner-chat = input, ADR / charter / working agreement / DEC = rules, a tracker key or PR-n = work, a URL = research, a meeting = source); a ref that names a meeting, rule, ticket or finding becomes a node (rests_on); a relation written in the text as "A -relation-> B" between known entities is stored (linked), and a relation the ontology lacks is learned. near = current facts on other keys that say something close: read them, then supersede or close what no longer holds. as_of = when it happened, as an absolute moment whenever it is known: "2025-10-16T14:05+01:00" (a message, a meeting, an approval), or a day when only the day is known. Order between two facts is decided by that moment. A fact that happened before the current one on its key is kept as history and does not replace it (older_than_current); pass supersedes to replace on purpose. An inference (a conclusion you draw, not something stated): pass derived_from = the fact ids it rests on and confidence (0-1]; it is stored in the inference layer and always shown as INFERRED.

### `kb_fact_close(fact_id, why, replaced_by='')`

Retire a fact that no longer holds and has no successor on its key (it stays in the graph as history, with the reason). To replace a fact, use kb_fact_put on the same key instead.

### `kb_fact_when(fact_id, as_of, source)`

Set when a fact happened, taken from its source: as_of = the absolute moment ("2025-10-16T14:05:20+01:00"), source = where that time comes from (a chat message, a meeting's end in the calendar, a merge commit, a ticket comment). Use it for a fact saved with a day only once the source gives the time. The text, the id and the time of writing stay; kb_order then says the time came from that source. A fact that happened on another day is a new fact: kb_fact_put with supersedes.

### `kb_fact_pin(fact_id, priority)`

Set how early a fact comes up: 1 = standing rule (lifted when the question uses a word of its key; listed by an empty kb_graph), 2 = normal, 3 = background. Changes no text.

### `kb_link(source, relation, target, ref='', as_of='', end=False, note='')`

Relate two entities with a link type of the ontology (has_role, builds, designs, knows, part_of, tracked_by, owner_test_by, validates, decides, reports_to, works_for, depends_on). A single-valued link (has_role, works_for, tracked_by) closes the previous value; a transitive one (part_of, depends_on, reports_to) refuses a loop. note = how or where it holds, in a few words (e.g. a role decides a design: "gives the go or no-go, at the design review"). end=true ends the relation instead (kept as history, never deleted). Store only what was stated: what follows (within, works_on, decides_by_role) is derived on read.

### `kb_entity_put(name, entity_type, aliases=None, about='')`

Add an entity of a type the ontology knows, or add aliases or a definition to one. Keeps entities.json in step. A person's role is a has_role relation, not part of the definition.

### `kb_note(text, topic='general')`

Save one durable, user-confirmed conclusion as a curated note, in token-dense English. Never save secrets or personal data.

### `kb_artifact_put(ref, markdown, version='', title='', status='', url='', kind='')`

Save a fresh snapshot of a living artifact (ref = ART-xx, url or title) as markdown, e.g. after reading or editing a Claude Doc, deck or page. Keeps the previous version in history and updates the registry. Never include secrets or personal data.

## Keep it healthy

Checks and upkeep.

### `kb_check()`

Validate the graph against the ontology: facts without date or source, two current facts on one key, relations of the wrong type, loops, a person with two roles, a source of the initiative without builder, data architect or epic, stale dated facts, retired or sensitive wording, credentials, aliases that name two entities, pitfalls of the ontology itself; then run its competency questions (questions the graph must always answer). Fix every error.

### `kb_ontology(section='')`

The ontology: entity_types, supertypes, link_types, derived, action_types, shapes (constraints), bindings, key_sections, synonyms, fact_sections, competency_questions, layers, evolution, learned. section narrows to one of them. The ontology evolves by itself: a link type or an entity type a write needs is learned, dated and logged in learned and changes; what was defined by hand is not changed by the machine and nothing is removed. graph.py upgrade-ontology merges what a newer plugin default adds.

### `kb_consolidate()`

Quiet-time upkeep of the graph: one line per id in each file, earlier versions moved to history.jsonl, then a validation. Safe to run at the start of the morning routine; it changes no fact.

### `kb_bench()`

How fast the graph answers: milliseconds per ranked search (p50, p95, max) and per reload.

### `kb_status()`

Index health: docs per source and status, chunks, embeddings, facts, history, repo heads, last refresh.

### `kb_reindex(full=False)`

Refresh the index now (incremental by default; full re-reads every file, reusing stored embeddings).

## Draw

Choose a figure and render it.

### `kb_visual_pick(need, k=3)`

Which visual answers this need, and why. need = plain words in English or Portuguese ("who approves what", "progresso do sprint", "where the data flows", "comparar opções"). Returns the top k catalogue entries with the job, when to use and avoid, the data needed, the engine spec and a template, so the figure is chosen for the question it answers (success KPI: visual and explanatory). Then render with kb_diagram and give the spec a "represents".

### `kb_view_set(kind='architecture')`

The views an artifact plans by default, so it uses the whole catalogue and not only boxes and arrows. kind: architecture | status | decision | panel. Returns [{question, visual}]; pick each visual with kb_visual_pick, render it with kb_diagram, and skip a view only when the facts for it do not exist.

### `kb_diagram(template='', spec='', target='page')`

Render a consistent diagram. template = one of kb_diagram(target="list"); spec = JSON (title, subtitle, represents (what the figure shows, for its reading key), layout flow|bands|tiles, nodes[id,label,sub,tech,kind,col,row, group,focus,was,icon,detail,refs], groups[id,label,parent], edges[from,to,label,kind data|control|access|deploy|was], notes, lang) merged over the template. Other types via spec "type": er, sequence, timeline, matrix, tree; PM kanban, gantt, roadmap, quadrant, chart (line|area|bar|donut), heatmap, sankey, progress, radial, state; business kpis, bullet, waterfall, decision, funnel, pyramid, cycle, chevrons, venn, fishbone, iceberg, staircase, compare, canvas, options, mindmap (kb_visual_pick names the fields). spec {"board": [specs]} renders many figures on one page. target: page (default: interactive + animated dark page), board, svg (figure), docs (Claude Docs widget; big specs -> overview + per-group widgets), slides (overview + per-group slides), mermaid, list. Every output carries the reading key.

### `kb_icons(query='', limit=40)`

Search the curated icon kit (brand logos, mono glyphs, UI icons, custom brand files; official AWS icons once scripts/fetch_aws_icons.py has run). Use the id as node.icon in kb_diagram. Each hit carries its source + license note.

## Write for others

Checks for text and titles.

### `kb_comms_check(text, kind='message')`

Check team-facing text against the UK business English house style (corporate-exec-comms skill) before it is sent or published. kind: message | email | recap | status | decision | escalation | deck | memo | article. Flags US spelling and date order, missing bottom line, actions without owner or date, ambiguous words, clichés, very long sentences, a weekday that does not match its date, and format rules (recap sections, decision purpose and deadline, escalation impact). Returns {score 0-100, findings[{level, rule, where, fix}]}: fix every error and warn.

### `kb_title_check(title, kind='card', labels=None)`

Check a tracker title against the naming standard of the house profile (epic: PLATFORM / Stream / Theme; card: [TAG] Subject — Step: detail). kind: card | epic | initiative. labels (optional) lets it check the tag against the label. Returns {ok, issues: [{rule, message}], suggestion}; the suggestion applies the mechanical fixes only.

### `kb_artifacts()`

Living artifacts (ART-xx): status, kind, title, version, snapshot date, link.

## Rules and names

The charter and the house profile.

### `kb_charter_rule(name, section='', max_chars=6000)`

The current text of a charter principle or reference page, by file name or id (P3, data-handling, design-page). section = heading words. Read the rule here before applying it; with found=false the answer lists what exists.

### `kb_charter_check(text='', path='')`

Run the charter's design check (check_design.py) on a design's markdown: pass its text, or a local path. Returns ran, ok, errors, warnings and which charter was used. ran=false means the check was not run: say so, never report it as passed. Use it on every design before it is shown as ready.

### `kb_charter_sync()`

Bring a charter kept in its own git clone up to date and say which commit it is on: fast-forward only, on its main branch, with a clean tree. The charter shipped with the plugin is a plain folder: there is nothing to pull.

### `kb_house()`

The house profile: company, platform, initiative, owner, people, sources, tracker, naming lists and review names. Read names from here, never from memory. file = where to change them; demo = true while the fictional demo is loaded.
