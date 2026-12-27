#!/usr/bin/env python3
"""Build the page for the project manager, "weekly report and quick guide", from data.json.

    python3 build_weekly.py data.json out.html [--report new_report.json] [--jira open_cards.json] [--as-of YYYY-MM-DD]
                            [--updated "17 Oct 08:00"] [--state preview|draft|confirmed|sent]

--report : this week's report (same shape as data["report"]). A report for a new week pushes the current one to the top of
           data["history"]; the same week replaces it. data.json is rewritten with the result.
--jira   : a tracker search saved to a file (open cards with the initiative's label, with status and assignee):
           refreshes the numbers, the progress per source and the open cards per person.
The report is a set of short blocks, so that a block or one line can be pasted as it is.
Schema: README.md beside this file. Names come from the house profile."""
import argparse
import datetime as dt
import json
import os
import re

from common import E, HERE, NOBODY, WD, dump, house, is_card, is_prog, issues_of, long_day, person_key, person_name, plural, steps, untag
import diagram as D
import diagram_catalog as CAT

OTHER = "Architecture and leadership"
WORDS = (180, 300)            # the length of the whole block: short enough to be read, long enough to stand alone
GROUPS = [("decides", "Decide or approve"), ("builds", "Build"), ("supports", "Support and check")]
KINDS = ["decision", "source", "bronze", "silver", "gold", "consumer"]
STEP_ABOUT = ["how the data will come in and what it means", "access and a first connection", "the exact copy, with every change", "tidy, checked, personal data protected", "ready for the business", "the business uses it and agrees"]
CHIP = {"on track": "ok", "at risk": "risk", "off track": "off"}

T = lambda x: x.get("text", "") if isinstance(x, dict) else str(x)
S = lambda x: x.get("src", "") if isinstance(x, dict) else ""


def _ln(text, src="", label=""):
    """One line of the card: clicking it copies that line alone. The origin note is shown on demand and never copied."""
    plain = (label + ": " if label else "") + text
    return (f'<span class="ln" tabindex="0" role="button" data-line="{E(plain)}">' + (f"<strong>{E(label)}:</strong> " if label else "") + f"{E(text)}</span>"
            + (f'<small class="src">{E(src)}</small>' if src else ""))


def _blocks(r):
    """(heading, inner html, plain text) for each block, in reading order."""
    ul = lambda rows: "<ul>" + "".join(f"<li>{x}</li>" for x in rows) + "</ul>"
    status = r.get("status", "On track")
    B = [("In one sentence", f'<dl class="ag"><dt>Initiative</dt><dd>{E(house.get("platform.name"))}</dd><dt>Summary</dt><dd>' + _ln(T(r["glance"]), S(r["glance"])) + f'</dd><dt>Status</dt><dd>{_ln(status)}</dd>'
          f'<dt>Opening</dt><dd>{_ln(r["target"])}</dd></dl>', f'In one sentence: {T(r["glance"])}\nStatus: {status}\nOpening: {r["target"]}'),
         ("Look at first", ul([_ln(T(r["attention"]), S(r["attention"]))]), f'• {T(r["attention"])}')]
    if r.get("coming"):
        B.append(("Dates ahead", ul([_ln(c["what"], "", c["when"]) for c in r["coming"]]), "\n".join(f'• {c["when"]}: {c["what"]}' for c in r["coming"])))
    B.append(("Done this week", ul([_ln(T(x), S(x)) for x in r["this_week"]]), "\n".join(f"• {T(x)}" for x in r["this_week"])))
    w = r.get("watch", [])
    B.append(("Risks", ul([_ln(x["text"], x.get("src", ""), x["label"]) for x in w]) if w else "<ul><li>None this week</li></ul>", "\n".join(f'• {x["label"]}: {x["text"]}' for x in w) or "• None this week"))
    B.append(("Next week", ul([_ln(T(x), S(x)) for x in r["ahead"]]), "\n".join(f"• {T(x)}" for x in r["ahead"])))
    if r.get("targets"):
        B.append(("Opening date and steps to it", ul([_ln(t["what"], "", t["when"]) for t in r["targets"]]), "\n".join(f'• {t["when"]}: {t["what"]}' for t in r["targets"])))
    elif r.get("target_date"):
        B.append(("Opening date", ul([_ln(r["target_date"])]), r["target_date"]))
    return B


def report_text(r):
    """Plain text of the whole block, for "Copy everything" and for the message to the project manager."""
    return f'{house.get("platform.name")} · {r.get("status", "On track")}\n\n' + "\n\n".join(f"{h.upper()}\n{t}" for h, _, t in _blocks(r))


def report_html(r, rid=""):
    """The weekly block as a card of blocks. Every block and every line can be copied on its own."""
    name, status = E(house.get("platform.name")), E(r.get("status", "On track"))
    chip = CHIP.get(r.get("status", "").lower(), "ok")
    has_src = any(S(x) for x in [r["glance"], r["attention"], *r["this_week"], *r.get("watch", []), *r["ahead"]])
    ident = f' id="{rid}"' if rid else ""
    o = [f'<div class="rep"{ident} data-all="{E(report_text(r))}" data-head="{name} · {status}">'
         f'<div class="top"><span class="nm">{name}</span><span class="chip {chip}">{status}</span><span class="kd">{E(r.get("kind", "Delivery"))}</span>'
         f'<span>Week of {E(r.get("week_label", r.get("week_of", "")))}</span></div>'
         '<div class="tools"><button type="button" class="cp" data-cp="all">Copy everything</button>'
         + ('<button type="button" class="tg" data-cp="src" aria-pressed="false">Where each line comes from</button>' if has_src else "")
         + '<small class="hint">Click a line to copy only that line.</small><small class="msg" role="status"></small></div>']
    for h, inner, text in _blocks(r):
        o.append(f'<div class="blk" data-text="{E(text)}"><div class="bh"><h3>{E(h)}</h3><button type="button" class="cp" data-cp="blk" aria-label="Copy the block {E(h)}">Copy</button></div><div class="bb">{inner}</div></div>')
    return "".join(o) + "</div>"


def words(r):
    return len(report_text(r).split())


def tracker_numbers(path, d):
    """Counts from the saved search: by status, by owner and by source."""
    names, cards = house.source_names(), []
    for i in issues_of(path):
        if not is_card(i):
            continue
        sub = untag(i["fields"]["summary"]).partition(" \u2014 ")[0]
        who = person_name(person_key((i["fields"].get("assignee") or {}).get("displayName")))
        cards.append({"src": next((s for s in names if sub.startswith(s)), OTHER), "who": who, "prog": is_prog(i)})
    jr = d.setdefault("jira", {})
    moving = sum(c["prog"] for c in cards)
    jr.update({"cards": len(cards), "in_progress": moving, "to_do": len(cards) - moving, "no_owner": sum(c["who"] == NOBODY for c in cards)})
    own = {}
    for c in cards:
        own[c["who"]] = own.get(c["who"], 0) + 1
    jr["owners"] = dict(sorted(own.items(), key=lambda kv: -kv[1]))
    jr["per_source"] = {s: {"total": sum(c["src"] == s for c in cards), "in_progress": sum(c["src"] == s and c["prog"] for c in cards)} for s in names + [OTHER]}
    for p in d.get("people", []):
        p["cards"] = own.get(p["name"].split(" ")[0], 0) if p.get("tracker") else p.get("cards", "")
    return d


def roll(d, new):
    cur = d.get("report")
    if cur and cur.get("week_of") != new.get("week_of"):
        d.setdefault("history", []).insert(0, cur)
    d["report"] = new
    return d


def build(d):
    today = dt.date.fromisoformat(d["as_of"])
    r, jr = d["report"], d.get("jira", {})
    names, st = house.source_names(), steps()
    platform, init, tracker = house.get("platform.name"), house.get("initiative.name"), house.get("tracker.system")
    F = {}
    fig = lambda fid, spec, take, modes="ait": F.__setitem__(fid, D.figure_block(spec, fid, E(d.get("takeaways", {}).get(fid, take)), CAT.why(spec), modes))
    done = d.get("sources_done", {})
    d.setdefault("jira", {})["done"] = sum(done.values())     # finished steps are counted from the sources, never typed by hand
    n_open, n_prog, n_done = jr.get("cards", 0), jr.get("in_progress", 0), sum(done.values())
    fig("kpis", {"type": "kpis", "title": f"The {init} in numbers: {plural(n_open, 'open card')}, {n_prog} in progress", "perRow": 4, "items": [
        {"label": "Open cards", "value": n_open, "note": "the steps still to do"}, {"label": "In progress", "value": n_prog, "note": "being done now"},
        {"label": "Without an owner", "value": jr.get("no_owner", 0), "note": jr.get("no_owner_note", "named when their step comes up")}, {"label": "Sources", "value": len(names), "note": "one epic per source"}],
        "represents": f"the {tracker} numbers of the {init} on the day of the update"}, f"On the sources, {plural(n_done, 'card is', 'cards are')} closed. Of the open cards, {n_prog} are in progress and {n_open - n_prog} have not started.")
    uses = d.get("uses", [])[:4]
    fig("platform", {"title": f"{platform} in one picture: {plural(len(names), 'system')} in, 3 shelves, {plural(len(uses), 'use')}", "subtitle": "From left to right: where the data comes from, how it is put in order and how it is used", "layout": "flow",
        "nodes": [{"id": "src", "label": f"{len(names)} systems of {house.get('company.short') or house.get('company.name')}", "sub": ", ".join(names), "kind": "source", "col": 0},
                  {"id": "b", "label": "Exact copy", "sub": "the data as it came (bronze)", "kind": "bronze", "col": 1}, {"id": "s", "label": "Tidy data", "sub": "standard form, personal data protected (silver)", "kind": "silver", "col": 2},
                  {"id": "g", "label": "Ready data", "sub": "by business subject (gold)", "kind": "gold", "col": 3}]
        + [{"id": f"u{n}", "label": u["name"], "sub": u.get("short", ""), "kind": "consumer", "col": 4, "row": n} for n, u in enumerate(uses)],
        "edges": [{"from": "src", "to": "b", "label": d.get("cadence", "every day")}, {"from": "b", "to": "s"}, {"from": "s", "to": "g"}] + [{"from": "g", "to": f"u{n}"} for n in range(len(uses))],
        "represents": f"the path of the data inside {platform}, from the source system to its use"}, "When somebody says bronze, silver or gold, they say at which point of this path the data is.")
    ms = sorted(d.get("milestones", []), key=lambda m: m["date"])
    ahead = [m for m in ms if m["date"] >= d["as_of"]]
    fig("milestones", {"type": "timeline", "title": f"{plural(len(ahead), 'date')} still ahead, up to {long_day(ms[-1]['date'])}" if ms else "Milestones", "subtitle": "The dates of the delivery plan", "lanes": [{"id": "m", "label": "Milestones"}],
        "items": [{"id": f"m{n}", "lane": "m", "label": m["label"], "start": m["date"], "milestone": True, "kind": "decision"} for n, m in enumerate(ms)],
        "start": min([d["as_of"]] + [m["date"] for m in ms]), "end": (dt.date.fromisoformat(ms[-1]["date"]) + dt.timedelta(days=10)).isoformat() if ms else d["as_of"], "today": d["as_of"],
        "represents": f"the milestones of the {init}"}, "The next date is the one that matters: everything before it serves to reach it.")
    about = d.get("steps_about", {})
    fig("steps", {"type": "chevrons", "title": f"The path of every source: {len(st)} steps, always in the same order", "steps": [
        {"label": f"{n + 1} · {s}", "sub": about.get(s) or (STEP_ABOUT[n] if len(st) == len(STEP_ABOUT) else ""), "kind": KINDS[min(n, len(KINDS) - 1)]} for n, s in enumerate(st)],
        "represents": f"the {len(st)} steps every source of the {init} takes"}, "The source goes first, by itself; what uses its data comes after.")
    ps = jr.get("per_source", {})
    moving = [s for s in names if ps.get(s, {}).get("in_progress")]
    still = [s for s in names if s not in moving and ps.get(s, {}).get("total")]
    fig("sources", {"type": "progress", "title": f"Where each source stands: {len(moving)} of {len(names)} with a card in progress", "subtitle": "Each bar: cards done, in progress and to do",
        "items": [{"id": s, "label": s, "done": done.get(s, 0), "doing": ps.get(s, {}).get("in_progress", 0), "total": max(1, ps.get(s, {}).get("total", 0) + done.get(s, 0)), "rag": "g" if s in moving or not ps.get(s, {}).get("total") else "a"} for s in names],
        "represents": f"the cards of each source in {tracker}: done, in progress and to do"}, (f"Nothing is in progress on {', '.join(still)} at the moment." if still else "Every source with open cards has one in progress."))
    rm = d.get("roles_matrix", {})
    F["roles"] = ""
    if rm:
        fig("roles", {"type": "matrix", "title": f'Who does what for each source: {len(rm["rows"])} sources, {len(rm["cols"])} roles', "subtitle": "What was agreed for each source, from the design to acceptance",
            "rows": rm["rows"], "cols": rm["cols"], "cells": rm["cells"], "values": rm["values"], "represents": "the part of each person or team in each source"},
            "Read along a line to know whom to ask about a source.")
    pp, eps = d.get("people", []), d.get("epics", [])
    root = d.get("initiative_key", house.get("initiative.label"))
    fig("tree", {"type": "tree", "title": f"{tracker} for the {init}: 1 initiative, {plural(len(eps), 'epic')}, {plural(n_open, 'open card')}", "nodes": [{"id": "i", "label": root, "sub": init, "kind": "decision"}]
        + [{"id": e["k"], "label": e["k"], "sub": f'{e["n"]} · {plural(ps.get(e["n"], {}).get("total", e.get("cards", 0)), "open card")}', "kind": "process", "parent": "i"} for e in eps],
        "represents": f"how the {init} is organised in {tracker}"}, "One epic per source, plus one for the architecture and its leadership." if any(e["n"] not in names for e in eps) else "One epic per source.")
    due = WD[house.get("weekly.weekday", 1)]
    state = {"preview": f'<div class="note"><strong>Preview.</strong> This is the picture on {long_day(today)}. The report of the week closes on {due} and replaces this text.</div>',
             "draft": f'<div class="note"><strong>Automatic draft.</strong> The {E(house.get("owner.role", "owner"))} checks it before it is sent.</div>'}.get(d.get("state", ""), "")
    hist = "".join(f'<details><summary>Sent on {E(h.get("sent", h.get("week_label", "")))} · {E(h.get("status", ""))}' + (f' · {E(h["origin"])}' if h.get("origin") else "") + f'</summary>{report_html(h)}</details>'
                   for h in d.get("history", [])) or "<p>There is no earlier report yet.</p>"
    sw = d.get("status_why", {})
    num = lambda t: t.replace("{cards}", str(n_open)).replace("{in_progress}", str(n_prog)).replace("{done}", str(n_done))
    status_why = (f'<div class="yes"><span class="chip {CHIP.get(r.get("status", "").lower(), "ok")}">{E(r.get("status", "On track"))}</span><strong>{E(sw.get("answer", ""))}</strong></div><div class="two"><div class="cd"><h3>Why</h3><ul>'
                  + "".join(f"<li>{E(num(x))}</li>" for x in sw.get("why", [])) + '</ul></div><div class="cd"><h3>What would turn it to At risk</h3><ul>'
                  + "".join(f"<li>{E(x)}</li>" for x in sw.get("turns_at_risk", [])) + f'</ul></div></div><p class="why">{E(sw.get("who", ""))}</p>')
    with_you = "".join(f'<div class="cd todo"><span class="st st-{re.sub("[^a-z]", "", v.get("state", "").lower())}">{E(v.get("state", ""))}</span><h3>{E(v["what"])}</h3><p>{E(v["detail"])}</p><small>{E(v.get("from", ""))}</small></div>'
                       for v in d.get("with_you", [])) or "<p>Nothing is with you this week.</p>"
    btns = lambda rows, k: "".join(f'<button type="button" aria-pressed="false">{E(x[k])}</button>' for x in rows)
    js = lambda rows: json.dumps(rows, ensure_ascii=False).replace("</", "<\\/")
    ex = d.get("title_example", {})
    rows_of = lambda g: [p for p in pp if p.get("group") == g]
    people = "".join(f'<tr class="grp"><th colspan="5">{E(lab)} · {len(rows_of(g))}</th></tr>'
                     + "".join(f'<tr><td><strong>{E(p["name"])}</strong></td><td>{E(p["role"])}</td><td>{E(p.get("looks_after", ""))}</td><td>{E(p.get("now", ""))}</td><td>{E(p.get("cards", ""))}</td></tr>' for p in rows_of(g)) for g, lab in GROUPS)
    rep = {"DATE_LONG": E(f"{long_day(today)} {today.year}"), "UPDATED": E(d.get("updated", "")), "STATE": state, "WEEKDAY": due,
           "REPORT": report_html(r, "report-card"), "REPORT_PLAIN": E(r.get("plain", "")), "STATUS_WHY": status_why, "WITH_YOU": with_you, "N_HIST": str(len(d.get("history", []))),
           "ASK_BTNS": btns(d.get("questions", []), "q"), "ASK_JSON": js(d.get("questions", [])), "SRC_BTNS": btns(d.get("sources", []), "name"), "GLO_BTNS": btns(d.get("glossary", []), "term"),
           "USES": "".join(f'<div class="cd"><h3>{E(u["name"])}</h3><p>{E(u["what"])}</p><small>{E(u["sources"])}</small></div>' for u in d.get("uses", [])),
           "ABOUT": E(d.get("about") or house.get("initiative.about")), "N_STEPS": str(len(st)), "N_SOURCES": str(len(names)), "PEOPLE": people,
           "EX_SOURCE": E(ex.get("source") or (names or ["Source"])[0]), "EX_STEP": E(ex.get("step") or (st or ["Step"])[0]), "EX_DETAIL": E(ex.get("detail", "first full load")),
           "TRACKER_CHANGES": "".join(f"<li>{E(x)}</li>" for x in d.get("tracker_changes", [])) or "<li>No change this week.</li>", "HISTORY": hist,
           "SRC_JSON": js(d.get("sources", [])), "GLO_JSON": js(d.get("glossary", [])), "SOPAV_CSS": D._BOARD_CSS + D._ANIM_CSS, "SOPAV_JS": D._SOPAV_JS}
    with open(os.path.join(HERE, "weekly_template.html"), encoding="utf-8") as f:
        h = house.fill(f.read())
    left = re.findall(r"\[\[[a-z_.0-9]+\]\]", h)
    assert not left, f"names the house profile does not have: {left}"
    for k, v in {**rep, **{"FIG:" + k: v for k, v in F.items()}}.items():
        h = h.replace("{{" + k + "}}", v)
    left = re.findall(r"\{\{[A-Za-z_:0-9]+\}\}", h)
    assert not left, left
    return h


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("data")
    ap.add_argument("out")
    for a in ("report", "jira", "as-of", "updated"):
        ap.add_argument("--" + a)
    ap.add_argument("--state", choices=["preview", "draft", "confirmed", "sent"])
    A = ap.parse_args()
    with open(A.data, encoding="utf-8") as f:
        d = json.load(f)
    if A.as_of:
        d["as_of"] = A.as_of
    if A.updated:
        d["updated"] = A.updated
    if A.report:
        with open(A.report, encoding="utf-8") as f:
            d = roll(d, json.load(f))
        d["state"] = A.state or "draft"
    elif A.state:
        d["state"] = A.state
    if A.jira:
        d = tracker_numbers(A.jira, d)
    n = words(d["report"])
    assert WORDS[0] <= n <= WORDS[1], f"the report has {n} words: keep the whole block between {WORDS[0]} and {WORDS[1]}"
    out = build(d)
    dump(d, A.data)
    import oxkit  # noqa: E402  the week on one screen, under the report block
    out = oxkit.apply_weekly(out, d)
    import pgskin  # noqa: E402  icons, colour by meaning and one family of cards; no text changes
    out = pgskin.skin(out, "weekly")
    with open(A.out, "w", encoding="utf-8") as f:
        f.write(out)
    print(f"weekly: {len(out) // 1024} KB, report {n} words, {plural(len(d.get('history', [])), 'earlier report')} -> {A.out}")
