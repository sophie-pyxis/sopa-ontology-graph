---
name: corporate-standards
description: "Use before writing or reviewing any architecture, design, data pipeline, code, pull request, ticket or technical message, and when someone asks \"does this follow our standards\", \"is this allowed\" or \"do we need an exception\": validates it against the charter (principles P1 to P8), the platform's decision records (ADRs) and the team's working agreement, and proposes an Exception where it differs."
---

# Standards (charter + ADRs + working agreement)

Every architecture and code piece (artifact, design, code, pull request, ticket, card, technical message) must match three things before it goes out:
- the charter: eight principles in `charter/principles/` (P1 to P8) and the reference pages in `charter/reference/`;
- the platform's ADRs and platform standards (`platform-repo/docs/adr` in the workspace);
- the team's working agreement, in the platform repo.

Mismatch -> a proposed Exception (rule, what instead, why, role that allows it, end date) or a question to the enterprise architect. Never silence.

The charter that ships with this plugin is a small working example. A company points `charter.path` in the house profile, or `SOPA_CHARTER`, at its own; read the rules that are there, not the ones remembered from here. Names of people, platform and sources come from the house profile (`kb_house`).

## 1. Load the reference
1. Memory first: `kb_context(topic)` and `kb_facts(topic=...)` give the current facts and the rules that apply.
2. The rule itself: `kb_charter_rule("P4")` for a principle, `kb_charter_rule("design-page")`, `("data-handling")` or `("exceptions")` for a reference page. `kb_charter_sync` says which copy is in use.
3. The decision behind a rule: the ADR (`kb_search`, then `kb_get(ref)`). Cite the principle or the ADR number, with the section.
4. Repo newer than the index (`kb_status`) -> tell the owner; offer to reindex.
5. Pull a platform repo only when the owner asks: clean tree, fast-forward only.
6. A source that cannot be read -> use the checklist below and say which reference was not read.

## 2. Checklist before publishing
1. **Owner (P1).** Every dataset names one role that answers for it, in the design and in the catalogue with the same words.
2. **Original kept (P2).** What arrived is stored before anything changes it, with its arrival time and origin. Fixes happen in a later layer.
3. **Right layer.** Bronze holds what arrived, silver conforms it, gold serves a reader's question. A reader outside the pipeline uses the published layer. Where the ADRs say otherwise, they win.
4. **One meaning (P3).** Each term is defined once and linked. Units and time zones are in the name or the type.
5. **Least data (P4).** Each personal field has a question that needs it. Say per dataset: left out, masked or restricted, and the keep period (`charter/reference/data-handling.md`). "Handled securely" names no action.
6. **Freshness (P5).** The acceptable age is agreed with the reader, in hours, and shown next to the result.
7. **Way back (P6).** Each rollout step works alone and has a way back. A step that cannot be undone is recorded as a decision.
8. **Route.** The way a source is read follows the platform's ADR on ingestion. Another route needs a reason and an Exception.
9. **Environments.** A trial runs in the sandbox, a check in staging, and live changes only through the team's release route.
10. **Decision on record (P7).** The choice, the reason, the options that lost, the date and the role. A changed decision is a new record that points at the old one.
11. **Plain words (P8).** The request comes first; full dates; named roles; known, assumed and unknown are marked as such.
12. **Design page.** The markdown passes `kb_charter_check`: front matter, ten sections in order, changelog. `ran: false` = not checked; say so.
13. **Process.** A design is agreed before build work that is hard to undo. Each change has a ticket.
14. **Fact or inference.** What comes from the repo or the memory cites its source; the rest is marked as inference.
15. **Exception.** Write it as `charter/reference/exceptions.md` asks, under Risks in the design, and take it to the enterprise architect.

Example (demo company): a design for Shipper CRM asks for contact phone numbers "in case the desk needs them". P4 applies: no question needs the field, so it is left out. If the Shippers' Desk later names a question, the design gets a new version with the field, its keep period and who may read it.

## 3. Ask a person first
Ask the owner before any step that cannot be undone, costs money, changes live data or publishes something. Say what the step does and how to go back. Never put a secret or personal data in a repo, a ticket or a chat (P4, P6).

## 4. Artifact standard
Artifacts follow the `corporate-artifact-standard` skill: dark theme, polished and visual (C4, TOGAF, BIAN, flows, infographics), executive layer first, then principal data + enterprise architecture citing principles and ADR numbers.

## 5. When done
Tell the owner, in their language and in a few lines:
- what was checked;
- what passed;
- what failed, with the rule and its source;
- Exceptions or questions raised.

A conflict with a recorded decision goes to the open questions of the memory with both citations; a changed fact is written with `kb_fact_put`. Everything written outside the chat is in English.
