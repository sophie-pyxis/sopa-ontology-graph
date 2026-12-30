# Rhythm: week, review board, risk register, golden path

## The week
Without a stated rhythm the week fills with other people's requests. Place the user's own work first, then the rest.

| Block | Holds | Share |
|---|---|---|
| Own work | principles, records, maps, reference designs, roadmap | about 60% |
| Others | meetings, advice, reviews | about 40% |

These shares are a starting point, not a measured optimum. Below 40% own work for two weeks in a row: raise priorities with the sponsor, with the list of what came in.

- One protected block a day, or two long ones a week. A protected block has a named artifact, not "focus time".
- Prepare next week's agendas before the week ends.
- Close the week with one question: what did I react to that I should have started?

## The weekly note to the sponsor
Three blocks, short, sent without being asked: **what I saw / the risk / the next step.** No empty block. If there is no risk, say what was checked. If the same question comes back two weeks running, the note is not answering it: change its shape.

## Longer cycles
| Every | Do | Result |
|---|---|---|
| two weeks | review board | minutes, records decided |
| month | risk register, cost view | updated risks, one cost line for the sponsor |
| quarter | roadmap and capability map | a new version, with what changed |
| half year | technology radar: adopt, trial, assess, hold | a new version |
| year | principles and level 5 records | confirmed, replaced or retired |

## The review board
**Who:** the architect prepares, leads and writes. The sponsor is present for level 4 and up. Engineering and operations send someone who can say what it costs to build and to run. Product comes when the agenda touches it. Legal comes for personal data or level 5.

**The leader of the meeting does not argue their own case there.** If the architect wrote the record, someone else leads that item.

| When | What |
|---|---|
| one week before | agenda, records in review, open requests for comments, new risks. Nothing is read for the first time in the room |
| 10 min | what was decided last time, what was done, what is still open |
| 30 to 40 min | each record: 5 min to present, 10 to compare options, then the decision |
| 15 min | risks and, once a month, cost |
| 10 min | read the decisions aloud: approved, not approved with the reason, postponed with the criterion |
| within 24 hours | minutes: decision, approvers by role, owner and date of each action |

**Show people outside technology two or three scenarios they care about,** with what gets better and worse in each, not the whole analysis. [B2]

**Exceptions are part of the governance,** not a failure of it: a known way to ask, a role that allows, an end date. [B5]

## Risk register
One line each: **cause -> event -> effect**, likelihood, impact, owner by role, what is done about it, next review. Write the effect in business terms. A risk without an owner is a worry, not an entry.

Order: legal or regulatory, then business, then technical, then a chance to save effort.

## Golden path
A golden path is the approved way made easier than any other: a template, a working example, checks that run by themselves.

1. Build one when the same need shows up in three teams, not before. The first version may be one page that lists the services which work. [B8]
2. Start from the most active team and its most annoying step.
3. Put the rule inside the template, so that following it costs nothing.
4. Measure it by voluntary use. Teams asking for exceptions means the path is wrong before it means the teams are.
5. Name its owner and keep it working. A stale template is worse than none.
6. Share code only when it changes slowly. A library that changes every week sends each change to every team. [B2]

**Stay near the code, off its critical path.** An architect who writes the part everybody waits for becomes the reason to wait. Take a business feature that is needed later. [B1]

## From TOGAF, only what pays
| Use | Adapt | Keep light |
|---|---|---|
| principles, vision, business, data, application and technology views | gap analysis -> roadmap and risk register; compliance -> records and review board | change management -> the quarterly roadmap review |

Every diagram carries its date and its owner. A diagram known to be out of date says so on its face.

*[B…]: the book and the pages are in [books.md](books.md).*
