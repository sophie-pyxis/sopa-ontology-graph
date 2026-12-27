---
title: Design review: Berth Planner
date: 2025-09-23
---
# Design review, 23 September 2025: Berth Planner

- 10:10 Owen Baptiste shows that the times in the export are quay local time. The vendor confirmed it in writing on 22 September.
- 10:25 Decision: store UTC, and keep the port offset in its own column. The rule applies to every source: ADR-0005.
- 10:35 Nadia Reyes gives a go to the Berth Planner design, version 3.
