---
title: The charter
version: 1.0.0
---
# The charter

[Em português](../docs/pt/charter.md)

A small set of rules for designing data work. It ships with SOPA as a working example and as a sensible default. Replace it with your own: set `charter.path` in your house profile, or `SOPA_CHARTER`, to any folder with the same three parts.

| Part | What it holds |
|---|---|
| `principles/` | Eight short rules. They outrank everything else in the memory. |
| `reference/` | How to apply them: the design page, words for data, exceptions. |
| `check_design.py` | A check that a design page has what a reviewer needs. |

Order when two texts disagree: the charter, then accepted decision records (ADRs) and platform standards, then house rules. A rule may be broken only by a recorded exception: see `reference/exceptions.md`.
