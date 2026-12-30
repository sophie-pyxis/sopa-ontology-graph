---
name: corporate-ontology
description: Use when the user asks to see, extend or check the ontology of their work memory, or when the memory needs a concept it cannot express - "ontology", "new entity type", "new relation", "new rule", "shape", "competency question", "the graph cannot answer this", "validate the graph", "kb_check failed", "model this in the graph", "ontologia", "novo tipo de entidade", "nova relação", "pergunta de competência", "validar o grafo". Gives the method (scope by competency questions, reuse before inventing, a small upper layer, stored vs derived, constraints as shapes), the change procedure and the checks that must pass.
---

# Ontology of the work memory

The ontology is the vocabulary of the knowledge graph: which kinds of things exist, how they may relate, what must always hold, and which questions the graph must always answer. Live file: `<workspace>/_graph/ontology.json` (the only hand-edited file of the graph). The plugin ships its starting point as `server/ontology.default.json`. Read it with `kb_ontology()` and `kb_ontology(section)`. Talk to the user in their language; the file itself is token-dense English. Names in it (platform, initiative, sources, roles) come from the house profile (`kb_house`).

## What is in it
The examples use the fictional demo company.

| Section | Holds | Example |
|---|---|---|
| `entity_types` | kinds of things, one-line definition each | `data-source`, `person`, `epic` |
| `supertypes` | the few groups a type belongs to | `agent` = person, team, company, business-unit |
| `link_types` | typed, one-way relations: `from`, `to`, `single` (one current value), `transitive`; a relation may carry a `note` (how or where it holds) | `builds`: person/team -> data-asset; `decides`: person/role -> what it has the final word on |
| `derived` | relations that follow from stored ones, computed on read | `within` = `part_of` at any depth; `works_on` = `builds` then `tracked_by`; `decides_by_role` = `has_role` then `decides` |
| `shapes` | what must hold (constraints) | every source of the initiative has a builder |
| `bindings` | where a type's instances really live | `epic` -> tracker key `TIDE-<n>` |
| `key_sections`, `fact_sections` | where a fact key is filed in the view | `role.` -> Roles and team |
| `personal_keys` | fact keys that are for the owner only: shown as PERSONAL, never exported, never in team-facing text | `comms.reading`, `panel` |
| `competency_questions` | questions with expected answers, run as tests | "Who builds Berth Planner?" |
| `synonyms` | words that widen a question (pt -> en); ranking only | `aprov` -> approve, go/no-go |
| `action_types` | the only ways to write | `fact_put`, `link`, `fact_close` |

## Principles (keep all nine)
1. **Scope by questions.** A term enters only when a competency question needs it. Write the question and its expected answer first; `kb_check` then runs it on every check. A question without an expected answer is not a test.
2. **Reuse before inventing.** An existing type or link first; an alias instead of a second entity. Borrowed meanings, so nothing is reinvented: name = preferred label, `aliases` = alternative labels, `about` = definition; `refs` and `source` = where it was derived from, `recorded_at` = when it was written, `log.jsonl` = the activity; `single` = at most one current value, `transitive`, two-step chains; shapes = closed-world validation.
3. **Few primitives.** A handful of supertypes (`agent`, `data-asset`, `work`, `place`, `knowledge`, `evidence`) plus `role`. A new type joins a supertype or comes with a reason why none fits.
4. **One direction per relation.** No inverse link types: `builds` is read from both ends. Two names for one relation drift apart.
5. **Stored vs derived.** Store what someone stated, with source and date. Derive closures and chains. Never store a derived relation, and say "follows from" when an answer rests on one.
6. **Constraints as shapes.** A shape states what must hold. `kb_check` reports errors (fix now), warnings (decide), notes (minor).
7. **Time on everything.** Valid time (`as_of`, `valid_from`, `valid_to`) and recorded time. A change closes; nothing is deleted.
8. **Roles are relations.** A person's role = `has_role`; who builds = `builds`. `about` says what a thing is, never who holds it today. What a role has the final word on is a relation of the role (`Principal Data Architect -decides-> design`, with a note saying how); the person follows from it (`decides_by_role`), so a change of hands changes one `has_role` line.
9. **People.** No verdicts, stance, trust, health or private-life detail in the graph. Team-facing text takes the role, not the name.

## It evolves by itself
The ontology learns from use, and every learned item is visible and dated.
- **What is learned automatically.** A link type the first time a write needs it: `kb_link` with a new relation name, or a relation written in a fact as `A -relation-> B` between two known entities. An entity type the first time `kb_entity_put` names it. The name is lower-case words joined by `_` or `-`.
- **How it is recorded.** The entry carries `origin: learned`; `learned` lists section, name, date and first use; the version takes a patch step (1.0.0 -> 1.0.1); `changes` and `log.jsonl` (`ontology_edit`) get a line. `kb_layers` and `kb_check` show what was learned.
- **What the machine never does.** Change or remove anything defined by hand (types, domain and range, single, transitive, shapes, bindings, competency questions, personal keys); remove a learned item; learn a supertype.
- **Curating what was learned** (during consolidation, or when `kb_check` lists it): a learned link type that repeats a hand-made one is folded into it (re-link, then end the learned relations); one that proves useful gets its `from`, `to` and `about` written, and its `origin` set to `curated`. Tell the owner in one line what was folded or curated.
- **Layers** (`kb_ontology("layers")`, `kb_layers()`): source, input, research, rules, work, inference, personal. A fact's layer is read from its refs, never typed, except an inference, which is stored with `derived_from` and `confidence`.
- **Deliberate changes go through the steps below**: a new shape, a new competency question, a new layer or a changed definition. Record each in `changes` and tell the owner what changed. An owner who wants to approve each one first says so once, as a pinned rule (`kb_fact_put(..., priority=1)`).

## Changing it by hand
1. State the need as a competency question with its expected answer.
2. `kb_ontology()`: can today's terms express it? Often yes: add entities and relations (`kb_entity_put`, `kb_link`), no ontology change.
3. If not, make the change and tell the owner: the term, its one-line definition, supertype or `from`/`to`, `single` or `transitive`, the shape if any, the question it answers, what it costs (entities to retype, relations to add).
4. Edit `_graph/ontology.json`: add the term; bump `version` (patch = synonyms or questions; minor = a new type, link, derived relation, shape or binding; major = a definition changes meaning); add a line to `changes` with the date and the reason.
5. `kb_check()`: 0 errors and every competency question `ok`. A failing question means the change is not finished.
6. `kb_fact_put("kb.ontology", "<version>: <what changed and why>", ["Owner-chat"])`.
7. If you maintain a fork of the plugin, copy the same change to its `server/ontology.default.json`. A newer default reaches a live ontology with `graph.py <_graph> upgrade-ontology <default.json>`: it adds what is missing and never changes a definition the live one has.

## A worked change (demo company, fictional)
Need: "Which data product stops when a source stops?" Expected answer for Berth Planner: Arrival Board.
- Step 2 shows that today's terms are enough: `kb_link("Arrival Board", "depends_on", "Berth Planner", "<ref>")`. `depends_on` is read from both ends, so no `feeds` relation is added (principle 4).
- The question still goes in `competency_questions` (a patch step), so the graph is tested on it from now on.

## Pitfalls to look for (the check finds the ones in italics)
- Two entities for one thing (a synonym) -> one entity, the other name as an alias. *alias that names two entities*
- One word, two meanings: two areas use one name for different things, and both are right -> two entities, each with its area in the name and in `about` ("lead, marketing", "lead, sales"). Never one entity with a definition that fits neither, and never the bare word as an alias of both. When a question uses the bare word, ask which area it means, or answer for both. Source: Khononov (2022), *Learning Domain-Driven Design*, p. 34-35.
- A type with one instance and no question that needs it -> an entity of an existing type.
- A link whose ends accept anything -> name the supertypes on each side. *unknown type in a link*
- A loop in `part_of`, `depends_on` or `reports_to`. *loop*
- The role or the owner written in `about` -> a relation.
- Ticket status, hours and dates copied into the graph -> they stay in the tracker (binding); the graph keeps the key.
- A derived relation stored as an edge -> remove the edge (`kb_link ... end=true`), keep the rule.
- A term without a definition. *entities without a definition*
- A type or link nothing uses. *note*

## Shapes (kinds)
- `required` (`fields`): every current fact has them.
- `unique_current_key`: one current fact per key.
- `max_current` / `min_current` (`relation`, `per` from|to, `max` | `min`, and for `min_current` a `for_each` set: `{relation, to, types}`).
- `stale` (`key_prefixes`, `max_age_days`): dated facts that need a new look.
- `forbid_pattern` (`pattern`, `why`, optional `scope: entity`, `entity`, `except_keys`): retired or sensitive wording.
- Built in: link ends match `from`/`to`; no loop in a transitive link; a bound type has its key; no credential; no torn line.

## Competency questions (two forms)
- Edges: `{"q", "op": "edges", "relation", "from" | "to", "want": "from" | "to", "types": [...], "min": n, "expect": [entities the answer must contain]}`; `relation` may be a derived one. Expect a role, not the person who holds it today.
- Facts: `{"q", "op": "facts", "query", "expect": [fact keys]}`: one of the expected keys must be in the top three.

## Command line (when the server tools are not loaded)
`python3 "<the plugin folder>/server/graph.py" "<workspace>/_graph" check | stats | people | upgrade-ontology <default.json>`
