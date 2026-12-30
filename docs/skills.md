**English** | [Português](pt/skills.md)

# Skills reference

A skill is a set of instructions your assistant loads when a request fits. You can also call one by name. All of them read names from the house profile.

You do not need to learn the names. Say what you want, as in the middle column.

## Remember

| Skill | Say, for example | Main tools |
|---|---|---|
| `corporate-memory`: answers from the memory first, and saves what was confirmed | "Who builds Customs Gateway?" | `kb_context`, `kb_graph`, `kb_fact_put` |
| `corporate-ontology`: extends the vocabulary and keeps it valid | "The memory needs a type for contracts." | `kb_ontology`, `kb_check` |

## Decide

| Skill | Say, for example | Main tools |
|---|---|---|
| `corporate-architect-practice`: levels and approvers of a decision, review board, maps, conflicts, a new role. [Guide](architect-practice.md) | "What level is this decision, and who approves it?" | `decision_check.py`, `kb_people` |
| `corporate-standards`: checks a design, a ticket or code against the charter and the records | "Does this design follow our rules?" | `kb_charter_check`, `kb_charter_rule` |

## Draw and publish

| Skill | Say, for example | Main tools |
|---|---|---|
| `corporate-visuals`: picks the right figure for a question and checks it in a browser. Also holds the [guide for pages that can be heard](../skills/corporate-visuals/references/narration.md) | "Show where the pilot stands." | `kb_visual_pick`, `kb_diagram`, `kb_icons` |
| `corporate-podcast`: writes a class about a page, records it with open voices on your computer and keeps one episode per day. [Guide](podcast.md) | "Make today's episode of my panel." | `episode.py` |
| `corporate-architecture-diagrams`: draws architecture with a clear layout, colours and labels | "Draw how a manifest reaches the board." | `kb_diagram` |
| `corporate-artifact-standard`: gives a page or deck the house look and order | "Make this page easier to read." | `kb_view_set` |
| `corporate-artifact-to-repo`: turns a design page into a folder for a pull request | "Put this design in the repository." | bundled scripts |

## Write and read people

| Skill | Say, for example | Main tools |
|---|---|---|
| `corporate-exec-comms`: messages, recaps, papers and escalations in UK business English | "Write the recap of today's review." | `kb_comms_check` |
| `corporate-jira`: names epics and cards with one grammar | "Name this ticket." | `kb_title_check` |
| `corporate-people-reading`: what was said, what is probable, what cannot be known | "What did they mean by this?" | none |

## Follow the work

| Skill | Say, for example | Main tools |
|---|---|---|
| `corporate-panel`: a private daily page with what to do, deadlines, load and the mirror | "Build my panel for today." | `dashboard/` builders |
| `corporate-weekly`: the weekly brief and the leadership agenda | "Write this week's brief." | `dashboard/` builders |

No skill sends a message, changes a ticket or pushes code on its own. Each one prepares, and you decide.

The full trigger text is in [server/corpus/skills-catalog.md](../server/corpus/skills-catalog.md).
