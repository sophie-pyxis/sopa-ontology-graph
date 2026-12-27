---
title: Berth Planner: from source to Arrival Board
status: accepted
owner: Principal Data Architect
version: 3
updated: 2025-09-23
---
# Berth Planner: from source to Arrival Board

## 1. Purpose

Tell a shipper when a vessel will berth, for the next 72 hours.

## 2. Scope

In: open vessel calls and berth windows. Out: berth fees and tug bookings.

## 3. Context

Berth Planner writes one file an hour with every open call. It has no change feed, and its times carry no time zone.

## 4. Design

Each file is stored as it came. A load compares it with the previous file and keeps one row per vessel call, with its history. Arrival Board reads the newest row per call.

```mermaid
flowchart LR
  file[Hourly file] --> bronze[Stored original] --> silver[One row per vessel call] --> board[Arrival Board]
```

## 5. Data handling

The file holds no personal data. Files are kept for 400 days (ADR-0001). The board is at most 70 minutes behind the source, and it shows the age of the last file.

## 6. Alternatives

Reading the vendor's database directly was considered. It lost because the vendor changes its tables without notice.

## 7. Risks

A missing file leaves the board out of date. The board shows the age of its data and turns amber after three hours.

## 8. Rollout

1. Load into staging for one week. 2. Compare 50 calls with the port's own log. 3. Release to live. Way back: point the board at the previous release.

## 9. Open questions

None. The time zone question was closed on 2025-09-22.

## 10. Changelog

- v3 (2025-09-23): times stored in UTC, port offset kept
- v2 (2025-09-16): history per vessel call
- v1 (2025-09-09): first version
