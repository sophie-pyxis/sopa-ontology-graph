---
title: Reefer Telemetry: from source to Cold Chain Report
status: review
owner: Principal Data Architect
version: 2
updated: 2025-10-17
---
# Reefer Telemetry: from source to Cold Chain Report

## 1. Purpose

Tell a shipper for how many minutes a refrigerated container was outside its agreed temperature.

## 2. Scope

In: temperature, set point and battery. Out: alerts by e-mail (DEC-006) and any judgement on the cargo.

## 3. Context

About 1,900 containers report every 5 minutes. A vessel at sea sends its readings in one block at the coast.

## 4. Design

A file arrives every 15 minutes (ADR-0004). Readings are ordered by the time they were measured, not by the time they arrived. The report adds up the minutes outside the range.

## 5. Data handling

No personal data. Readings are kept for 400 days. The report is at most one hour behind for containers on land. For containers at sea it says since when no reading has come.

## 6. Alternatives

A continuous stream was designed first (ADR-0002). It lost on cost, and no reader needs readings that fast.

## 7. Risks

A late block changes a report that a shipper has already read. The report shows when it was last changed.

## 8. Rollout

1. Ten containers in staging. 2. All containers in staging. 3. Live. Way back: the report page is switched off, and the readings stay stored.

## 9. Open questions

- How long must a history stay available to a shipper? Delivery Lead, by 2025-10-24.

## 10. Changelog

- v2 (2025-10-17): 15-minute files instead of a stream
- v1 (2025-09-09): first version, as a stream
