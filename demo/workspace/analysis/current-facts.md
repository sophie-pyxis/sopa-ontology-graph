---
title: Current facts (machine layer)
lang: en
kind: facts-ledger
---
# Current facts

Line: `- FT-### [topic] fact @since <sources> ~was: replaced fact (to date)`.
View of `_graph/facts.jsonl`, written by the graph layer. Change a fact with `kb_fact_put` and retire one with `kb_fact_close`.
A hand edit here is not lost: on the next read a changed line becomes a new version of its fact and a new line a new fact; a deleted line comes back.
Newest fact per key wins; the replaced one stays in the graph as history. Precedence: charter > ADRs and platform standards > repo docs > decisions > analysis > raw sources.

## Roles and team
- FT-005 [role.idris] Idris Vance speaks for the shippers and accepts each product with two real shipments @2025-09-02 <F001>
- FT-009 [team.language] team-facing text is UK business English; the owner's notes may be in any language @2025-09-03 <Owner-chat 2025-09-03>
- FT-014 [team.absolute-dates] write dates in full (2025-10-21), never next week or soon @2025-09-08 <Owner-chat 2025-09-08>
- FT-015 [team.one-next-step] every message to one person ends with one request, one role and one date @2025-09-08 <Owner-chat 2025-09-08>
- FT-020 [role.clara] Clara Duarte joins as Project Manager and keeps the board from 2025-09-15 @2025-09-15 <F005>
- FT-021 [team.brief] the weekly brief is one page: decisions first, then dates, then risks @2025-09-15 <F005>
- FT-031 [team.builders] Mei Tanaka takes Customs Gateway from Owen Baptiste, who starts Reefer Telemetry @2025-09-30 <F008>

## The initiative
- FT-004 [pilot.purpose] Shipper Pilot answers three shipper questions: when does my vessel berth, was my cargo kept cold, where are my papers @2025-09-02 <F001>
- FT-012 [pilot.steps] steps of a source: Scope and design, Connect, Land, Conform, Publish, Acceptance @2025-09-05 <working agreement>
- FT-013 [pilot.scope] pilot = five sources and three products: Arrival Board, Cold Chain Report, Clearance Tracker; nothing else before it opens @2025-09-05 <DEC-001>
- FT-033 [pilot.group] first group = eight shippers, all with cargo in at least two of the three products @2025-10-02 <DEC-003> ~was: first group = twelve shippers (to 2025-10-02)
- FT-045 [pilot.open-date] pilot opens to shippers on 2025-12-08 @2025-10-14 <DEC-005> ~was: pilot opens to shippers on 2025-11-24 (to 2025-10-14)
- FT-046 [pilot.freeze] no change to live from 2025-11-28 until the pilot opens @2025-10-14 <DEC-005>
- FT-047 [pilot.alerts] temperature alerts by e-mail are out of the pilot; the question comes back after it opens @2025-10-15 <DEC-006>

## Sources
- FT-010 [source.berth.export] Berth Planner sends one file an hour at minute 10; no change feed exists @2025-09-04 <F002>
- FT-018 [source.reefer.volume] about 1,900 refrigerated containers report; one reading every 5 minutes each @2025-09-10 <F003>
- FT-022 [source.manifest.corrections] Cargo Manifest sends a correction as a full new manifest, not as a change; the newest per voyage wins @2025-09-16 <F006>
- FT-025 [source.berth.time] Berth Planner times are quay local time; stored as UTC with the port offset in its own column @2025-09-23 <ADR-0005,F007> ~was: Berth Planner times carry no time zone (to 2025-09-23)
- FT-030 [source.crm.fields] Shipper CRM loads account name, account number and one contact e-mail; phone numbers are not loaded @2025-09-29 <DEC-002>
- FT-032 [source.customs.messages] Customs Gateway repeats a message when it gets no receipt; 3 in 100 are repeats @2025-10-01 <F010>
- FT-037 [source.reefer.cost] streaming the reefer readings costs about 4 times the 15-minute files; no reader asked for less than 15 minutes @2025-10-07 <F011>
- FT-038 [source.reefer.feed] Reefer Telemetry readings arrive as files every 15 minutes @2025-10-08 <ADR-0004> ~was: Reefer Telemetry readings are streamed continuously (to 2025-10-08)
- FT-039 [source.customs.status] products show only the latest status of a declaration; silver keeps every status @2025-10-09 <DEC-004>
- FT-040 [source.berth.state] Berth Planner is live since 2025-10-10 @2025-10-10 <TIDE-111>
- FT-041 [source.words] berthing time (ropes tied) and arrival time (vessel at the pilot station) are two columns; before, both were called arrival @2025-10-10 <C-001,F012>
- FT-054 [source.reefer.risk] Reefer Telemetry is the source most likely to move the opening date: it is the only one still in design and Cold Chain Report has no other source @2025-10-17 <analysis>
- FT-055 [source.crm.risk] Shipper CRM can start late without moving the date: only the per-shipper view of Arrival Board needs it @2025-10-17 <analysis>

## Data products
- FT-042 [product.arrival] Arrival Board shows the next 72 hours and the age of the last Berth Planner file @2025-10-10 <F012>
- FT-043 [product.clearance] Clearance Tracker says who has to act next: shipper, agent or customs @2025-10-10 <F012>
- FT-044 [product.cold] Cold Chain Report counts minutes outside the agreed temperature; it does not judge the cargo @2025-10-10 <F012>

## Platform rules
- FT-008 [platform.originals] arriving files are kept unchanged in bronze for 400 days @2025-09-03 <ADR-0001>
- FT-024 [platform.container-key] one container key in every source: owner code + serial + check digit; a row with a wrong check digit goes to quarantine @2025-09-18 <ADR-0003>
- FT-026 [platform.time] all times are stored in UTC; a local time is shown only with its place @2025-09-23 <ADR-0005>
- FT-027 [platform.personal-data] personal data is masked between bronze and silver; bronze is read by two named roles @2025-09-24 <platform-standards/access.md>
- FT-034 [env.sandbox] each engineer has one sandbox; it is emptied on Sundays @2025-10-03 <platform-standards/environments.md>
- FT-035 [env.staging] staging rehearses a release on the data of the day before @2025-10-03 <platform-standards/environments.md>
- FT-036 [env.live] live changes only after one full night of green checks in staging @2025-10-03 <platform-standards/environments.md>

## State of work
- FT-048 [state.manifest] Cargo Manifest is in Conform; quarantine holds 41 rows with a wrong check digit @2025-10-16 <TIDE-118>
- FT-049 [state.customs] Customs Gateway is in Land; originals arrive, repeats are not removed yet @2025-10-16 <TIDE-124>
- FT-050 [state.crm] Shipper CRM is in Connect; read access is asked for in OPS-41 @2025-10-16 <OPS-41>
- FT-051 [state.reefer] Reefer Telemetry is in Scope and design; design version 2 goes to the design review on 2025-10-21 @2025-10-16 <TIDE-131>
- FT-053 [next] Nadia Reyes: send Reefer Telemetry design version 2 for comments by 2025-10-20 @2025-10-17 <Owner-chat 2025-10-17>

## Working agreements
- FT-001 [design.roles] every design names five roles in words: data architect (go or no-go), enterprise architect (exceptions), delivery lead, data engineer, the accepting team @2025-09-02 <working agreement>
- FT-002 [design.people-view] people view cells are words: owns, does, owns and does, consulted, informed; never single letters @2025-09-02 <working agreement>
- FT-003 [design.placeholders] a value the record does not hold is shown as a named input chip with a legend; never as a blank or a guess @2025-09-02 <working agreement>
- FT-007 [design.review] a design is reviewed at the design review, Tuesdays; comments close the day before; the data architect gives the go or no-go in the meeting @2025-09-02 <F001>
- FT-016 [panel.focus] keep Tuesday and Thursday mornings free for design work @2025-09-09 <Owner-chat 2025-09-09>
- FT-023 [research.check-digit] ISO 6346 defines the check digit of a container number @2025-09-17 <https://en.wikipedia.org/wiki/ISO_6346>
- FT-028 [research.freshness] data contracts often state freshness as a service level the reader agrees to @2025-09-25 <https://bitol-io.github.io/open-data-contract-standard/>
- FT-052 [personal.access-requests] take the list of tables along when asking for access: it was the first question each time @2025-10-16 <F013>
