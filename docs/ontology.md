**English** | [Português](pt/ontology.md)

# Ontology

The ontology is the vocabulary of the memory: which kinds of thing exist, how they may relate, and what must hold. It lives in `_graph/ontology.json` in your workspace. A new workspace gets a copy of `server/ontology.default.json`, with your names filled in from the house profile.

## Layers: where a fact comes from

The layer is read from the fact's sources. Nobody has to choose it.

| Layer | Holds | Example in the demo |
|---|---|---|
| source | what a document, a ticket or a meeting says | Berth Planner sends one file an hour |
| input | what the owner stated or decided | write dates in full |
| research | what was read outside the project | ISO 6346 defines the check digit |
| rules | the charter, decision records, standing rules | all times are stored in UTC |
| work | tickets, status and pace | Customs Gateway is in Land |
| inference | a conclusion, with the facts it rests on and a confidence | Reefer Telemetry is the likeliest to move the date |
| personal | for the owner only; never in text for others | keep Tuesday mornings free |

## Entity types

Types sit under six groups: **agent** (person, team, company, business unit), **data asset** (system, data source), **work** (epic, initiative, ticket, use case), **place** (platform, environment, layer), **knowledge** (rule, concept, document, tool and others) and **evidence** (episode, finding, document). A person's role is a relation, `has_role`, so a role can change and keep its history.

## Relations

Stored relations are only what somebody stated: `builds`, `designs`, `part_of`, `tracked_by`, `decides`, `feeds`, `depends_on`, `governed_by` and others. Each has a direction, allowed types on both ends and, where it applies, "only one at a time".

Three relations are **derived on read** and never stored:

- `within`: inside something at any depth;
- `works_on`: the epic of the source a person builds;
- `decides_by_role`: what a person decides through the role they hold today.

## Shapes: what must hold

`kb_check` tests the graph against the shapes. An **error** must be fixed; a **warning** needs a human look. Examples: every fact has a date and a source; one current fact per key; a person has one current role; every source of the initiative has a builder, a designer and an epic; a status fact older than seven days is stale; no credentials and no health details.

## Competency questions

These are questions the memory must be able to answer, such as "Which role gives the go or no-go on a design?". `kb_check` asks them all. In a new workspace they are optional, so an empty memory has no errors. Remove `"optional": true` from a question once your memory should always answer it.

## It learns, visibly

When a write needs a relation or a type that does not exist, the ontology adds it, marks it as learned, dates it and logs it. It never changes what a person defined, and it removes nothing. Set `evolution.auto` to `false` to switch this off.
