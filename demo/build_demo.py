#!/usr/bin/env python3
"""Builds the demo graph (demo/workspace/_graph and the view analysis/current-facts.md) from the lists below.

    python3 demo/build_demo.py

Quillhaven Logistics, its platform and every person here are invented. Each fact is written on the day it is dated, through the
same actions a user has, so the history (replaced facts, ended relations) is real history of the store."""
import json
import shutil
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "server"))
import graph as G  # noqa: E402
import house  # noqa: E402

WS = HERE / "workspace"
P = "Shipper Pilot"
BP, CM, CG, SC, RT = "Berth Planner", "Cargo Manifest", "Customs Gateway", "Shipper CRM", "Reefer Telemetry"
AB, CR, CT = "Arrival Board", "Cold Chain Report", "Clearance Tracker"
NADIA, TOMAS, PRIYA, OWEN, MEI, CLARA, IDRIS, LENA = [p["name"] for p in house.people()]

ENTITIES = [
    ("Quillhaven Logistics", "company", ["Quillhaven"], "fictional port and freight operator"),
    ("TIDE", "platform", ["Trusted Integrated Data Environment"], "Quillhaven's data platform"),
    (P, "initiative", ["pilot"], "five sources and three data products, opened to a first group of shippers"),
    (BP, "data-source", ["berth plan"], "vessel calls and berth windows; hourly export"),
    (CM, "data-source", ["manifest"], "what each vessel carries, line by line"),
    (CG, "data-source", ["customs feed"], "declaration status messages, one per change"),
    (SC, "data-source", ["CRM"], "shipper accounts and contacts"),
    (RT, "data-source", ["reefer feed", "telemetry", "reefer readings"], "temperature readings from refrigerated containers"),
    (AB, "use-case", [], "expected arrivals for the next 72 hours, per shipper"),
    (CR, "use-case", ["cold chain"], "temperature history of each refrigerated container"),
    (CT, "use-case", [], "where each declaration stands"),
    (NADIA, "person", ["Nadia"], "designs the platform's data and its access rules"),
    (TOMAS, "person", ["Tomas"], "platform choices across the company"),
    (PRIYA, "person", ["Priya"], "scope, order and dates of the pilot"),
    (OWEN, "person", ["Owen"], "builds Berth Planner and Reefer Telemetry"),
    (MEI, "person", ["Mei"], "builds Cargo Manifest, Customs Gateway and Shipper CRM"),
    (CLARA, "person", ["Clara"], "the board, the calendar and the weekly brief"),
    (IDRIS, "person", ["Idris"], "speaks for the shippers"),
    (LENA, "person", ["Lena"], "database access and load"),
    ("Principal Data Architect", "role", ["data architect"], "data design and access; gives the go or no-go on a design"),
    ("Enterprise Architect", "role", [], "platform choices; rules on exceptions"),
    ("Delivery Lead", "role", [], "scope, order and dates"),
    ("Data Engineer", "role", [], "builds sources and products"),
    ("Project Manager", "role", ["PM"], "board, calendar, weekly brief"),
    ("Shippers' Desk Lead", "role", [], "what shippers need, and acceptance"),
    ("Database Administrator", "role", ["DBA"], "access to source databases"),
    ("Shippers' Desk", "team", [], "the team that answers shippers and accepts the products"),
    ("Data Engineering", "team", [], "the team that builds on TIDE"),
    ("TIDE-100", "epic", [], "TIDE / Shipper Pilot / Governance"),
    ("TIDE-101", "epic", [], "TIDE / Shipper Pilot / Berth Planner"),
    ("TIDE-102", "epic", [], "TIDE / Shipper Pilot / Cargo Manifest"),
    ("TIDE-103", "epic", [], "TIDE / Shipper Pilot / Customs Gateway"),
    ("TIDE-104", "epic", [], "TIDE / Shipper Pilot / Shipper CRM"),
    ("TIDE-105", "epic", [], "TIDE / Shipper Pilot / Reefer Telemetry"),
    ("container key", "concept", ["container_id"], "owner code + serial + check digit; the one key that joins sources"),
]

# (from, relation, to, source, day, note)
RELATIONS = [
    *[(p["name"], "has_role", p["role"], "F001", "2025-09-02", "") for p in house.people() if p["name"] != CLARA],
    (CLARA, "has_role", "Project Manager", "F005", "2025-09-15", ""),
    *[(p["name"], "works_for", "Quillhaven Logistics", "F001", "2025-09-02", "") for p in house.people()],
    (P, "part_of", "TIDE", "F001", "2025-09-02", ""),
    *[(s, "part_of", P, "DEC-001", "2025-09-05", "") for s in (BP, CM, CG, SC, RT)],
    *[(NADIA, "designs", s, "F001", "2025-09-02", "") for s in (BP, CM, CG, SC, RT)],
    (OWEN, "builds", BP, "F001", "2025-09-02", ""), (OWEN, "builds", CG, "F001", "2025-09-02", ""),
    (MEI, "builds", CM, "F001", "2025-09-02", ""), (MEI, "builds", SC, "F001", "2025-09-02", ""),
    (OWEN, "builds", RT, "F008", "2025-09-30", ""), (MEI, "builds", CG, "F008", "2025-09-30", ""),
    *[(s, "tracked_by", f"TIDE-{101 + i}", "F009", "2025-09-08", "") for i, s in enumerate((BP, CM, CG, SC, RT))],
    (P, "tracked_by", "TIDE-100", "F009", "2025-09-08", ""),
    (BP, "feeds", AB, "DEC-001", "2025-09-05", ""), (CM, "feeds", AB, "DEC-001", "2025-09-05", ""), (CM, "feeds", CT, "DEC-001", "2025-09-05", ""),
    (CG, "feeds", CT, "DEC-001", "2025-09-05", ""), (RT, "feeds", CR, "DEC-001", "2025-09-05", ""), (SC, "feeds", AB, "DEC-001", "2025-09-05", "which shipper sees what"),
    ("Shippers' Desk", "validates", AB, "DEC-001", "2025-09-05", ""), ("Shippers' Desk", "validates", CR, "DEC-001", "2025-09-05", ""), ("Shippers' Desk", "validates", CT, "DEC-001", "2025-09-05", ""),
    (PRIYA, "decides", P, "F001", "2025-09-02", "scope, order and dates"),
    ("Principal Data Architect", "decides", "design", "working agreement", "2025-09-02", "gives the go or no-go, at the design review"),
    ("Enterprise Architect", "decides", "exception", "charter exceptions", "2025-09-02", "allows it or not, with an end date"),
    (LENA, "knows", BP, "F002", "2025-09-04", ""), (IDRIS, "knows", SC, "F001", "2025-09-02", ""),
    (CR, "depends_on", RT, "DEC-001", "2025-09-05", ""), (CT, "depends_on", "container key", "ADR-0003", "2025-09-18", ""),
    (CM, "governed_by", "container key", "ADR-0003", "2025-09-18", ""),
]
UNLINK = [(OWEN, "builds", CG, "2025-09-30", "moved to Mei Tanaka so that Owen Baptiste can start Reefer Telemetry")]

# (key, text, refs, when, options)
FACTS = [
    ("design.roles", "every design names five roles in words: data architect (go or no-go), enterprise architect (exceptions), delivery lead, data engineer, the accepting team", ["working agreement"], "2025-09-02", {"priority": 1}),
    ("design.people-view", "people view cells are words: owns, does, owns and does, consulted, informed; never single letters", ["working agreement"], "2025-09-02", {"priority": 1}),
    ("design.placeholders", "a value the record does not hold is shown as a named input chip with a legend; never as a blank or a guess", ["working agreement"], "2025-09-02", {"priority": 1}),
    ("design.review", "a design is reviewed at the design review, Tuesdays; comments close the day before; the data architect gives the go or no-go in the meeting", ["F001"], "2025-09-02T10:40+00:00", {}),
    ("pilot.purpose", "Shipper Pilot answers three shipper questions: when does my vessel berth, was my cargo kept cold, where are my papers", ["F001"], "2025-09-02T09:20+00:00", {}),
    ("role.idris", "Idris Vance speaks for the shippers and accepts each product with two real shipments", ["F001"], "2025-09-02T09:50+00:00", {}),
    ("pilot.open-date", "pilot opens to shippers on 2025-11-24", ["F001"], "2025-09-02T10:05+00:00", {}),
    ("platform.originals", "arriving files are kept unchanged in bronze for 400 days", ["ADR-0001"], "2025-09-03", {}),
    ("source.berth.export", "Berth Planner sends one file an hour at minute 10; no change feed exists", ["F002"], "2025-09-04T13:15+00:00", {}),
    ("source.berth.time", "Berth Planner times carry no time zone", ["F002"], "2025-09-04T13:30+00:00", {}),
    ("pilot.scope", "pilot = five sources and three products: Arrival Board, Cold Chain Report, Clearance Tracker; nothing else before it opens", ["DEC-001"], "2025-09-05T15:00+00:00", {"priority": 1}),
    ("pilot.steps", "steps of a source: Scope and design, Connect, Land, Conform, Publish, Acceptance", ["working agreement"], "2025-09-05", {"priority": 1}),
    ("source.reefer.feed", "Reefer Telemetry readings are streamed continuously", ["ADR-0002"], "2025-09-10", {}),
    ("source.reefer.volume", "about 1,900 refrigerated containers report; one reading every 5 minutes each", ["F003"], "2025-09-10T08:30+00:00", {}),
    ("pilot.group", "first group = twelve shippers", ["F004"], "2025-09-11T14:00+00:00", {}),
    ("role.clara", "Clara Duarte joins as Project Manager and keeps the board from 2025-09-15", ["F005"], "2025-09-15T08:45+00:00", {}),
    ("team.brief", "the weekly brief is one page: decisions first, then dates, then risks", ["F005"], "2025-09-15T09:00+00:00", {}),
    ("source.manifest.corrections", "Cargo Manifest sends a correction as a full new manifest, not as a change; the newest per voyage wins", ["F006"], "2025-09-16T11:00+00:00", {}),
    ("platform.container-key", "one container key in every source: owner code + serial + check digit; a row with a wrong check digit goes to quarantine", ["ADR-0003"], "2025-09-18", {}),
    ("source.berth.time", "Berth Planner times are quay local time; stored as UTC with the port offset in its own column", ["ADR-0005", "F007"], "2025-09-23T10:25+00:00", {}),
    ("platform.time", "all times are stored in UTC; a local time is shown only with its place", ["ADR-0005"], "2025-09-23T10:30+00:00", {"priority": 1}),
    ("platform.personal-data", "personal data is masked between bronze and silver; bronze is read by two named roles", ["platform-standards/access.md"], "2025-09-24", {"priority": 1}),
    ("source.crm.fields", "Shipper CRM loads account name, account number and one contact e-mail; phone numbers are not loaded", ["DEC-002"], "2025-09-29T16:10+00:00", {}),
    ("team.builders", "Mei Tanaka takes Customs Gateway from Owen Baptiste, who starts Reefer Telemetry", ["F008"], "2025-09-30T10:15+00:00", {}),
    ("source.customs.messages", "Customs Gateway repeats a message when it gets no receipt; 3 in 100 are repeats", ["F010"], "2025-10-01T12:00+00:00", {}),
    ("pilot.group", "first group = eight shippers, all with cargo in at least two of the three products", ["DEC-003"], "2025-10-02T15:30+00:00", {}),
    ("env.sandbox", "each engineer has one sandbox; it is emptied on Sundays", ["platform-standards/environments.md"], "2025-10-03", {}),
    ("env.staging", "staging rehearses a release on the data of the day before", ["platform-standards/environments.md"], "2025-10-03", {}),
    ("env.live", "live changes only after one full night of green checks in staging", ["platform-standards/environments.md"], "2025-10-03", {}),
    ("source.reefer.cost", "streaming the reefer readings costs about 4 times the 15-minute files; no reader asked for less than 15 minutes", ["F011"], "2025-10-07T09:40+00:00", {}),
    ("source.reefer.feed", "Reefer Telemetry readings arrive as files every 15 minutes", ["ADR-0004"], "2025-10-08", {}),
    ("source.customs.status", "products show only the latest status of a declaration; silver keeps every status", ["DEC-004"], "2025-10-09T14:20+00:00", {}),
    ("source.berth.state", "Berth Planner is live since 2025-10-10", ["TIDE-111"], "2025-10-10T07:30+00:00", {}),
    ("source.words", "berthing time (ropes tied) and arrival time (vessel at the pilot station) are two columns; before, both were called arrival", ["C-001", "F012"], "2025-10-10T13:00+00:00", {}),
    ("product.arrival", "Arrival Board shows the next 72 hours and the age of the last Berth Planner file", ["F012"], "2025-10-10T13:20+00:00", {}),
    ("product.clearance", "Clearance Tracker says who has to act next: shipper, agent or customs", ["F012"], "2025-10-10T13:35+00:00", {}),
    ("product.cold", "Cold Chain Report counts minutes outside the agreed temperature; it does not judge the cargo", ["F012"], "2025-10-10T13:50+00:00", {}),
    ("pilot.open-date", "pilot opens to shippers on 2025-12-08", ["DEC-005"], "2025-10-14T10:50+00:00", {}),
    ("pilot.freeze", "no change to live from 2025-11-28 until the pilot opens", ["DEC-005"], "2025-10-14T10:55+00:00", {}),
    ("pilot.alerts", "temperature alerts by e-mail are out of the pilot; the question comes back after it opens", ["DEC-006"], "2025-10-15T09:10+00:00", {}),
    ("state.manifest", "Cargo Manifest is in Conform; quarantine holds 41 rows with a wrong check digit", ["TIDE-118"], "2025-10-16T16:00+00:00", {}),
    ("state.customs", "Customs Gateway is in Land; originals arrive, repeats are not removed yet", ["TIDE-124"], "2025-10-16T16:05+00:00", {}),
    ("state.crm", "Shipper CRM is in Connect; read access is asked for in OPS-41", ["OPS-41"], "2025-10-16T16:10+00:00", {}),
    ("state.reefer", "Reefer Telemetry is in Scope and design; design version 2 goes to the design review on 2025-10-21", ["TIDE-131"], "2025-10-16T16:15+00:00", {}),
    ("next", "Nadia Reyes: send Reefer Telemetry design version 2 for comments by 2025-10-20", ["Owner-chat 2025-10-17"], "2025-10-17T08:05+00:00", {}),
    ("team.language", "team-facing text is UK business English; the owner's notes may be in any language", ["Owner-chat 2025-09-03"], "2025-09-03T08:00+00:00", {}),
    ("team.absolute-dates", "write dates in full (2025-10-21), never next week or soon", ["Owner-chat 2025-09-08"], "2025-09-08T08:10+00:00", {"priority": 1}),
    ("team.one-next-step", "every message to one person ends with one request, one role and one date", ["Owner-chat 2025-09-08"], "2025-09-08T08:12+00:00", {}),
    ("research.check-digit", "ISO 6346 defines the check digit of a container number", ["https://en.wikipedia.org/wiki/ISO_6346"], "2025-09-17", {}),
    ("research.freshness", "data contracts often state freshness as a service level the reader agrees to", ["https://bitol-io.github.io/open-data-contract-standard/"], "2025-09-25", {}),
    ("panel.focus", "keep Tuesday and Thursday mornings free for design work", ["Owner-chat 2025-09-09"], "2025-09-09T07:30+00:00", {}),
    ("personal.access-requests", "take the list of tables along when asking for access: it was the first question each time", ["F013"], "2025-10-16T17:00+00:00", {}),
]
# (key, text, keys it rests on, confidence, when)
INFERENCES = [
    ("source.reefer.risk", "Reefer Telemetry is the source most likely to move the opening date: it is the only one still in design and Cold Chain Report has no other source", ["state.reefer", "product.cold", "pilot.open-date"], 0.7, "2025-10-17T08:20+00:00"),
    ("source.crm.risk", "Shipper CRM can start late without moving the date: only the per-shipper view of Arrival Board needs it", ["state.crm", "product.arrival"], 0.55, "2025-10-17T08:25+00:00"),
]
CLOSE = [("pilot.alerts-draft", "draft idea, answered by DEC-006", "2025-10-15")]


def on(day: str):
    G.Graph._fixed_day = lambda self: date.fromisoformat(day[:10])
    G.CLOCK = date.fromisoformat(day[:10])


def main() -> int:
    fixed, folder = G.Graph._fixed_day, WS / "_graph"
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    onto = house.fill_json(json.loads((HERE.parent / "server/ontology.default.json").read_text(encoding="utf-8")))
    for c in onto["competency_questions"]:                     # the demo must answer every question, so none is optional here
        c.pop("optional", None)
    (folder / "ontology.json").write_text(json.dumps(onto, ensure_ascii=False, indent=1), encoding="utf-8")
    on("2025-09-02")
    g, bad = G.Graph(folder, actor="demo"), []

    def must(r):
        if "error" in r:
            bad.append(r["error"])
        return r

    general = house.fill_json(json.loads((HERE.parent / "server/entities.default.json").read_text(encoding="utf-8")))
    for name, kind, aliases, about in ENTITIES + [(e["name"], e["type"], e["aliases"], e["about"]) for e in general]:
        must(g.entity_put(name, kind, aliases, about))
    steps = [(d, 0, lambda r=r: g.link(r[0], r[1], r[2], r[3], r[4], r[5])) for r in RELATIONS for d in [r[4]]]
    steps += [(u[3], 1, lambda u=u: g.unlink(*u)) for u in UNLINK]
    steps += [(f[3], 2, lambda f=f: g.fact_put(f[0], f[1], f[2], f[3], **f[4])) for f in FACTS]
    steps.append(("2025-09-26T11:00+00:00", 2, lambda: g.fact_put("pilot.alerts-draft", "idea: e-mail the shipper when a container leaves its temperature range", ["F008"], "2025-09-26T11:00+00:00")))
    for day, _, act in sorted(steps, key=lambda s: (s[0][:10], s[1], s[0])):
        on(day)
        must(act())
    cur = lambda key: next(f["id"] for f in g.facts.values() if f["key"] == key and f.get("status", "current") == "current")
    for key, why, day in CLOSE:
        on(day)
        must(g.fact_close(cur(key), why))
    for key, text, rests, conf, when in INFERENCES:
        on(when)
        must(g.fact_put(key, text, ["analysis"], when, derived_from=[cur(k) for k in rests], confidence=conf))
    on("2025-10-17")
    view = WS / "analysis/current-facts.md"
    view.unlink(missing_ok=True)
    for n in g.nodes.values():                                 # nodes the engine made from a reference get a short definition
        if not n.get("about") and n["name"] in ABOUT:
            g.entity_put(n["name"], n["entityType"], (), ABOUT[n["name"]])
    g.consolidate()
    g.sync_view(view)
    ents = [{"name": n["name"], "type": n["entityType"], "aliases": n.get("aliases", []), "about": n.get("about", "")} for n in g.nodes.values() if not n.get("auto")]
    (WS / "entities.json").write_text(json.dumps(ents, ensure_ascii=False, indent=1), encoding="utf-8")
    G.Graph._fixed_day = fixed
    rep = G.Graph(folder).check()
    print(G.report(rep))
    print("problems while building:", bad or "none")
    return 1 if bad or rep["errors"] else 0


ABOUT = {
    "ADR-0001": "keep arriving files unchanged", "ADR-0002": "stream reefer readings (replaced by ADR-0004)", "ADR-0003": "one container key",
    "ADR-0004": "reefer readings as 15-minute files", "ADR-0005": "store times in UTC",
    "DEC-001": "scope of the pilot", "DEC-002": "phone numbers are not loaded", "DEC-003": "first group of eight shippers",
    "DEC-004": "latest customs status only in products", "DEC-005": "opening date and freeze", "DEC-006": "no e-mail alerts in the pilot",
}

if __name__ == "__main__":
    sys.exit(main())
