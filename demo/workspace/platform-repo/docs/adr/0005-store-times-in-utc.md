---
title: ADR-0005 Store times in UTC
date: 2025-09-24
status: accepted
---
# ADR-0005: Store times in UTC

## Decision

Times are stored in UTC. The port's offset sits in its own column. A local time is shown only with the name of the place.

## Why

Berth Planner's times had no time zone, and vessels cross several.

## What else was considered

Local time everywhere: easy to read, impossible to subtract.
