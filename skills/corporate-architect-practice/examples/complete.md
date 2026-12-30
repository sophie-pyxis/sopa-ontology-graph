<!-- Example (demo company, fictional). Passes decision_check.py. -->
# ADR-0004: Reefer readings arrive as files every 15 minutes
- **Status:** Accepted
- **Level:** 3
- **Date:** 2025-10-08
- **Approvers:** Architect
- **RFC:** RFC-0002, closed
- **Cost:** 40 a month, estimate of 2025-10-06

## Context
The continuous stream needed someone on call at night.
## Decision
We land one file of readings every 15 minutes, because a breach is reported by the hour.
## Options considered
- Keep the stream: rejected, the night work has no owner.
- One file a day: rejected, a breach would be seen too late.
## Consequences
Simpler to run. Worse: a breach shows up to 15 minutes later.
## Security
One new folder, written by one account.
## How we will know
No night call in six months.
