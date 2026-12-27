---
title: ADR-0003 One container key
date: 2025-09-18
status: accepted
---
# ADR-0003: One container key

## Decision

Every source carries the same container key: owner code, serial number and check digit. A row whose check digit is wrong goes to quarantine.

## Why

Three sources write the number in three ways, and joins lost rows without a warning.

## What else was considered

Matching on parts of the number: it joined different containers in the test.
