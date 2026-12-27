#!/usr/bin/env python3
"""Speaks MCP over stdio to the real server, as a client does, and calls EVERY tool once. In a throwaway home folder.

    python3 server/mcp_smoke.py [--embed]        ->  smoke: 39 tools, 0 failed

--embed also loads the embedding model (a download of about 220 MB the first time)."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
UV = shutil.which("uv") or str(Path.home() / ".local/bin/uv")
home = Path(tempfile.mkdtemp(prefix="sopa-smoke-"))
env = {**os.environ, "SOPA_HOME": str(home / ".sopa")}
for k in ("SOPA_WORKSPACE", "SOPA_HOUSE", "SOPA_CHARTER"):
    env.pop(k, None)
if "--embed" not in sys.argv:
    env["SOPA_NO_EMBED"] = "1"
errlog = open(home / "server.log", "w+", encoding="utf-8")
p = subprocess.Popen([UV, "run", "--quiet", "--script", str(HERE / "kb.py"), "serve"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                     stderr=errlog, text=True, bufsize=1, env=env, encoding="utf-8")
n = 0


def rpc(method, params=None, notify=False):
    global n
    msg = {"jsonrpc": "2.0", "method": method, **({"params": params} if params is not None else {})}
    if not notify:
        n += 1
        msg["id"] = n
    p.stdin.write(json.dumps(msg) + "\n")
    p.stdin.flush()
    while not notify:
        line = p.stdout.readline()
        if not line:
            errlog.seek(0)
            raise SystemExit("the server closed:\n" + errlog.read()[-3000:])
        r = json.loads(line)
        if r.get("id") == n:
            return r


KPIS = json.dumps({"type": "kpis", "title": "Two numbers", "represents": "a test", "items": [{"label": "Open", "value": 20}, {"label": "Done", "value": 6}]})
DESIGN = str(HERE.parent / "demo/workspace/platform-repo/docs/designs/sources/berth-planner.md")
# (tool, arguments, text the answer must hold)
CALLS = [
    ("kb_status", {}, "1.0.0"), ("kb_house", {}, "TIDE"), ("kb_reindex", {}, "seconds"),
    ("kb_context", {"topic": "why did the reefer readings move to files"}, "15 minutes"),
    ("kb_facts", {"query": "opening date"}, "2025-12-08"), ("kb_facts", {"topic": "pilot", "history": True}, "2025-11-24"),
    ("kb_search", {"query": "check digit quarantine", "k": 3}, "quarantine"), ("kb_get", {"ref": "ADR-0004"}, "15 minutes"),
    ("kb_recent", {"days": 3650}, "graph"), ("kb_history", {"ref": "ART-01"}, "history"), ("kb_artifacts", {}, "ART-03"),
    ("kb_artifact_put", {"ref": "ART-02", "markdown": "# Arrival Board: first sketch\n\nA second version.", "version": "2"}, "ART-02"),
    ("kb_entity", {"name": "Berth Planner"}, "relations"), ("kb_related", {"ref": "DEC-005"}, "DEC-005"),
    ("kb_note", {"text": "a note made by the smoke test", "topic": "smoke"}, "saved_to"),
    ("kb_diagram", {"target": "list"}, "source-flow"), ("kb_diagram", {"template": "access-sequence", "target": "svg"}, "<svg"),
    ("kb_diagram", {"spec": KPIS, "target": "svg"}, "How to read"), ("kb_icons", {"query": "database"}, "ui/database"),
    ("kb_visual_pick", {"need": "who approves what"}, "matrix"), ("kb_view_set", {"kind": "status"}, "kpis"),
    ("kb_title_check", {"title": "[SP] Customs Gateway \u2014 Land: first files", "labels": ["shipper-pilot"]}, "true"),
    ("kb_comms_check", {"text": "[Shipper CRM access] - Action required\nLena, could you open read access by Wednesday 22 October 2025?"}, "score"),
    ("kb_graph", {"query": "who builds Customs Gateway"}, "Mei Tanaka"), ("kb_graph", {"query": "who builds Customs Gateway", "at": "2025-09-20"}, "Owen Baptiste"),
    ("kb_card", {"name": "Reefer Telemetry"}, "Cold Chain Report"), ("kb_path", {"a": "Owen Baptiste", "b": "Cold Chain Report"}, "Reefer Telemetry"),
    ("kb_people", {}, "Lena Hofmann"), ("kb_layers", {}, "inference"), ("kb_order", {"a": "FT-001", "b": "FT-002"}, "FT-00"), ("kb_bench", {}, "p50_ms"),
    ("kb_fact_put", {"key": "smoke.one", "text": "the smoke test wrote this", "refs": ["Owner-chat"], "as_of": "2025-10-16"}, "FT-056"),
    ("kb_fact_when", {"fact_id": "FT-056", "as_of": "2025-10-16T09:00+00:00", "source": "smoke test"}, "time_from"),
    ("kb_fact_pin", {"fact_id": "FT-056", "priority": 3}, "FT-056"), ("kb_fact_close", {"fact_id": "FT-056", "why": "the test is over"}, "FT-056"),
    ("kb_entity_put", {"name": "Smoke Source", "entity_type": "data-source", "about": "made by the smoke test"}, "Smoke Source"),
    ("kb_link", {"source": "Smoke Source", "relation": "part_of", "target": "Shipper Pilot"}, "part_of"),
    ("kb_link", {"source": "Smoke Source", "relation": "part_of", "target": "Shipper Pilot", "end": True}, "ended"),
    ("kb_check", {}, "0 error(s)"), ("kb_ontology", {"section": "layers"}, "personal"), ("kb_consolidate", {}, "moved_to_history"),
    ("kb_charter_sync", {}, "plain folder"), ("kb_charter_check", {"path": DESIGN}, "\"ok\":true"), ("kb_charter_rule", {"name": "P3"}, "One word"),
]


def main() -> int:
    t = time.time()
    init = rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "smoke", "version": "1"}})["result"]
    print(f"initialize: {time.time() - t:.1f} s, {init['serverInfo']['name']} {init['serverInfo']['version']}, {len(init.get('instructions') or '')} characters of instructions")
    rpc("notifications/initialized", notify=True)
    tools = {x["name"] for x in rpc("tools/list", {})["result"]["tools"]}
    for _ in range(1200 if "--embed" in sys.argv else 100):               # wait for the first index
        st = json.dumps(rpc("tools/call", {"name": "kb_status", "arguments": {}})["result"])
        if '\\"last_scan\\": null' not in st and '"last_scan": null' not in st:
            break
        time.sleep(0.3)
    bad = [f"not called: {x}" for x in sorted(tools - {c[0] for c in CALLS})]
    for name, args, want in CALLS:
        t = time.time()
        r = rpc("tools/call", {"name": name, "arguments": args})
        res = r.get("result") or {}
        text = "\n".join(c.get("text", "") for c in res.get("content", [])) or json.dumps(r.get("error"))
        good = not res.get("isError") and not r.get("error") and want.lower() in text.lower()
        print(f"{'ok  ' if good else 'FAIL'} {name:<18} {1000 * (time.time() - t):6.0f} ms" + ("" if good else f"  wanted {want!r}, got: {text[:300]}"))
        if not good:
            bad.append(name)
    print(f"smoke: {len(tools)} tools, {len(bad)} failed" + (": " + ", ".join(bad) if bad else ""))
    return 1 if bad else 0


if __name__ == "__main__":
    try:
        code = main()
    finally:
        p.terminate()
        p.wait(timeout=10)
        shutil.rmtree(home, ignore_errors=True)
    sys.exit(code)
