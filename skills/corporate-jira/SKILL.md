---
name: corporate-jira
description: Use before creating, renaming, splitting or reviewing any epic, task or card in Jira or another tracker - "create a card", "rename this ticket", "standardise the names", "review the backlog", "new epic", "padronizar nomes", "novo épico", a drafted title. Gives the one naming grammar (epic, initiative card, other cards), where the vocabulary of streams, sources, themes and steps lives, the rules for moving a card on evidence, and checks a title with kb_title_check.
---

# Tracker naming and card upkeep

One shape for every title, so a backlog can be read, sorted and filtered without opening anything. Precedence: what the delivery lead said about the initiative's epics and cards > the project manager's pattern > the vocabulary below. Initiatives keep their project-code names.

The grammar is fixed. The words come from the house profile (`kb_house`, or `server/house.default.json`): platform name, initiative name, `[TAG]` and label, streams, themes, sources, steps, tracker keys. `<Platform>`, `[TAG]` and `<initiative label>` below stand for those values.

| What | Shape | Example (demo company) |
|---|---|---|
| Epic | `<Platform> / <Stream> / <Theme>` | `TIDE / Shipper Pilot / Customs Gateway` |
| Card of the initiative (carries its label) | `[TAG] <Subject> — <Step>[: <detail>][ (<qualifier>)]` | `[SP] Customs Gateway — Conform: map the authority's codes to five plain states` |
| Any other card | `<Subject> — <Step>[: <detail>]` | `Measures — Cost: monthly storage cost per source` |

## Vocabulary (the source of truth is `naming` and `sources` in the house profile; `server/naming.py` applies it)
- **Streams** (`naming.streams`): the second part of an epic title. The initiative is one of them.
- **Sources** (`sources[].name`): written exactly as listed. A work stream of a source may follow in lower case when `naming.substreams` lists it. Example (demo company): `Cargo Manifest corrections`.
- **Themes** (`naming.themes`): the subject of a card that is not about one source.
- **Steps of a source** (`naming.steps`), written the same way for every source, in the order of the list. The default list: Scope and design · Connect · Land · Conform · Publish · Acceptance.
- **Measure types** (`naming.measure_types`): `Measures — <Type>: <what>`.

## Rules
1. Subject = one source or one theme. A card about a data product names every source it reads, joined by ` + `, the leading source first.
2. One em dash with a space on each side; a capital letter after it. Detail after a colon in lower case unless it is a name.
3. Never in a title: a person's name (the owner is the assignee; a reviewer goes in the description; access tickets about one user are the exception), a status, a full stop, a date other than the week of a weekly card. Arrows are `->`. Under 125 characters.
4. `[TAG]` on every card that carries the initiative's label, and only there. Labels: the initiative's label + one label per source in the subject.
5. Work closed before the standard was adopted keeps the names it had: it is the record of what was done.
6. In messages to the team say "tasks" and "epics", not "cards".

## Workflow
1. Draft the title; `kb_title_check(title, kind, labels)` -> fix every issue it lists (its `suggestion` applies only the mechanical fixes).
2. Show the owner the change, then apply it in the tracker (field `summary` in Jira): the tracker is the one place a card lives. Descriptions that quote the old title change with it.
3. Epic: also set start and due dates, the labels and the description sections Goal, Scope, Roadmap, Owner, Depends on, Stories, Done when. The owner's own cards: What and why, Acceptance criteria, Dependencies, Evidence.
4. A title that cannot fit the vocabulary means the vocabulary is missing a word: propose the new source, theme or step to the owner, add it to their house profile (`~/.sopa/house.json`; a list there replaces the default list, so write the whole list), then name the card.

## Moving a card that belongs to someone else
Cards are kept at the status the work is really in (in progress, done). Move another person's card only when the owner has asked for this upkeep.
1. Read the record first: meeting transcripts and recaps, the engineering chat, the pull requests, the comments on the card. Map each statement to one card; a statement that fits two cards moves neither.
2. Move only on evidence. An epic follows its tasks: in progress once one of them is in progress or done. A card whose result and deliverables are already recorded on it is done.
3. Every such move carries a comment on that card: `Status moved to <status>.`, then `Source: <meeting and date, chat message, pull request, or the result on the card>`, then one line asking the card's owner to correct it. UK English, facts only.
4. No clear evidence = no move: list the card for the owner as not moved, with the reason.
5. Then mirror: refresh the day's tracker files and run `dashboard/refresh.py` once (corporate-panel). The project manager's page and the leadership agenda change only on their day or when the owner asks. Record the moves and their sources with `kb_fact_put` (one key for the state of the tracker), with the time.

## Graph
- After creating or renaming an epic: `kb_entity_put("<KEY>", "epic", about="<epic title>")` and, for the epic of a source, `kb_link("<source>", "tracked_by", "<KEY>", "Jira")` (it closes the previous epic of that source) and `kb_link("<KEY>", "part_of", "<initiative>", "Jira")`.
- A build that changes hands: `kb_link("<old person>", "builds", "<source>", end=true)` then `kb_link("<new person>", "builds", "<source>", "<ref>")`. `kb_check` warns when a source of the initiative has no builder, no data architect who designs it or no epic.
- Status, hours, due dates and assignees stay in the tracker: the graph keeps the key, not a copy.
