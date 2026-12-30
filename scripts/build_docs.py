#!/usr/bin/env python3
"""Writes docs/tools.md and server/corpus/skills-catalog.md from what the server and the skills say about themselves.

    python3 scripts/build_docs.py

Run it after a change to a tool's description or to a skill's front matter."""
import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GROUPS = [
    ("Ask", "Read the memory.", ["kb_context", "kb_graph", "kb_facts", "kb_search", "kb_get", "kb_card", "kb_people", "kb_path", "kb_entity", "kb_related", "kb_order"]),
    ("Follow change", "What is new, and what it replaced.", ["kb_recent", "kb_history", "kb_layers"]),
    ("Write", "Every write is checked against the ontology and logged. Nothing is deleted.", ["kb_fact_put", "kb_fact_close", "kb_fact_when", "kb_fact_pin", "kb_link", "kb_entity_put", "kb_note", "kb_artifact_put"]),
    ("Keep it healthy", "Checks and upkeep.", ["kb_check", "kb_ontology", "kb_consolidate", "kb_bench", "kb_status", "kb_reindex"]),
    ("Draw", "Choose a figure and render it.", ["kb_visual_pick", "kb_view_set", "kb_diagram", "kb_icons"]),
    ("Write for others", "Checks for text and titles.", ["kb_comms_check", "kb_title_check", "kb_artifacts"]),
    ("Rules and names", "The charter and the house profile.", ["kb_charter_rule", "kb_charter_check", "kb_charter_sync", "kb_house"]),
]


def tools() -> dict:
    tree, out = ast.parse((ROOT / "server/kb.py").read_text(encoding="utf-8")), {}
    for f in ast.walk(tree):
        if isinstance(f, ast.FunctionDef) and f.name.startswith("kb_"):
            pos, d = f.args.args, f.args.defaults
            sig = [a.arg + (f"={ast.unparse(d[i - len(pos) + len(d)])}" if i >= len(pos) - len(d) else "") for i, a in enumerate(pos)]
            out[f.name] = (", ".join(sig), re.sub(r"\s+", " ", ast.get_docstring(f) or "").strip())
    return out


def main():
    have, listed = tools(), [t for _, _, ts in GROUPS for t in ts]
    assert set(have) == set(listed), sorted(set(have) ^ set(listed))
    md = ["**English** | [Português](pt/tools.md)", "", "# Tools reference", "", f"The server has {len(have)} tools. This page is written by `scripts/build_docs.py` from the descriptions in `server/kb.py`; do not edit it by hand.", "",
          "An argument with `=` is optional and shows its default."]
    for title, about, ts in GROUPS:
        md += ["", f"## {title}", "", about]
        for t in ts:
            md += ["", f"### `{t}({have[t][0]})`", "", have[t][1]]
    (ROOT / "docs/tools.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    cat = ["---", "title: Skills that ship with SOPA", "updated: 2025-10-17", "---", "# Skills that ship with SOPA"]
    n = 0
    for f in sorted((ROOT / "skills").glob("*/SKILL.md")):
        front = re.match(r"---\n(.*?)\n---", f.read_text(encoding="utf-8"), re.S).group(1)
        desc = re.search(r"(?m)^description:\s*(.+)$", front).group(1).strip().strip('"').replace('\\"', '"')
        cat += ["", f"## {f.parent.name}", "", desc]
        n += 1
    (ROOT / "server/corpus/skills-catalog.md").write_text("\n".join(cat) + "\n", encoding="utf-8")
    print(f"docs/tools.md: {len(have)} tools; skills-catalog.md: {n} skills")


if __name__ == "__main__":
    main()
