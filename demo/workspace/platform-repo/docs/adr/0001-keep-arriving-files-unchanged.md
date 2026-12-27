---
title: ADR-0001 Keep arriving files unchanged
date: 2025-09-03
status: accepted
---
# ADR-0001: Keep arriving files unchanged

## Decision

Every arriving file is stored as it came, for 400 days.

## Why

Without the original, nobody can tell a source error from a loading error.

## What else was considered

Keeping only the cleaned rows: cheaper, but a wrong rule could never be undone.
