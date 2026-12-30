# Decisions: level, approver, record

## The five levels
| Level | Scope | Approved by | The record must also hold |
|---|---|---|---|
| 1 Operational | one component; easy to undo | Tech Lead | nothing extra; ten lines are enough |
| 2 Component | several parts of one system | Tech Lead | a look at whether personal data moves |
| 3 Platform | several teams or a shared service | Architect | a request for comments, a rough cost, what it opens to attack |
| 4 Strategic | a business area, a budget or the roadmap | Architect + Business Owner | total cost over three years, a personal-data analysis, a closed request for comments |
| 5 Principle | the whole organisation | Architect + Business Owner + Legal | all of the above, a data protection impact assessment, a yearly review date |

Pick by the widest true statement. Then raise the level by one when the decision is hard to undo, and never go below 3 when it touches personal data across teams. When two levels fit, take the higher one and say why.

A level is not a rank of importance. It says who must agree, and so who shares the decision.

## The path
Proposed -> request for comments (level 3 and up) -> in review -> accepted -> replaced or retired.

- An accepted record is not rewritten. A new record replaces it, and each links to the other.
- Two dates: when it was decided and, when it ends, when it was replaced.
- No agreement in the review: open a request for comments, or postpone with a written tie-break criterion and a date.

## What a record holds
1. **Header:** status, level, date, author, approvers by role, request for comments, review date.
2. **Context:** why now. Limits and forces in play.
3. **Decision:** one affirmative sentence. "We use X for Y because Z."
4. **Options considered:** at least two, each with the reason it was not chosen. Without this the record explains nothing.
5. **Consequences:** what gets better, what gets worse, the risk accepted.
6. **Checks:** what the level asks for (cost, personal data, security, comments).
7. **How we will know:** what to look at in six months.
8. **Links:** related records and evidence.

## The first record is about records
Where none exist, write the first one about the process itself: the levels and approvers, the path, the parts of a record, where records live, how often they are reviewed. It goes through the process it describes.

## Principles come before records
Without written principles every record argues the basics again. Keep five to ten, one sentence each, each with its reason and an example of what it rules out. A record cites them. Examples: an interface contract before a screen; no personal data outside live without masking; a managed service before one we run ourselves.

## Evidence
A record at level 3 or above links to at least one of: a trial, a measurement, a cost estimate, a security review. An opinion is written as an opinion.

## When someone says it is too small to record
"A small one takes ten lines. In six months nobody will remember why, and the debate will cost more than the note." If the decision is one team's and easy to undo, the ten lines are theirs to write and approve.
