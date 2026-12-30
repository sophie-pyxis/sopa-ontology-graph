# Skills reference

A skill is a set of instructions your assistant loads when a request fits. You can also call one by name. All of them read names from the house profile.

| Skill | Use it to | Main tools |
|---|---|---|
| `corporate-memory` | answer from the memory first, and save what was confirmed | `kb_context`, `kb_graph`, `kb_fact_put` |
| `corporate-ontology` | extend the vocabulary and keep it valid | `kb_ontology`, `kb_check` |
| `corporate-standards` | check a design, a ticket or code against the charter and the records | `kb_charter_check`, `kb_charter_rule` |
| `corporate-architecture-diagrams` | draw architecture with a clear layout, colours and labels | `kb_diagram` |
| `corporate-visuals` | pick the right figure for a question, then check it in a browser | `kb_visual_pick`, `kb_diagram`, `kb_icons` |
| `corporate-artifact-standard` | give a page or deck the house look and order | `kb_view_set` |
| `corporate-artifact-to-repo` | turn a design page into a folder for a pull request | bundled scripts |
| `corporate-exec-comms` | write messages, recaps, papers and escalations in UK business English | `kb_comms_check` |
| `corporate-jira` | name epics and cards with one grammar | `kb_title_check` |
| `corporate-panel` | build a private daily page: what to do, deadlines, load, the mirror | `dashboard/` builders |
| `corporate-weekly` | write the weekly brief and the leadership agenda | `dashboard/` builders |
| `corporate-architect-practice` | find the level and approvers of a decision, check a decision record, run a review board, map capabilities and stakeholders, handle a conflict without taking sides | `decision_check.py`, `kb_people`, `kb_diagram` |
| `corporate-people-reading` | read a message or a meeting in plain words: what was said, what is probable, what cannot be known | none |

No skill sends a message, changes a ticket or pushes code on its own. Each one prepares, and you decide.

The full trigger text is in [server/corpus/skills-catalog.md](../server/corpus/skills-catalog.md).
