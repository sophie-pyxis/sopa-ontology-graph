**English** | [Português](pt/data-schema.md)

# Data schema

Everything is a plain file. You can read it, copy it and keep it in version control.

## Folders

```
~/.sopa/                      your data (SOPA_HOME moves it)
  house.json                  your names; merged over server/house.default.json
  config.json                 what is indexed
  index-<id>.sqlite           the search index, one per workspace; safe to delete, it is rebuilt
  notes/                      written by kb_note
  models/                     the embedding model
  icons/custom/               your own SVG files, used as custom/<name>
  workspace/                  the demo, or your own folder (SOPA_WORKSPACE or house.json sets it)
    workspace.json            name, demo flag, and a fixed "today" for the demo
    sources/                  F001_title-YYYY-MM-DD.md
    context/                  how things stand; context/personal/ is marked personal
    analysis/current-facts.md a view written by the graph
    analysis/decisions/       DEC-001_title.md
    roadmap/                  plan, recaps, sent messages
    artifacts/                snapshots of living pages, with _registry.json
    platform-repo/            docs/adr/, platform-standards/, docs/designs/
    _graph/                   the knowledge graph
```

## The graph: one JSON object per line

Files only grow. A change is a new line with the same id; the last line for an id is its state. `kb_consolidate` moves older lines to `history.jsonl`.

**facts.jsonl**

| Field | Meaning |
|---|---|
| `id` | `FT-001` and up |
| `key` | the topic, such as `pilot.open-date`; one current fact per key |
| `text` | the fact, in one line |
| `refs` | where it comes from; at least one |
| `as_of` | the day it became true |
| `at` | the exact moment, when it is known |
| `recorded_at` | the moment it was written |
| `status` | `current` or `superseded` |
| `was` | the text it replaced |
| `valid_from`, `valid_to` | the days between which it held |
| `superseded_by` | the fact that replaced it |
| `priority` | 1 standing rule, 2 normal, 3 background |
| `derived_from`, `confidence` | only for an inference |

**nodes.jsonl**: `name`, `entityType`, `aliases`, `about`, `recorded_at`; `auto: true` when a reference created it.

**edges.jsonl**: `from`, `relationType`, `to`, `valid_from`, `valid_to`, `source`, `note`, `recorded_at`.

**log.jsonl**: one line per write: the action, its arguments, when, and by whom.

**ontology.json**: see [Ontology](ontology.md).

## Two clocks

`as_of` says when something became true. `recorded_at` says when it was written down. A fact that arrives late does not replace a newer one: order is decided by when things happened.

## The facts view

`analysis/current-facts.md` shows the current facts, one per line:

```
- FT-045 [pilot.open-date] pilot opens to shippers on 2025-12-08 @2025-10-14 <DEC-005> ~was: pilot opens to shippers on 2025-11-24 (to 2025-10-14)
```

If you edit this file by hand, the change is taken in as a new version of the fact. A copy of the edited file is kept in `_graph/backup/`.

## House profile

`server/house.default.json` is the one place where names live. Your `~/.sopa/house.json` is merged over it, key by key. A list replaces the whole default list. A `[[platform.name]]` slot in a template or in the ontology is filled from it.

## Environment variables

| Variable | Sets |
|---|---|
| `SOPA_HOME` | the data folder; default `~/.sopa` |
| `SOPA_HOUSE` | the house profile file |
| `SOPA_WORKSPACE` | the workspace folder |
| `SOPA_CHARTER` | the charter folder |
| `SOPA_NO_EMBED` | `1` turns off search by meaning; nothing is downloaded |
| `SOPA_SERVER` | the server folder the page builders use |

## Pages

The panel, the weekly page and the leadership agenda each read one JSON file. Their fields are in [dashboard/README.md](../dashboard/README.md).
