<!-- Example (demo company, fictional). The cost and the second option are missing on purpose. -->
# ADR-0004: Reefer readings arrive as files every 15 minutes
- **Status:** Accepted
- **Level:** 3
- **Date:** 2025-10-08
- **Approvers:** Architect
- **RFC:** RFC-0002, closed

## Context
The continuous stream needed someone on call at night.
## Decision
We land one file of readings every 15 minutes, because a breach is reported by the hour.
## Options considered
- Keep the stream: rejected, the night work has no owner.
## Consequences
Simpler to run. Worse: a breach shows up to 15 minutes later.
## Security
One new folder, written by one account.
## How we will know
No night call in six months.
