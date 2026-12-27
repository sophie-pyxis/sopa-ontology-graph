#!/usr/bin/env python3
"""Check that a design page is complete (reference/design-page.md).

    python3 check_design.py design.md [--json]

Errors must be fixed; warnings need a human look. Exit code 1 when there is an error. Standard library only."""
import json
import re
import sys
from datetime import date
from pathlib import Path

SECTIONS = ["Purpose", "Scope", "Context", "Design", "Data handling", "Alternatives", "Risks", "Rollout", "Open questions", "Changelog"]
FIELDS = ["title", "status", "owner", "version", "updated"]
STATUS = {"draft", "review", "accepted", "retired"}
VAGUE = re.compile(r"\b(TBD|TBC|asap|soon|etc\.?|and so on|as appropriate|handled securely)\b", re.I)
PLACEHOLDER = re.compile(r"\{\{.*?\}\}|<[a-z][a-z _-]*>|\?\?\?")


def split_front(text):
    m = re.match(r"\A---\n(.*?)\n---\n?", text, re.S)
    if not m:
        return None, text
    pairs = (line.split(":", 1) for line in m.group(1).splitlines() if ":" in line)
    return {k.strip(): v.strip().strip("\"'") for k, v in pairs}, text[m.end():]


def sections_of(body):
    """[(title, text)] for every level-2 heading; a leading number is dropped. Headings inside code fences do not count."""
    plain = re.sub(r"(?ms)^```.*?^```", lambda m: "\n" * m.group(0).count("\n"), body)
    heads = list(re.finditer(r"(?m)^##[ \t]+(?:\d+[.)][ \t]*)?(.+?)[ \t]*$", plain))
    return [(h.group(1), plain[h.end(): heads[i + 1].start() if i + 1 < len(heads) else len(plain)].strip()) for i, h in enumerate(heads)]


def is_day(s):
    try:
        return bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", s or "")) and bool(date.fromisoformat(s))
    except ValueError:
        return False


def check(text):
    errors, warnings = [], []
    front, body = split_front(text.replace("\r\n", "\n"))
    if front is None:
        errors.append("no front matter: start the file with --- and the fields " + ", ".join(FIELDS))
        front = {}
    else:
        errors += [f"front matter: {f} is missing" for f in FIELDS if not front.get(f)]
    if front.get("status") and front["status"] not in STATUS:
        errors.append(f"status is \"{front['status']}\": use one of " + ", ".join(sorted(STATUS)))
    if front.get("version") and not re.fullmatch(r"[1-9]\d*", front["version"]):
        errors.append(f"version is \"{front['version']}\": use a whole number, 1 or more")
    if front.get("updated") and not is_day(front["updated"]):
        errors.append(f"updated is \"{front['updated']}\": use YYYY-MM-DD")

    found = sections_of(body)
    by = {t.lower(): x for t, x in found}
    for s in SECTIONS:
        if s.lower() not in by:
            errors.append(f"section missing: {s}")
        elif not by[s.lower()]:
            errors.append(f"section empty: {s} (write \"None\" and why, if there is nothing to say)")
    order = [t.lower() for t, _ in found if t.lower() in {s.lower() for s in SECTIONS}]
    if order != sorted(order, key=[s.lower() for s in SECTIONS].index):
        warnings.append("the sections are not in the usual order: " + ", ".join(SECTIONS))

    log = re.findall(r"(?m)^[-*][ \t]+v(\d+)[ \t]*\((\d{4}-\d{2}-\d{2})\)", by.get("changelog", ""))
    if by.get("changelog"):
        if not log:
            errors.append("changelog: no line like \"- v1 (2025-10-14): what changed\"")
        elif front.get("version") and log[0][0] != front["version"]:
            errors.append(f"changelog: its first line is v{log[0][0]}, the page is version {front['version']}")
        elif front.get("updated") and log[0][1] != front["updated"]:
            warnings.append(f"changelog: v{log[0][0]} is dated {log[0][1]}, the page says updated {front['updated']}")
    if by.get("alternatives") and len(by["alternatives"]) < 40:
        warnings.append("Alternatives is very short: name at least one option that lost, and why")
    for q in re.findall(r"(?m)^[-*][ \t]+(.+)$", by.get("open questions", "")):
        if not re.match(r"none\b", q, re.I) and not re.search(r"\d{4}-\d{2}-\d{2}", q):
            warnings.append(f"open question without a date: {q[:70]}")
    for line in re.findall(r"(?mi)^(?:[-*][ \t]+)?exception:.*$", body):
        if not re.search(r"\d{4}-\d{2}-\d{2}", line):
            errors.append(f"exception without an end date: {line.strip()[:70]}")
    prose = " ".join(x for _, x in found)
    for rx, what in ((PLACEHOLDER, "placeholder left in the text"), (VAGUE, "vague wording")):
        hits = sorted({m.group(0) for m in rx.finditer(prose)})
        if hits:
            warnings.append(f"{what}: " + ", ".join(hits[:6]))
    return {"errors": errors, "warnings": warnings}


def main():
    args = [a for a in sys.argv[1:] if a != "--json"]
    if len(args) != 1:
        print(__doc__)
        return 2
    rep = check(Path(args[0]).read_text(encoding="utf-8"))
    if "--json" in sys.argv:
        print(json.dumps(rep, ensure_ascii=False))
    else:
        for kind in ("errors", "warnings"):
            for x in rep[kind]:
                print(f"{kind[:-1]}: {x}")
        print("complete" if not rep["errors"] else f"{len(rep['errors'])} error(s)")
    return 1 if rep["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
