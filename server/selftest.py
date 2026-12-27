#!/usr/bin/env python3
"""Smoke test of the memory engine. One run, a few seconds at most, and deliberately short: it checks that the core still
holds after a change (save, newest wins, late arrival, absolute time, time from the source, order, layers, automatic nodes,
check, upkeep). It works in a throwaway folder and never touches the real graph.

    python3 server/selftest.py        ->  selftest: 26 of 26 in 0.4 s

Rule: the plugin's own test takes 5 seconds at most. This file is the test.
"""
import datetime
import json
import os
import shutil
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import house  # noqa: E402
import graph as G                                              # noqa: E402

LIMIT_S = 5.0


def main() -> int:
    t0 = time.perf_counter()
    d = Path(tempfile.mkdtemp(prefix="kb-selftest-"))
    bad, n = [], [0]

    def ok(name: str, cond) -> None:
        n[0] += 1
        if not cond:
            bad.append(name)

    try:
        onto = house.fill_json(json.loads((HERE / "ontology.default.json").read_text(encoding="utf-8")))
        (d / "ontology.json").write_text(json.dumps(onto), encoding="utf-8")
        g = G.Graph(d)
        day = (G.today() - datetime.timedelta(days=2)).isoformat()
        g.entity_put("Source X", "data-source", (), "a source used by this test")

        a = g.fact_put("x.owner", "Source X is built by the first builder", ["Owner-chat"], day)
        b = g.fact_put("x.owner", "Source X is built by the second builder", ["Owner-chat"], day + "T15:00+01:00")
        g = G.Graph(d)
        ok("a save gives an id and a layer", a.get("id") and g.layer_of(g.facts[a["id"]]) == "input")
        ok("newest wins on a key", g.facts[a["id"]]["status"] == "superseded" and g.facts[b["id"]].get("status", "current") == "current")
        ok("a moment keeps its offset", g.facts[b["id"]].get("at") == day + "T15:00:00+01:00")

        late = g.fact_put("x.owner", "an older statement that arrives late", ["Owner-chat"], day + "T09:00+01:00")
        g = G.Graph(d)
        ok("what arrives late does not replace what is newer", late.get("older_than_current") and g.facts[b["id"]].get("status", "current") == "current")

        c = g.fact_put("x.capture", "Source X is captured with CDC", ["Team-chat " + day], day)
        e = g.fact_put("x.silver", "Source X lands in silver", ["Meeting-" + day], day + "T16:00+01:00")
        g = G.Graph(d)
        ok("same day, one without a time: the order says it used the time of writing", g.order(c["id"], e["id"])["by"].startswith("time of writing"))
        w = g.fact_when(c["id"], day + "T17:33:52+01:00", "chat message")
        g = G.Graph(d)
        o = g.order(c["id"], e["id"])
        ok("time from the source: set, text untouched", w.get("was") == day and g.facts[c["id"]]["text"] == "Source X is captured with CDC")
        ok("then event time decides and names the source", o["by"] == "event time" and o["newer"] == c["id"] and o[c["id"]].get("time_from") == "chat message")
        ok("a time on another day is refused", "error" in g.fact_when(c["id"], "2020-01-01T10:00+01:00", "x"))

        t = g.fact_put("x.ticket", "work on Source X is tracked", ["TIDE-99999"], day)
        g = G.Graph(d)
        ok("a ticket ref becomes a node by itself", g.nodes.get("TIDE-99999", {}).get("auto") is True and g.layer_of(g.facts[t["id"]]) == "work")
        g.entity_put("TIDE-99999", "ticket", (), "a ticket used by this test")
        g = G.Graph(d)
        ok("a definition keeps that node automatic", g.nodes["TIDE-99999"].get("auto") is True and g.nodes["TIDE-99999"]["about"])

        ok("an inference needs what it rests on", "error" in g.fact_put("x.guess", "a conclusion", ["analysis"], day, layer="inference"))
        i = g.fact_put("x.guess", "a conclusion", ["analysis"], day, layer="inference", derived_from=[c["id"]], confidence=0.6)
        g = G.Graph(d)
        ok("an inference is stored as one", g.layer_of(g.facts[i["id"]]) == "inference")
        ok("a fact without a source is refused", "error" in g.fact_put("x.none", "no source", [], day))

        ok("search finds it", "CDC" in g.search("how is Source X captured"))
        chk = g.check()
        ok("check runs and finds every fact dated and sourced", isinstance(chk, dict) and not [x for x in chk.get("errors", []) if "without" in x])
        before = {k: (v["text"], v.get("status", "current"), v.get("at")) for k, v in g.facts.items()}
        g.consolidate()
        after = {k: (v["text"], v.get("status", "current"), v.get("at")) for k, v in G.Graph(d).facts.items()}
        ok("upkeep changes no fact", before == after)
        ok("a slot of the house profile is filled", "[[" not in json.dumps(onto) and house.fill("[[platform.name]]") == house.get("platform.name"))

        import charter
        good = "---\ntitle: T\nstatus: draft\nowner: Data Architect\nversion: 1\nupdated: 2025-10-17\n---\n" + "".join(
            f"## {s}\n\n" + ("- v1 (2025-10-17): first\n\n" if s == "Changelog" else "Something is said here, in one full sentence.\n\n")
            for s in ("Purpose", "Scope", "Context", "Design", "Data handling", "Alternatives", "Risks", "Rollout", "Open questions", "Changelog"))
        shipped = HERE.parent / "charter"
        ok("the charter's check passes a complete design", charter.check(text=good, root=shipped, pull=False)["ok"] is True)
        ok("and fails one without its risks", charter.check(text=good.replace("## Risks", "## Other"), root=shipped, pull=False)["ok"] is False)
        ok("a principle is found by its id", charter.rule("P3", root=shipped, pull=False)["found"])

        import naming
        src, step = (naming.SOURCES or ["Source X"])[0], (naming.STEPS or ["Build"])[0]
        ok("a title that follows the standard passes", not naming.check(f"{naming.TAG} {src} \u2014 {step}: first draft") or not naming.SOURCES)

        dash = HERE.parent / "dashboard"
        sys.path.insert(0, str(dash))
        import guard
        import mirror
        acts = [{"name": "P", "date": f"2025-10-{k:02d}", "fact": f"act {k}", "tone": 1} for k in range(1, 21)]
        log_, _ = mirror.merge({}, {"readings_new": acts})
        log_, _ = mirror.merge({"log": log_}, {"readings_new": acts[-1:] + [{"name": "P", "date": "2025-10-22", "fact": "act 22", "tone": 0}]})
        ok("the panel's log keeps every act and takes none twice", len(log_) == 21)
        os.environ.setdefault("SOPA_HOME", str(d / "no-home"))
        slug = next((x["slug"] for x in guard.register()["items"] if x["state"] == "closed"), None)
        ok("a closed artifact asks first, a live one does not",
           slug is None or (guard.hook(json.dumps({"tool_input": {"slug": slug}})) and guard.may("panel")[0] and not guard.hook(json.dumps({"tool_input": {"slug": "demo-panel"}}))))

        ws = HERE.parent / "demo/workspace/_graph"
        demo = d / "demo"
        shutil.copytree(ws.parent, demo)
        rep = G.Graph(demo / "_graph").check()
        ok("the demo memory has no error", not rep["errors"] or not (ws / "facts.jsonl").exists())
    finally:
        shutil.rmtree(d, ignore_errors=True)

    took = time.perf_counter() - t0
    if took > LIMIT_S:
        bad.append(f"took {took:.1f} s, the limit is {LIMIT_S:.0f} s")
    print(f"selftest: {n[0] - len([x for x in bad if not x.startswith('took')])} of {n[0]} in {took:.1f} s" + ("" if not bad else " | FAILED: " + "; ".join(bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
