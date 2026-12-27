"""The house profile: every name this plugin shows (company, platform, owner, people, sources, tracker keys) comes from here.

Order, last one wins: server/house.default.json, then ~/.sopa/house.json (or the file SOPA_HOUSE names).
Objects are merged key by key; a list in your file replaces the default list. Standard library only.

    from house import get, fill, people, source_names
    get("platform.name")                 -> "TIDE"
    fill("Who builds on [[platform.name]]?")   -> text with every [[path]] replaced
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SLOT = re.compile(r"\[\[([a-z_]+(?:\.[a-z_0-9]+)*)\]\]")


def data_dir() -> Path:
    return Path(os.environ.get("SOPA_HOME") or Path.home() / ".sopa").expanduser()


def _merge(base: dict, over: dict) -> dict:
    out = dict(base)
    for k, v in over.items():
        out[k] = _merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


def load() -> dict:
    prof = json.loads((HERE / "house.default.json").read_text(encoding="utf-8"))
    own = Path(os.environ.get("SOPA_HOUSE") or data_dir() / "house.json").expanduser()
    if own.exists():
        prof = _merge(prof, json.loads(own.read_text(encoding="utf-8")))
    return prof


HOUSE = load()


def reload() -> dict:
    """Read the profile again (after `init`, or in a test)."""
    fresh = load()
    HOUSE.clear()
    HOUSE.update(fresh)
    return HOUSE


def get(path: str, default=""):
    cur = HOUSE
    for part in path.split("."):
        if isinstance(cur, list) and part.isdigit() and int(part) < len(cur):
            cur = cur[int(part)]
        elif isinstance(cur, dict) and part in cur:
            cur = cur[part]
        else:
            return default
    return cur


def fill(text: str) -> str:
    """Replace every [[path]] slot with its value; an unknown slot is left as it is, so a typo is visible."""
    def one(m):
        v = get(m.group(1), None)
        return m.group(0) if v is None or isinstance(v, (dict, list)) else str(v)
    return SLOT.sub(one, text)


def fill_json(obj):
    """fill() over every string of a JSON value, keys included."""
    if isinstance(obj, str):
        return fill(obj)
    if isinstance(obj, list):
        return [fill_json(x) for x in obj]
    if isinstance(obj, dict):
        return {fill(k): fill_json(v) for k, v in obj.items()}
    return obj


def people() -> list:
    return get("people", [])


def first_names() -> list:
    return [p.get("first") or p["name"].split()[0] for p in people()]


def source_names() -> list:
    return [s["name"] for s in get("sources", [])]


def tracker_url(key: str) -> str:
    return get("tracker.url") + key


def key_pattern() -> str:
    """Regex alternatives for the tracker keys: TIDE|OPS."""
    return "|".join(re.escape(k) for k in get("tracker.keys", [])) or "(?!x)x"
