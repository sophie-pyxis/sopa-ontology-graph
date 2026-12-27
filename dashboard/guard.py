#!/usr/bin/env python3
"""Which artifacts may be updated, and when. The rule: an artifact its owner has closed stays as it is until the owner asks
for a change to it by name.

    python3 guard.py list                                           the register, by state
    python3 guard.py may <id|slug> [--asked] [--day YYYY-MM-DD]     exit 0 = may be written, 1 = not
    python3 guard.py hook                                           PreToolUse hook: a write to a closed artifact asks first

live = a routine may write it; weekly = on its weekday, or asked; on_request = only when asked; closed = only when asked,
and the hook still asks for a confirmation. An artifact that is not in the register counts as on_request.

The register that ships here (artifacts.json) is a demo. Your own goes in ~/.sopa/artifacts.json (SOPA_HOME): its items
replace the demo ones. A slug may be a word or a UUID."""
import datetime as dt
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from common import E, dm, house  # noqa: E402

UUID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", re.I)


def register(data=None):
    """The user's register, or the demo one, with the states the panel's own data carries on top (the newest word wins)."""
    reg = json.load(open(os.path.join(HERE, "artifacts.json"), encoding="utf-8"))
    own = house.data_dir() / "artifacts.json"
    if own.exists():
        mine = json.loads(own.read_text(encoding="utf-8"))
        reg = {**reg, **mine, "states": {**reg["states"], **mine.get("states", {})}}
    reg = house.fill_json(reg)
    by = {x["id"]: x for x in reg["items"]}
    for x in (data or {}).get("artifacts_reg", []):
        old = by.get(x["id"], {})
        if x.get("since", "") >= old.get("since", ""):
            by[x["id"]] = {**old, **x}
    reg["items"] = list(by.values())
    return reg


def _names(key):
    """Every way a key can name an artifact: as given, the UUID inside it, the last part of a link."""
    key = str(key or "").strip()
    out = [key.lower()]
    m = UUID.search(key)
    if m:
        out.append(m.group(0).lower())
    out.append(re.split(r"[?#]", key)[0].rstrip("/").rsplit("/", 1)[-1].lower())
    return [x for x in dict.fromkeys(out) if x]


def find(key, data=None):
    want = _names(key)
    for x in register(data)["items"]:
        have = {str(x.get(k)).lower() for k in ("id", "slug", "url") if x.get(k)}
        if x.get("url"):
            have |= set(_names(x["url"])[1:])
        if have & set(want):
            return x
    return None


def may(key, asked=False, day=None, data=None):
    x = find(key, data)
    state = x["state"] if x else "on_request"
    if asked or state == "live":
        return True, state
    if state == "weekly" and day:
        return dt.date.fromisoformat(day).weekday() == x.get("weekday", house.get("weekly.weekday", 1)), state
    return False, state


def hook(raw):
    """Never blocks by accident: whatever cannot be read passes, and only a known closed artifact asks."""
    try:
        i = json.loads(raw).get("tool_input") or {}
        key = i.get("slug") or i.get("url")
        x = find(key) if key else None
        if x and x["state"] == "closed":
            since = f" since {x['since']}" if x.get("since") else ""
            return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "ask",
                                           "permissionDecisionReason": f"\"{x['title']}\" has been closed{since} and changes only when its owner asks. Did you ask for this change?"}}
    except Exception:
        pass
    return None


def block(d):
    """The register as a board, for the panel."""
    reg = register(d)
    since = lambda x: f" Since {dm(x['since'])}." if x.get("since") else ""
    cols = []
    for st, lab in reg["states"].items():
        xs = [x for x in reg["items"] if x["state"] == st]
        cols.append(f'<div class="bcol"><h3>{E(lab)}<span>{len(xs)}</span></h3>' + "".join(
            f'<div class="bc{" mine" if st == "live" else " prog" if st == "weekly" else ""}"><span class="bt">' + (f'<a href="{E(x["url"])}">{E(x["title"])}</a>' if x.get("url") else E(x["title"]))
            + f'</span><span class="bw">{E(x.get("why", ""))}{since(x)}</span></div>' for x in xs) + "</div>")
    return ('<div class="keep"><h3>What is updated, and what is not</h3><p>The rule is to leave things alone. The routine writes only to the first two columns. Everything else changes only when you ask for it by name; for a closed one, the plugin still asks whether the request came from you.</p>'
            '<div class="bd">' + "".join(cols) + "</div></div>")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["hook"]:
        out = hook(sys.stdin.read())
        if out:
            print(json.dumps(out, ensure_ascii=False))
    elif a[:1] == ["may"] and len(a) > 1:
        ok, st = may(a[1], "--asked" in a, a[a.index("--day") + 1] if "--day" in a else None)
        print(("may" if ok else "may NOT") + f" be written ({st})")
        sys.exit(0 if ok else 1)
    else:
        for x in register()["items"]:
            print(f"{x['state']:<11}{x['id']:<18}{x['title']}")
