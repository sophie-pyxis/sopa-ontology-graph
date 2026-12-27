---
title: ADR-0002 Stream reefer readings
date: 2025-09-10
status: superseded by ADR-0004
---
# ADR-0002: Stream reefer readings

## Decision

Reefer Telemetry readings are read as a continuous stream.

## Why

The devices send every 5 minutes, and a stream shows each reading at once.

## What else was considered

Files every 15 minutes: thought too slow at the time. Nobody had asked the readers.
