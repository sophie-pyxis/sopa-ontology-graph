#!/usr/bin/env python3
"""Checks a decision record against its level, or suggests a level. Standard library only; reads one file, writes nothing.

    python3 decision_check.py record.md [--level 3] [--personal-data] [--rules rules.json] [--json]
    python3 decision_check.py --suggest --scope platform [--hard-to-undo] [--cost] [--security] [--personal-data]
    python3 decision_check.py --selftest

Exit code: 0 nothing required is missing, 1 something is, 2 the call is wrong.
It reads structure, not quality: a complete record can still be a poor decision."""
import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

SCOPES = ["component", "system", "platform", "business-area", "organisation"]
# approvers: every role must be named; needs: a filled field or a section with that name
RULES = {
    "1": {"name": "Operational", "approvers": ["Tech Lead"], "needs": []},
    "2": {"name": "Component", "approvers": ["Tech Lead"], "needs": []},
    "3": {"name": "Platform", "approvers": ["Architect"], "needs": ["comments", "cost", "security"]},
    "4": {"name": "Strategic", "approvers": ["Architect", "Business Owner"], "needs": ["comments", "cost", "security", "data"]},
    "5": {"name": "Principle", "approvers": ["Architect", "Business Owner", "Legal"],
          "needs": ["comments", "cost", "security", "data", "review"]},
}
SECTIONS = {
    "context": r"context|why|contexto|por que",
    "decision": r"decision|decisao",
    "options": r"(options|alternatives)( considered)?|what else was considered|(opcoes|alternativas)( consideradas)?",
    "consequences": r"consequences|consequencias",
}
NEEDS = {
    "comments": ("a request for comments", r"rfc|request for comments|solicitacao de comentarios"),
    "cost": ("a cost estimate", r"(total )?cost( estimate| of ownership)?|tco|custo( total)?|estimativa de custo"),
    "security": ("what it opens to attack", r"security( review)?|attack surface|seguranca|superficie de ataque"),
    "data": ("a personal-data analysis", r"personal data|data protection|dpia|gdpr|lgpd|dados pessoais|protecao de dados"),
    "review": ("a review date", r"(next )?review( date)?|(proxima )?revisao|data de revisao"),
}
# advice: words that hide a decision, reasons a business reader knows, and personal data in a text that is kept for ever
HEDGE = re.compile(r"\b(should probably|might want|could consider|would like to|maybe|perhaps|talvez|poderiamos|deveriamos|gostariamos)\b")
BUSINESS = re.compile(r"\b(cost|money|price|budget|revenue|customer|client|user|reader|time|day|week|month|risk|law|legal|audit|outage|night|"
                      r"custo|dinheiro|preco|orcamento|receita|cliente|usuario|leitor|prazo|tempo|dia|semana|mes|risco|lei|auditoria|noite)(s|es)?\b")
DATE = r"\d{4}-\d{2}-\d{2}|\b\d{1,2} (?:de )?\w+ (?:de )?\d{4}\b"
PERSONAL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+|\b\d{3}\.\d{3}\.\d{3}-\d{2}\b")
EMPTY = re.compile(r"^(tbd|to do|todo|pending|pendente|a definir|\?+|-+|n/?a|\[.*\]|<.*>)?\.?$", re.I)


def plain(s: str) -> str:
    s = unicodedata.normalize("NFKD", s)
    return re.sub(r"\s+", " ", "".join(c for c in s if not unicodedata.combining(c))).strip().lower()


def parse(text: str):
    """Fields ("Status: Proposed", also in bold, a list or a table row) and sections (heading -> body, sub-headings included)."""
    text = re.sub(r"(?s)<!--.*?-->", "", text)
    fields, sections, path, fence = {}, {}, [], False  # path: the open headings, outermost first
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            fence = not fence
        h = None if fence else re.match(r"(#{1,6})\s+(.*)", line)
        if h:
            depth, head = len(h.group(1)), re.sub(r"^[\d.\s]+", "", plain(h.group(2))).rstrip(":")
            path = [x for x in path if x[0] < depth]
            for _, parent in path:
                sections[parent].append(f"**{h.group(2)}**")
            sections.setdefault(head, [])
            path.append((depth, head))
            continue
        for _, open_head in path:
            sections[open_head].append(line)
        if fence:
            continue
        bare = re.sub(r"^\s*(?:[-*+]\s+)?", "", line).replace("**", "").replace("__", "")
        f = re.match(r"([^:|]{2,40}):\s*(.*)$", bare) or re.match(r"\|\s*([^|]{2,40}?)\s*\|\s*([^|]*?)\s*\|\s*$", line.replace("**", ""))
        if f:
            fields.setdefault(plain(f.group(1)), f.group(2).strip())
    return fields, {k: "\n".join(v).strip() for k, v in sections.items()}


def filled(s) -> bool:
    return bool(s) and not EMPTY.match(s.strip())


def find(table: dict, pattern: str):
    return next((v for k, v in table.items() if re.fullmatch(pattern, k) and filled(v)), None)


def options(body: str) -> int:
    """Options listed: top-level bullets or numbers, sub-headings (kept as bold lines), or table rows."""
    rows = [r for r in re.findall(r"(?m)^\|.*\|\s*$", body) if not re.fullmatch(r"[|\s:-]+", r)]
    return max(len(re.findall(r"(?m)^(?:[-*+]|\d+[.)])\s+\S", body)), len(re.findall(r"(?m)^\*\*[^*]+\*\*", body)), len(rows) - 1)


def check(text: str, level=None, personal=False, rules=RULES) -> dict:
    fields, sections = parse(text)
    missing, look = [], []
    if level is None:
        m = re.search(r"[1-5]", find(fields, r"level|nivel") or "")
        level = m.group(0) if m else None
    if level is None:
        return {"level": None, "missing": ["level: write 'Level: 1' to 'Level: 5', or pass --level"], "look": []}
    rule = rules[str(level)]
    status = find(fields, r"status|estado")
    if not status:
        missing.append("status: proposed, in review, accepted, replaced or retired")
    if not re.search(DATE, find(fields, r"(decision )?date|data( da decisao)?") or ""):
        missing.append("date: an absolute date, for example 2025-10-17")
    said = plain(find(fields, r"(approvers?|approved by|aprovador(es|a|as)?|aprovado por)( \(.*\))?") or "")
    for role in rule["approvers"]:
        if not re.search(rf"\b{re.escape(plain(role))}\b", said):
            missing.append(f"approver: level {level} needs the role {role}")
    for key, pattern in SECTIONS.items():
        body = find(sections, pattern)
        if not body:
            missing.append(f"section: {key}")
        elif key == "options" and options(body) < 2:
            missing.append("options: name at least two, each with the reason it was not chosen")
        elif key == "consequences" and not re.search(
                r"worse|harder|slower|negative|cost|risk|lose|trade-?off|pior|dific|negativ|custo|risco|perd", plain(body)):
            look.append("consequences: only gains are listed; say what gets worse or which risk is accepted")
    decision = plain(find(sections, SECTIONS["decision"]) or "")
    if h := HEDGE.search(decision):
        look.append(f"decision: '{h.group(0)}' leaves it open; write 'we use X for Y because Z'")
    if decision and not BUSINESS.search(decision + " " + plain(find(sections, SECTIONS["context"]) or "")):
        look.append("reason: only technical; say what changes in cost, time, risk or for a user, or ask whether the decision is needed")
    comments = find(fields, NEEDS["comments"][1]) or find(sections, NEEDS["comments"][1]) or ""
    if comments and re.match(r"propos|in review|request|em revisao|draft|rascunho", plain(status or "")) and not re.search(DATE, comments) \
            and not re.search(r"clos|encerrad", plain(comments)):
        look.append("comments: no closing date; a question without one stays open")
    if PERSONAL.search(text):
        look.append("personal data: an address or an identity number is in the text; records are kept, so take it out before you save")
    needs = list(rule["needs"]) + (["data"] if personal and "data" not in rule["needs"] else [])
    for key in needs:
        label, pattern = NEEDS[key]
        if not (find(fields, pattern) or find(sections, pattern)):
            missing.append(f"{key}: {label}")
    if re.match(r"replaced|superseded|substituid", plain(status or "")) and not re.search(
            r"(replaced|superseded) by|substituid[ao] por", plain(text)):
        missing.append("link: a replaced record names the one that replaced it")
    if not find(sections, r"how we will know|success( measures?| metrics)?|metricas de sucesso|como saberemos"):
        look.append("how we will know: what to look at in six months")
    return {"level": int(level), "name": rule["name"], "approvers": rule["approvers"], "missing": missing, "look": look}


def suggest(scope: str, hard=False, cost=False, personal=False, rules=RULES, security=False) -> dict:
    level, why = SCOPES.index(scope) + 1, [f"scope is {scope}"]
    if hard and level < 5:
        level, why = level + 1, why + ["hard to undo: one level up"]
    if cost and level < 4:
        level, why = 4, why + ["changes a budget or the roadmap: level 4"]
    if personal and scope != "component" and level < 3:
        level, why = 3, why + ["personal data beyond one component: at least level 3"]
    if security and level < 3:
        level, why = 3, why + ["security changes: not for one team alone, at least level 3"]
    rule = rules[str(level)]
    needs = list(rule["needs"]) + (["data"] if personal and "data" not in rule["needs"] else [])
    return {"level": level, "name": rule["name"], "approvers": rule["approvers"], "needs": [NEEDS[k][0] for k in needs], "why": why}


def load_rules(path: str) -> dict:
    rules = json.loads(Path(path).read_text(encoding="utf-8"))
    for n in "12345":
        r = rules.get(n)
        if not isinstance(r, dict) or not r.get("name") or not isinstance(r.get("approvers"), list) or not isinstance(r.get("needs"), list):
            raise ValueError(f"level {n} needs name, approvers and needs")
        if set(r["needs"]) - set(NEEDS):
            raise ValueError(f"level {n}: needs may hold only {', '.join(NEEDS)}")
    return rules


GOOD = """# ADR-0004: Reefer readings arrive as files every 15 minutes
- **Status:** Accepted
- **Level:** 3
- **Date:** 2025-10-08
- **Approvers:** Architect
- **RFC:** RFC-0002, closed
- **Cost:** 40 a month, estimate of 2025-10-06

## Context
The continuous stream needed someone on call at night.
## Decision
We land one file of readings every 15 minutes, because a breach is reported by the hour.
## Options considered
- Keep the stream: rejected, the night work has no owner.
- One file a day: rejected, a breach would be seen too late.
## Consequences
Simpler to run. Worse: a breach shows up to 15 minutes later.
## Security
One new folder, written by one account.
## How we will know
No night call in six months.
"""


def selftest() -> int:
    bad, n = [], 0

    def ok(name, cond):
        nonlocal n
        n += 1
        if not cond:
            bad.append(name)

    has = lambda r, word: any(m.startswith(word) for m in r["missing"])
    ok("complete record passes", check(GOOD)["missing"] == [] and check(GOOD)["look"] == [])
    ok("level 5 asks for more", {"approver", "data", "review"} <= {m.split(":")[0] for m in check(GOOD, 5)["missing"]})
    ok("one option is not enough", has(check(GOOD.replace("- One file a day: rejected, a breach would be seen too late.\n", "")), "options"))
    ok("placeholder is empty", has(check(GOOD.replace("RFC-0002, closed", "TBD")), "comments"))
    ok("none is an answer", check(GOOD.replace("- **Cost:** 40 a month, estimate of 2025-10-06", "- **Cost:** none"))["missing"] == [])
    ok("missing section", has(check(GOOD.replace("## Context", "## Notes")), "section: context"))
    ok("approver by role", has(check(GOOD.replace("Approvers:** Architect", "Approvers:** Tech Lead")), "approver"))
    ok("personal data", has(check(GOOD, personal=True), "data"))
    ok("options as sub-headings", check(GOOD.replace("- Keep the stream: ", "### Keep the stream\n").replace("- One file a day: ", "### One file a day\n"))["missing"] == [])
    ok("only gains", check(GOOD.replace("Worse: a breach shows up to 15 minutes later.", ""))["look"])
    ok("no level", check("# x")["level"] is None)
    ok("replaced needs a link", has(check(GOOD.replace("Accepted", "Replaced")), "link"))
    ok("comment is not content", has(check(GOOD.replace("RFC-0002, closed", "<!-- link -->")), "comments"))
    pt = "Status: Proposto\nNível: 1\nData: 2025-10-08\nAprovador: Tech Lead\n## Contexto\nx1\n## Decisão\nx2\n## Alternativas Consideradas\n- a\n- b\n## Consequências\nrisco aceito\n"
    ok("Portuguese headings", check(pt)["missing"] == [])
    ok("suggest: scope", suggest("component")["level"] == 1 and suggest("organisation", hard=True)["level"] == 5)
    ok("suggest: raises", suggest("system", hard=True)["level"] == 3 and suggest("platform", cost=True)["level"] == 4)
    ok("suggest: personal data", suggest("system", personal=True)["level"] == 3)
    ok("suggest: security", suggest("system", security=True)["level"] == 3)
    looks = lambda r, word: any(x.startswith(word) for x in r["look"])
    ok("a hedge is not a decision", looks(check(GOOD.replace("We land one file", "We should probably land one file")), "decision"))
    ok("only technical", looks(check(GOOD.replace("The continuous stream needed someone on call at night.", "The stream is old.").replace(
        "We land one file of readings every 15 minutes, because a breach is reported by the hour.", "We use files because they are simpler.")), "reason"))
    ok("open comments need a date", looks(check(GOOD.replace("Accepted", "Proposed").replace("RFC-0002, closed", "RFC-0002")), "comments"))
    ok("comments with a date", not looks(check(GOOD.replace("Accepted", "Proposed").replace("RFC-0002, closed", "RFC-0002 until 2025-10-24")), "comments"))
    ok("personal data in the text", looks(check(GOOD.replace("Simpler to run.", "Simpler to run. Ask lena@example.org.")), "personal data"))
    print(f"decision_check: {n - len(bad)} of {n}" + (f"; failed: {', '.join(bad)}" if bad else ""))
    return 1 if bad else 0


def main() -> int:
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("record", nargs="?")
    a.add_argument("--level", choices=list("12345"))
    a.add_argument("--personal-data", action="store_true")
    a.add_argument("--rules")
    a.add_argument("--json", action="store_true")
    a.add_argument("--suggest", action="store_true")
    a.add_argument("--scope", choices=SCOPES)
    a.add_argument("--hard-to-undo", action="store_true")
    a.add_argument("--cost", action="store_true", help="changes a budget or the roadmap")
    a.add_argument("--security", action="store_true", help="changes access, exposure or keys")
    a.add_argument("--selftest", action="store_true")
    o = a.parse_args()
    if o.selftest:
        return selftest()
    if o.suggest and not o.scope:
        a.error("--suggest needs --scope")
    if not o.suggest and not o.record:
        a.error("give a record, or --suggest")
    try:
        rules = load_rules(o.rules) if o.rules else RULES
        r = suggest(o.scope, o.hard_to_undo, o.cost, o.personal_data, rules, o.security) if o.suggest else \
            check(Path(o.record).read_text(encoding="utf-8"), o.level, o.personal_data, rules)
    except (OSError, ValueError) as e:
        print(f"decision_check: {e}", file=sys.stderr)
        return 2
    if o.json:
        print(json.dumps(r, ensure_ascii=False, indent=1))
    elif o.suggest:
        print(f"Level {r['level']} {r['name']}: {'; '.join(r['why'])}\nApproved by: {', '.join(r['approvers'])}")
        print("The record also needs: " + (", ".join(r["needs"]) or "nothing extra"))
    else:
        if r["level"]:
            print(f"Level {r['level']} {r['name']}, approved by: {', '.join(r['approvers'])}")
        for kind, items in (("MISSING", r["missing"]), ("LOOK AT", r["look"])):
            for i in items:
                print(f"{kind}  {i}")
        if not r["missing"]:
            print("Nothing required is missing.")
    return 1 if not o.suggest and r["missing"] else 0


if __name__ == "__main__":
    sys.exit(main())
