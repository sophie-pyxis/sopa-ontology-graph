"""The naming standard for tracker titles: one grammar for epics and cards, with the vocabulary of the house profile (naming.*).

Epic        PLATFORM / <Stream> / <Theme>
Card        [TAG] <Subject> — <Step>[: <detail>][ (<qualifier>)]      a card of the initiative (it carries the initiative's label)
            <Subject> — <Step>[: <detail>][ (<qualifier>)]            every other card
Initiative  keeps its own name (not checked)

check(title, kind="card", labels=()) -> list of (rule, message); empty list = the title follows the standard.
suggest(title) -> the title with the mechanical fixes applied (dash, arrows, measure subject, capital after the dash).
"""
from __future__ import annotations

import re

import house

N = house.get("naming", {})
STREAMS = N.get("streams", [])
SOURCES = house.source_names()
SUBSTREAMS = N.get("substreams", {})        # "<Source> <work stream>", lower case
THEMES = N.get("themes", [])
STEPS = N.get("steps", [])                  # the steps of a source, in order; a source card starts its step with one of them
MEASURES = N.get("measure_types", [])
PEOPLE = house.first_names()                # never in a title: the owner is the assignee field, and a title outlives a change of hands
PLATFORM, SEP = house.get("platform.name"), N.get("epic_separator", " / ")
TAG, LABEL = house.get("initiative.tag"), house.get("initiative.label")
MEASURE_SUBJECT = "Measures"
DASH = " \u2014 "
EPIC_SHAPE = f"{PLATFORM}{SEP}<Stream>{SEP}<Theme>"
_EPIC = re.compile("^" + re.escape(PLATFORM + SEP) + r"(.+?)" + re.escape(SEP) + r"(.+)$")


def _subject_ok(sub: str) -> bool:
    for part in _split_sources(sub):
        if part in SOURCES or part in THEMES:
            continue
        if any(part == f"{head} {tail}" for head, tails in SUBSTREAMS.items() for tail in tails):
            continue
        return False
    return True


def _split_sources(sub: str) -> list[str]:
    """'Berth Planner + Shipper CRM' -> ['Berth Planner', 'Shipper CRM'] (the join is ' + ', with spaces)."""
    return [p.strip() for p in sub.split(" + ")]


def check(title: str, kind: str = "card", labels=()) -> list[tuple[str, str]]:
    t, out = title or "", []
    if kind == "initiative":
        return out
    if t != t.strip() or "  " in t:
        out.append(("spaces", "no leading, trailing or double spaces"))
    if t.endswith("."):
        out.append(("full-stop", "no full stop at the end"))
    if "\u2192" in t or "\u2794" in t or "=>" in t:
        out.append(("arrow", 'write arrows as "->"'))
    if "&amp;" in t or " & " in t:
        out.append(("ampersand", 'write "and", not "&"'))
    if kind == "epic":
        m = _EPIC.match(t)
        if not m:
            out.append(("epic-shape", f"epic = {EPIC_SHAPE}"))
        elif m.group(1) not in STREAMS:
            out.append(("epic-stream", f'stream "{m.group(1)}" is not in the list: {", ".join(STREAMS)}'))
        return out
    tagged = bool(TAG) and t.startswith(TAG + " ")
    body = t[len(TAG) + 1:] if tagged else t
    if labels and tagged != (LABEL in labels):
        out.append(("tag", f"{TAG} goes on every card labelled {LABEL}, and only on those"))
    if body.count(DASH) != 1:
        out.append(("card-shape", "card = <Subject> \u2014 <Step>: exactly one em dash with a space on each side"))
        return out
    sub, step = body.split(DASH)
    if not _subject_ok(sub):
        out.append(("subject", f'subject "{sub}" is not a listed source or theme (sources joined by " + ")'))
    if step[:1].islower():
        out.append(("capital", "the step starts with a capital letter"))
    if len(t) > 125:
        out.append(("length", f"{len(t)} characters: keep a title under 125, the rest goes in the description"))
    if sub != "Access":
        who = [p for p in PEOPLE if re.search(rf"(?<![A-Za-z]){p}(?![a-z])", step)]
        if who:
            out.append(("person", f"no people in a title ({', '.join(who)}): the owner is the assignee, the reviewer goes in the description"))
    if sub == MEASURE_SUBJECT:
        if not any(step.startswith(k + ":") for k in MEASURES):
            out.append(("measure", f"measure card = {MEASURE_SUBJECT} \u2014 <Type>: <what>, type in {', '.join(MEASURES)}"))
    elif tagged and all(p in SOURCES for p in _split_sources(sub)):
        if not any(step == h or step.startswith(h + ":") or step.startswith(h + " (") for h in STEPS):
            out.append(("step", "a source card starts with a listed step: " + " | ".join(STEPS)))
    return out


def suggest(title: str) -> str:
    """Mechanical fixes only; wording changes stay with a person."""
    t = re.sub(r"\s+", " ", (title or "").strip()).rstrip(".")
    t = t.replace("\u2192", "->").replace("&amp;", "and").replace(" & ", " and ")
    t = re.sub(r" (?:-|\u2013|--) ", DASH, t, count=1) if DASH not in t else t
    kinds = "|".join(map(re.escape, MEASURES)) or "(?!x)x"
    m = re.match(rf"^({re.escape(TAG)} )?({kinds}) (?:measures?|KPI){DASH}(.+)$", t)
    if m:
        t = f"{m.group(1) or ''}{MEASURE_SUBJECT}{DASH}{m.group(2)}: {m.group(3)[:1].lower() + m.group(3)[1:]}"
    if DASH in t:
        a, b = t.split(DASH, 1)
        t = a + DASH + b[:1].upper() + b[1:]
    return t


def kind_of(issuetype: str) -> str:
    s = (issuetype or "").lower()
    return "epic" if s.startswith("epic") else "initiative" if s.startswith("inic") or s.startswith("initi") else "card"
