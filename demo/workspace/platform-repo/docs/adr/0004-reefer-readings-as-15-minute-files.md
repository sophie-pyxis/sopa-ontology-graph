---
title: ADR-0004 Reefer readings as 15-minute files
date: 2025-10-08
status: accepted
---
# ADR-0004: Reefer readings as 15-minute files

## Decision

Reefer Telemetry readings arrive as files every 15 minutes. Replaces ADR-0002.

## Why

The stream cost four times as much, and the readers need readings within the hour (F011).

## What else was considered

Hourly files: cheaper still, but one missed file would already break the promise to readers.
