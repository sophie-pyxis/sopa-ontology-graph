---
name: corporate-architect-practice
description: Use when an architect without formal authority needs a way of working - which level a decision has and who approves it, whether a decision record is complete, an architecture review board, a weekly rhythm, a capability map, a stakeholder map, a golden path, a risk register, the first 90 days in a role, or how to handle a technical conflict, a loyalty test, growing scope or the accusation of blocking. Triggers - "what level is this decision", "who approves this", "check this ADR", "prepare the review board", "capability map", "stakeholder map", "how do I say no to this", "they say I am blocking", "I only react to requests", "first weeks in the role", "nível da decisão", "quem aprova", "revisar esse ADR", "mapa de capacidades", "mapa de stakeholders", "como digo não", "estou só reagindo", "primeiros 90 dias".
---

# Architect practice

How an architect gets good decisions made without giving orders: a written process, artifacts people use, an agenda of one's own, and neutral ground between teams. Reply in the user's language. Text for others follows `corporate-exec-comms`.

## 0. Rules above this one
The charter, then accepted decision records and platform standards, then the working agreement, then this skill. If the company already has levels, approvers or a review forum, use those and say so. This skill fills a gap; it never opens a second process beside an existing one.

## 1. Pick the mode
| Mode | The user asks | Read | Give back |
|---|---|---|---|
| **Level** | what level is this, who approves | `references/decisions.md` | level, approver roles, what the record must hold, the reason in one line |
| **Check a record** | is this ADR complete | `references/decisions.md`, then run the script | what is missing, each with the text to add |
| **Review board** | prepare or run the review | `references/rhythm.md` | agenda, or minutes, ready to send |
| **Rhythm** | organise my week, I only react | `references/rhythm.md` | the week, with the user's own work placed first |
| **Map** | capability or stakeholder map | `references/maps.md` | the map, with evidence for each rating |
| **Situation** | conflict, pressure, scope, blocking | `references/influence.md` | what is probably going on, the move, the sentence to say |
| **Wide view** | what is this decision missing, where does AI fit | `references/domains.md` | the questions no single team is asking, each with an owner by role |
| **New role** | first weeks, first 90 days | `references/new-role.md` | the current phase, its one next artifact |

| **Read more** | where does this come from, which book | `references/books.md` | one book, the pages, and what to doubt in it |

One mode per answer unless the user asks for more. End with one next step and what to do in its first two minutes.

## 2. Before you answer
1. With sopa tools: `kb_context` on the topic, `kb_people` for who holds which role, `kb_charter_rule` for a rule that applies.
2. Name roles, not people, in anything others will read.
3. Mark what is assumed. A guess about someone's motive is a hypothesis, with the ordinary explanation first (see `corporate-people-reading`).

## 3. Check a decision record
```bash
python3 <this skill>/scripts/decision_check.py record.md
python3 <this skill>/scripts/decision_check.py --suggest --scope platform --cost --personal-data
```
The first line checks a Markdown record (English or Portuguese headings) against its level. The second suggests a level. `--rules file.json` replaces the levels and approver roles with the company's own. `examples/` holds a complete record and one with two gaps. Exit code 1 means something required is missing. `LOOK AT` lines are advice: a decision that hedges, a reason with no business side, a request for comments without a closing date, personal data in the text. The script reads structure, not quality: read the record yourself and say whether the reasons hold.

## 4. Eight working rules
1. **The process decides, the architect runs it.** Both options, their consequences and the criterion go in the record. The approvers decide.
2. **No problem without a recommendation.** "I found X. I recommend Y. The risk of waiting is Z. I need W from you."
3. **No meeting without an agenda.** Three points and the expected result, sent the day before.
4. **Every artifact has a reader.** Before starting: who uses it, when, and for which decision? No answer means do not start yet.
5. **Every technical artifact has a business line.** Cost, time or risk, in one sentence a non-technical reader can repeat.
6. **The right way is the easy way.** A template people choose beats an approval they avoid.
7. **No sides.** Speak about the system, never about a colleague behind their back.
8. **Small and shared beats perfect and private.** A one-page draft in use teaches more than a finished study nobody saw.

## 5. Limits
- The aim is clear decisions and fair credit. Never hide a motive, steer someone without their knowledge, or let the process carry a decision the user in fact made alone.
- Maps and readings of people are private. They never go into a repository, a ticket, a page for others or the graph.
- Health, family and private life are never an input, for the user or for anyone else.
- For a serious matter (harassment, a formal complaint, a contract) point to a manager, HR or a professional. This is not legal advice.
