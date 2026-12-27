#!/usr/bin/env python3
"""Builds the weekly pack of the leadership review: one page, cumulative, the newest week on top.

    python3 build_leadership.py <folder> [--add week.json] [--outcome outcome.json] [--as-of YYYY-MM-DD] [--updated "17 Oct 08:00"]

<folder> holds the page's own files:
    data.json            the frame, written once: title, dates of the plan, steps, RAG criteria, KPI definitions
    weeks/<date>.json    one file per week, never rewritten once its review is held
    index.html           the page, written by this script only
A new week is ONE new file: --add copies it into weeks/. After the review, --outcome adds what was decided to that week's
file ({"date", "decisions": [...], "actions": [{who, what, by}], "notes": [...]}) and the week becomes the record.
Publish only what changed: the week's file and index.html. The answer comes first; then the same sections in the same order
every week: progress (outcomes delivered, each with its credit; we said, we did), recognition (the same card for everyone),
position, problems (what has not moved, risks as cause -> event -> effect), asks, plans, KPIs. Every exhibit has an action
title, a reading key and a source. Strategy only. Schema: README.md beside this file."""
import argparse
import glob
import json
import os
import re
import shutil

from common import D, E, MO as MONTHS, WD as DAYS, dump, house, plural
from common import steps as house_steps

BAD = ("teams.microsoft.com", "zoom.us/j/", "meet.google.com", "passcode", "password")   # never on a page for leadership
# names of the house
TRACKER = house.get("tracker.system", "the tracker")
ENGINEERING = house.get("review.design", "design review")
RAG = {"green": ("g", "On track"), "amber": ("a", "At risk"), "red": ("r", "Off track")}


def day(s, weekday=True, year=True):
    d = D(s)
    return f"{DAYS[d.weekday()] + ' ' if weekday else ''}{d.day} {MONTHS[d.month - 1]}{' ' + str(d.year) if year else ''}"


def fig(kind, title, key, body, source):
    """Every exhibit: an action title (the takeaway as a sentence), the reading key, the visual, the source."""
    return (f'<figure class="fig anim" data-kind="{kind}"><figcaption><b>{E(title)}</b><span>{E(key)}</span></figcaption>{body}'
            f'<p class="src">Source: {E(source)}</p></figure>')


def timeline(ms, today, source):
    """Timeline: sequence. Items settle in date order, the next date is marked last. Vertical: it uses height, not width."""
    t = D(today)
    nxt = next((m for m in ms if D(m["date"]) >= t), None)
    rows = []
    for i, m in enumerate(ms):
        d = D(m["date"])
        left = (d - t).days
        when = "done" if d < t else ("today" if left == 0 else f"in {plural(left, 'day')}")
        rows.append(f'<li class="{"past" if d < t else ("next" if m is nxt else "")}" data-a style="--i:{i}"><span class="dot" aria-hidden="true"></span><div><b>{E(day(m["date"], False))}</b> <span class="tag">{E(when)}</span>'
                    f'<h4>{E(m["label"])}</h4><p>{E(m.get("note", ""))}</p></div></li>')
    title = f'The next date is {day(nxt["date"], False)}: {nxt["label"].lower()}' if nxt else "Every date of the plan has passed"
    return fig("timeline", title, "Timeline: read from top to bottom. The highlighted point is the next date of the plan.", f'<ol class="tl">{"".join(rows)}</ol>', source)


def pace(w, ms):
    """Bullet bars on one scale: share of the work to the next date against the share of the time used."""
    p = w.get("pace")
    if not p:
        return ""
    start, end, now = D(p["from"]), D(p["to"]), D(w["date"])
    total, used = (end - start).days, max(0, (now - start).days)
    a, b = round(100 * p["done"] / p["of"]), round(100 * used / total)
    rows = (f'<div class="bar"><span class="bl">{E(p["label"])}</span><span class="bt"><i class="work" data-a style="--w:{a}%"></i></span><span class="bv">{p["done"]} of {p["of"]} · {a}%</span></div>'
            f'<div class="bar"><span class="bl">Time used to {E(day(p["to"], False, False))}</span><span class="bt"><i class="time" data-a style="--w:{b}%"></i></span><span class="bv">{used} of {total} days · {b}%</span></div>')
    return fig("bars", p["title"], "Two bars on the same scale, 0 to 100%. The work is ahead of the calendar when the first bar is longer than the second.",
               f'<div class="bars">{rows}</div>', p.get("source", f"{TRACKER} and the architecture designs on record"))


def matrix(steps, w):
    """Grid: one row per source, one column per step. Rows appear in reading order; the status mark comes last."""
    head = "".join(f'<th scope="col"><span>{i + 1}</span>{E(s)}</th>' for i, s in enumerate(steps))
    body = []
    for r, s in enumerate(w["sources"]):
        cells = []
        for i, st in enumerate(steps):
            state = "done" if i < s.get("done", 0) else ("doing" if i < s.get("done", 0) + s.get("doing", 0) else "todo")
            word = {"done": "done", "doing": "in progress", "todo": "to do"}[state]
            cells.append(f'<td class="{state}" title="{E(s["name"])}: {E(st)}, {word}"><span class="sr">{word}</span></td>')
        c, lab = RAG[s.get("rag", "green")]
        body.append(f'<tr data-a style="--i:{r}"><th scope="row">{E(s["name"])}<small>{E(s.get("note", ""))}</small></th>{"".join(cells)}<td class="rg"><span class="rag {c}" title="{lab}"></span><span class="sr">{lab}</span></td></tr>')
    return fig("grid", w.get("sources_title", "Where each source stands"),
               "Grid: one row per source, one column per step of the plan. Filled = done, striped = in progress, empty = to do. The dot at the end is the source's status.",
               f'<div class="scroll"><table class="mx"><thead><tr><th></th>{head}<th scope="col">Status</th></tr></thead><tbody>{"".join(body)}</tbody></table></div>'
               '<p class="key"><span><i class="done"></i>done</span><span><i class="doing"></i>in progress</span><span><i class="todo"></i>to do</span><span><i class="rag g"></i>on track</span><span><i class="rag a"></i>at risk</span><span><i class="rag r"></i>off track</span></p>',
               w.get("sources_source", f'{TRACKER}, {day(w["date"], False)}'))


def risks(w):
    """Quadrant: likelihood across, impact up. Items appear together; the one to watch first is marked. Beside it, each risk as cause -> event -> effect."""
    rs = w.get("risks") or []
    if not rs:
        return ""
    cells = []
    for imp in (3, 2, 1):
        for lik in (1, 2, 3):
            dots = "".join(f'<span class="rd{" top" if r.get("top") else ""}" data-a title="{E(r["label"])}">{n + 1}</span>' for n, r in enumerate(rs) if r.get("l") == lik and r.get("i") == imp)
            cells.append(f'<div class="qc s{lik * imp}">{dots}</div>')
    quad = (f'<div class="quad"><span class="ax y">Impact</span><div class="qg">{"".join(cells)}</div><span class="ax x">Likelihood</span></div>')
    items = "".join(f'<li><b>{E(r["label"])}</b><p><span class="cee">Because</span> {E(r["cause"])}, <span class="cee">there is a risk that</span> {E(r["event"])}, <span class="cee">which would</span> {E(r["effect"])}.</p>'
                    f'<small>Owner: {E(r["owner"])} · Mitigation: {E(r["plan"])} · Review: {E(r["review"])}</small></li>' for r in rs)
    return fig("quadrant", w.get("risks_title", "Risks to watch"), "Quadrant: likelihood grows to the right, impact grows upwards. The numbers match the list. The ringed number is the one to watch first.",
               f'<div class="rk">{quad}<ol class="rl">{items}</ol></div>', w.get("risks_source", f"the {ENGINEERING}s and {TRACKER}; ratings by the data architect"))


def kpis(defs, stages, w):
    """Stepper: which point of the plan switches each KPI on, drawn in plan order; then the scorecard as a table."""
    k = w.get("kpis")
    if not k:
        return ""
    vals = k.get("values", {})
    st = []
    for i, s in enumerate(stages):
        names = ", ".join(d["name"] for d in defs if d["from"] == s["id"])
        st.append(f'<li class="{"here" if s["id"] == k.get("here") else ""}" data-a style="--i:{i}"><span class="dot" aria-hidden="true"></span><div><h4>{E(s["label"])}</h4><p>{E(s["note"])}</p>{f"<p class=on>Switches on: {E(names)}</p>" if names else ""}</div></li>')
    rows = "".join(f'<tr><th scope="row">{E(d["name"])}</th><td>{E(d["measures"])}</td><td>{E(next(s["label"] for s in stages if s["id"] == d["from"]))}</td><td>{E(vals.get(d["id"], "Not reporting yet"))}</td></tr>' for d in defs)
    return fig("stepper", k["title"], "Steps of the plan from top to bottom. Each step names the KPIs it switches on. The highlighted step is where the plan is today. The table gives each KPI's reading this week.",
               f'<div class="kp"><ol class="tl kst">{"".join(st)}</ol><div class="scroll"><table class="acts kt"><thead><tr><th>KPI</th><th>What it measures</th><th>Reports from</th><th>This week</th></tr></thead><tbody>{rows}</tbody></table></div></div>',
               k.get("source", "the KPI definitions agreed for the initiative"))


def ul(items, cls=""):
    return f'<ul class="{cls}">' + "".join(f"<li>{E(x)}</li>" for x in items) + "</ul>" if items else ""


TICK = '<svg class="tk" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M7 12.5l3.2 3.2L17 9" pathLength="1"/></svg>'
RING = '<svg class="tk rg2" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M12 7v5l3 2" pathLength="1"/></svg>'
STATE = {"done": ("d", "Done", TICK), "on course": ("c", "On course", RING), "moved": ("m", "Moved", RING)}


def head(n, text):
    return f'<h3 class="sec"><span>{n}</span>{E(text)}</h3>'


def brief(w):
    """The first screen: progress, problem and ask in one line each (answer first; progress, plans, problems)."""
    b = w.get("brief")
    if not b:
        return ""
    cells = "".join(f'<div class="bf {c}" data-a style="--i:{i}"><span class="bk">{lab}</span><p>{E(b[k])}</p></div>'
                    for i, (k, c, lab) in enumerate((("progress", "p", "Progress"), ("problem", "q", "Problem"), ("ask", "a", "Ask"))) if b.get(k))
    return f'<div class="brief anim">{cells}</div>'


def wins(w):
    """What was delivered: outcomes, not activities; each with what it makes possible and who is credited.
    A win may carry "stream" (the stream of work it belongs to): the list is then grouped by stream, in the order the streams first appear."""
    ws = w.get("wins") or []
    if not ws:
        return ""
    li = lambda i, x: f'<li data-a style="--i:{i}">{TICK}<div><h4>{E(x["t"])}</h4><p>{E(x["so"])}</p><small>Credit: {E(x["who"])}</small></div></li>'
    if any(x.get("stream") for x in ws):
        order = []
        for x in ws:
            if (x.get("stream") or "Other") not in order:
                order.append(x.get("stream") or "Other")
        body, i = "", 0
        for st in order:
            g = [x for x in ws if (x.get("stream") or "Other") == st]
            body += (f'<h4 class="wst">{E(st)}<span>{len(g)} outcome{"s" if len(g) != 1 else ""}</span></h4><ol class="wins">'
                     + "".join(li(i + j, x) for j, x in enumerate(g)) + "</ol>")
            i += len(g)
        key = "List grouped by stream of work: each line is an outcome, then what it makes possible, then who is credited for it."
    else:
        body = '<ol class="wins">' + "".join(li(i, x) for i, x in enumerate(ws)) + "</ol>"
        key = "List: each line is an outcome, then what it makes possible, then who is credited for it."
    return fig("wins", w.get("wins_title", f'{len(ws)} outcome{"s" if len(ws) != 1 else ""} delivered since the last review'), key, body,
               w.get("wins_source", f"{TRACKER}, the pull requests, the engineering chat and the recaps"))


def started(w):
    """What has started and is not finished: the same shape for every line: the work, what comes next, who leads it."""
    ss = w.get("started") or []
    if not ss:
        return ""
    items = "".join(f'<li data-a style="--i:{i}"><span class="go" aria-hidden="true"></span><div><h4>{E(x["t"])}</h4><p>{E(x["next"])}</p><small>Lead: {E(x["who"])}</small></div></li>' for i, x in enumerate(ss))
    return fig("started", w.get("started_title", f'{len(ss)} piece{"s" if len(ss) != 1 else ""} of work started and under way'),
               "List: each line is work that has started and is not finished: what it is, what comes next, then who leads it.", f'<ol class="wins going">{items}</ol>',
               w.get("started_source", f"{TRACKER} and the {ENGINEERING}s"))


def cumulative(d, w):
    """Columns: one per review, height = outcomes delivered since the kick-off; the bright part is what the week added. They grow together."""
    asc = [x for x in sorted(d["weeks"], key=lambda x: x["date"]) if x["date"] <= w["date"]]
    tot, series = 0, []
    for x in asc:
        new = len(x.get("wins") or [])
        series.append((x, tot, new))
        tot += new
    if not tot or len(series) < 2:
        return ""
    cols = "".join(f'<div class="col{" cur" if x is w else ""}"><span class="cv" data-a>{prev + new}</span><div class="colb"><div class="stack" data-a style="--h:{max(4, round(100 * (prev + new) / tot))}%">'
                   f'<i class="new" style="flex:{new}"></i><i class="old" style="flex:{prev}"></i></div></div><span class="cl">{E(day(x["date"], False, False))}</span><span class="cn">+{new}</span></div>' for x, prev, new in series)
    last = series[-1][2]
    return fig("cols", w.get("cumulative_title", f'{tot} outcomes delivered since the kick-off, {last} of them since the last review'),
               "Columns: one per review. The height is the number of outcomes delivered since the kick-off; the bright part is what that week added.",
               f'<div class="cols">{cols}</div>', "the lists of delivered outcomes on this page")


def kept(w):
    """We said, we did: last review's plans against what happened. Plans become progress."""
    ks = w.get("kept") or []
    if not ks:
        return ""
    n = {s: sum(1 for k in ks if k["state"] == s) for s in STATE}
    rows = "".join(f'<tr data-a style="--i:{i}"><td class="ks {STATE[k["state"]][0]}">{STATE[k["state"]][2]}<span>{STATE[k["state"]][1]}</span></td>'
                   f'<th scope="row">{E(k["what"])}<small>{E(k.get("by", ""))}</small></th><td>{E(k.get("note", ""))}</td></tr>' for i, k in enumerate(ks))
    is_are = lambda k: f"{n[k]} {'is' if n[k] == 1 else 'are'}"
    title = w.get("kept_title") or f"Of {len(ks)} commitments from the last review, " + ", ".join(f"{is_are(k)} {k}" for k in STATE if n[k])
    return fig("kept", title, "We said, we did: each line is a commitment from the last review, its state today and the evidence.",
               f'<div class="scroll"><table class="acts kp2"><thead><tr><th>State</th><th>We said</th><th>We did</th></tr></thead><tbody>{rows}</tbody></table></div>',
               w.get("kept_source", "the record of the last review on this page"))


def people(w):
    """Recognition: the same shape for everyone, in alphabetical order: what the person did, then what it made possible."""
    ps = sorted(w.get("people") or [], key=lambda p: p["name"])
    if not ps:
        return ""
    cards = "".join(f'<div class="pc" data-a style="--i:{i}"><h4>{E(p["name"])}</h4><span class="pr">{E(p["role"])}</span><p>{E(p["did"])}</p><p class="made">{E(p["made"])}</p></div>' for i, p in enumerate(ps))
    return fig("people", w.get("people_title", f'{len(ps)} people moved the plan this week'),
               "Cards in alphabetical order, the same shape for everyone: what the person did, then what it made possible.", f'<div class="ppl">{cards}</div>',
               w.get("people_source", f"{TRACKER}, the pull requests, the engineering chat and the recaps"))


def plans(w):
    ps = w.get("plans") or []
    if not ps:
        return ""
    rows = "".join(f'<tr><th scope="row">{E(x["what"])}</th><td>{E(x.get("who", ""))}</td><td>{E(x.get("by", ""))}</td></tr>' for x in ps)
    return ('<h4 class="sub4">Committed for the next period</h4><p class="sub">These lines come back at the next review as "we said, we did".</p>'
            f'<div class="scroll"><table class="acts"><thead><tr><th>Commitment</th><th>Who</th><th>By</th></tr></thead><tbody>{rows}</tbody></table></div>')


def week(w, d, n, current):
    held = w.get("state") == "held"
    c, lab = RAG[w.get("rag", "green")]
    parts = [f'<p class="lead">{E(w["headline"])}</p>']
    if w.get("why"):
        parts.append(f'<p class="status"><span class="rag {c}"></span><b>Overall: {lab}.</b> {E(w["why"])}</p>')
    parts.append(brief(w))
    if w.get("tiles"):
        parts.append('<div class="tiles anim">' + "".join(f'<div class="tile" data-a style="--i:{i}" title="{E(t.get("src", ""))}"><b>{E(t["v"])}</b><span>{E(t["l"])}</span><small>{E(t.get("n", ""))}</small></div>' for i, t in enumerate(w["tiles"])) + "</div>")
    k = 0

    def sec(title, *blocks):
        nonlocal k
        body = "".join(b for b in blocks if b)
        if body:
            k += 1
            parts.append(head(k, title) + body)

    sec("Progress: what we delivered", wins(w), ("<h4 class='sub4'>Since the last review</h4>" + ul(w["since"], "since")) if w.get("since") and not w.get("wins") else "", started(w), cumulative(d, w), kept(w))
    sec("Recognition: who made it happen", people(w))
    sec("Position: where the plan stands", pace(w, d["milestones"]), matrix(d["steps"], w) if w.get("sources") else "")
    sec("Problems: what has not moved, and the risks", ("<h4 class='sub4'>Not there yet</h4>" + ul(w["lowlights"], "low")) if w.get("lowlights") else "", risks(w))
    sec("Asks: decisions and help needed", ('<div class="asks">' + "".join(
        f'<div class="ask"><b>{E(a["who"])}</b><p>{E(a["what"])}</p><small>By {E(a["by"])}</small></div>' for a in w["asks"]) + "</div>") if w.get("asks") else (f'<p class="sub">{E(w.get("asks_note", "No asks this week."))}</p>' if "asks" in w else ""))
    sec("Plans: strategy and the next period", ('<ol class="topics">' + "".join(
        f'<li><h4>{E(t["t"])}</h4><p>{E(t["why"])}</p><p class="pos"><b>Position.</b> {E(t["position"])}</p></li>' for t in w["topics"]) + "</ol>") if w.get("topics") else "",
        plans(w), ("<h4 class='sub4'>The next period</h4>" + ul(w["ahead"])) if w.get("ahead") and not w.get("plans") else "")
    sec("KPIs: what we will measure, and from when", kpis(d["kpis"], d["kpi_stages"], w))
    o = w.get("outcome") or {}
    if held and (o.get("decisions") or o.get("actions") or o.get("notes")):
        acts = "".join(f'<tr><th scope="row">{E(a["who"])}</th><td>{E(a["what"])}</td><td>{E(a.get("by", ""))}</td><td>{E(a.get("done", ""))}</td></tr>' for a in o.get("actions", []))
        parts.append('<div class="out"><h3>What the review decided</h3>' + ul(o.get("decisions", []), "dec") + ul(o.get("notes", []))
                     + (f'<div class="scroll"><table class="acts"><thead><tr><th>Who</th><th>Action</th><th>By</th><th>Follow-up</th></tr></thead><tbody>{acts}</tbody></table></div>' if acts else "") + "</div>")
    head_ = (f'<span class="num">Week {n}</span><span class="wd">{E(day(w["date"]))}</span><span class="wt">{E(w["title"])}</span>'
             f'<span class="st {"held" if held else "agenda"}">{"Held" if held else "Agenda"}</span><span class="st ok"><span class="rag {c}"></span>{lab}</span>')
    return f'<details class="week" id="w{w["date"]}"{" open" if current else ""}><summary>{head_}</summary><div class="wb">{"".join(parts)}</div></details>'


CSS = """
:root{color-scheme:dark;--bg:#0b0d0e;--panel:#14181b;--line:#2a3036;--ink:#f2f4f3;--ink2:#b9c3ca;--mute:#8d98a0;--mint:#b8f5d0;--warn:#f6c177;--hot:#ff9b9b;--info:#8fd3ff;--vio:#c4a7ff}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:70px}
body{margin:0;background:var(--bg);color:var(--ink);font:18px/1.6 Inter,system-ui,-apple-system,"Segoe UI",sans-serif;overflow-x:clip}
h1,h2,h3,h4{font-family:"Space Grotesk",Inter,system-ui,sans-serif;line-height:1.15;margin:0;text-wrap:balance}
h1{font-size:clamp(32px,5vw,52px);margin:8px 0 14px;max-width:22ch}h2{font-size:clamp(24px,3vw,32px);margin:0 0 6px}h3{font-size:21px;margin:30px 0 10px;color:var(--mint)}h4{font-size:19px;margin:0 0 4px}
p{margin:8px 0;max-width:72ch}main{max-width:1080px;margin:0 auto;padding:28px 20px 80px}
.eyebrow{color:var(--mute);font-size:15px;letter-spacing:.04em;text-transform:uppercase}.sub{color:var(--ink2);font-size:17px}
nav{position:sticky;top:0;z-index:5;background:rgba(11,13,14,.92);backdrop-filter:blur(8px);border-bottom:1px solid var(--line)}
nav .in{max-width:1080px;margin:0 auto;padding:6px 20px;display:flex;flex-wrap:wrap;gap:2px 6px;align-items:center}
nav a,nav button{color:var(--ink2);text-decoration:none;padding:10px 12px;border-radius:8px;font:inherit;font-size:15px;min-height:44px;display:inline-flex;align-items:center;background:none;border:0;cursor:pointer}
nav a:hover,nav a:focus-visible,nav button:hover{background:var(--panel);color:var(--ink)}nav a.now{color:var(--mint);font-weight:600}nav button{margin-left:auto;border:1px solid var(--line)}
a:focus-visible,summary:focus-visible,button:focus-visible{outline:2px solid var(--info);outline-offset:2px}
.hero{border:1px solid var(--line);border-radius:18px;padding:22px 24px;background:linear-gradient(160deg,#151b1e,#0f1214);margin:18px 0 8px}
.hero .big{font-size:clamp(20px,2.4vw,26px);line-height:1.35;max-width:38ch;margin:6px 0 14px}
.sofar{font-size:18px;margin:14px 0 0}.sofar b{font:600 28px "Space Grotesk",Inter,sans-serif;color:var(--mint);margin-right:6px}.btn{display:inline-flex;align-items:center;min-height:44px;padding:8px 16px;border-radius:10px;background:var(--mint);color:#0b0d0e;font-weight:600;text-decoration:none}
.st{display:inline-flex;align-items:center;gap:6px;font-size:14px;padding:3px 10px;border-radius:999px;border:1px solid var(--line);color:var(--ink2);white-space:nowrap}.st.agenda{border-color:#3d5a6e;color:var(--info)}.st.held{color:var(--mute)}
.rag{display:inline-block;width:12px;height:12px;border-radius:50%;flex:none}.rag.g{background:var(--mint)}.rag.a{background:var(--warn)}.rag.r{background:var(--hot)}
.crit{display:grid;gap:6px;margin:10px 0;padding:0;list-style:none;font-size:16px;color:var(--ink2)}.crit li{display:flex;gap:10px;align-items:baseline;margin:0}.crit .rag{transform:translateY(1px)}
.grid2{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:18px;align-items:start}@media(max-width:820px){.grid2{grid-template-columns:1fr}}
.fig{margin:18px 0;padding:18px;border:1px solid var(--line);border-radius:16px;background:var(--panel)}.fig figcaption{display:flex;flex-direction:column;gap:4px;margin-bottom:14px}.fig figcaption b{font:600 20px/1.3 "Space Grotesk",Inter,sans-serif;max-width:46ch}.fig figcaption span{color:var(--mute);font-size:15px;max-width:80ch}
.src{color:var(--mute);font-size:14px;margin:12px 0 0;max-width:none}
.tl{list-style:none;margin:0;padding:0;position:relative}.tl::before{content:"";position:absolute;left:8px;top:8px;bottom:8px;width:2px;background:var(--line);transform-origin:top}
.tl li{position:relative;padding:0 0 18px 34px;margin:0;max-width:none}.tl li:last-child{padding-bottom:0}
.tl .dot{position:absolute;left:1px;top:6px;width:16px;height:16px;border-radius:50%;background:var(--bg);border:2px solid var(--mute)}.tl .past .dot{background:var(--mute)}.tl .next .dot,.tl .here .dot{border-color:var(--mint);background:var(--mint)}
.tl p{margin:2px 0;color:var(--ink2);font-size:16px}.tl .tag{font-size:14px;color:var(--mute);margin-left:6px}.tl .next .tag{color:var(--mint)}.tl .past{color:var(--ink2)}.tl .on{color:var(--info)}.tl .here h4{color:var(--mint)}
.week{border:1px solid var(--line);border-radius:16px;margin:14px 0;background:#0f1214}.week[open]{border-color:#34424a}
summary{list-style:none;cursor:pointer;padding:16px 20px;display:flex;flex-wrap:wrap;gap:6px 12px;align-items:center;min-height:56px}summary::-webkit-details-marker{display:none}
summary::after{content:"+";margin-left:auto;color:var(--mute);font-size:24px;line-height:1}.week[open] summary::after{content:"\\2212"}
.num{color:var(--mute);font-size:14px;letter-spacing:.04em;text-transform:uppercase}.wd{font-weight:600}.wt{color:var(--ink2)}
.wb{padding:0 20px 22px}.lead{font-size:clamp(19px,2.1vw,23px);line-height:1.4;max-width:44ch;margin:4px 0 10px}
.status{display:flex;gap:10px;align-items:baseline;flex-wrap:wrap;color:var(--ink2);max-width:80ch;margin:0 0 16px}.status b{color:var(--ink)}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px}.tile{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:14px 16px}
.tile b{display:block;font:600 34px/1.1 "Space Grotesk",Inter,sans-serif;color:var(--mint);font-variant-numeric:tabular-nums}.tile span{display:block}.tile small{color:var(--mute);font-size:14px}
.asks{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px}.ask{background:var(--panel);border:1px solid var(--line);border-left:4px solid var(--warn);border-radius:14px;padding:14px 16px}
.ask p{margin:4px 0;font-size:17px;max-width:none}.ask small{color:var(--warn);font-size:15px;display:block;margin-top:6px}
ul{margin:8px 0;padding-left:22px}li{margin:8px 0;max-width:72ch}ul.since li::marker{color:var(--mint)}ul.dec li::marker{color:var(--info)}
.topics{margin:0;padding-left:26px}.topics li{margin:0 0 18px}.topics p{color:var(--ink2);font-size:17px}.topics .pos{color:var(--ink);border-left:3px solid var(--mint);padding-left:12px}
.bars{display:grid;gap:14px}.bar{display:grid;grid-template-columns:minmax(150px,230px) minmax(0,1fr) minmax(130px,auto);gap:12px;align-items:center}@media(max-width:640px){.bar{grid-template-columns:1fr}}
.bl{font-weight:600}.bv{color:var(--ink2);font-size:16px;font-variant-numeric:tabular-nums}.bt{display:block;height:22px;border-radius:6px;background:#1b2126;border:1px solid var(--line);overflow:hidden}.bt i{display:block;height:100%;width:var(--w);border-radius:5px;transform-origin:left}.bt .work{background:var(--mint)}.bt .time{background:var(--info)}
.scroll{position:relative;overflow-x:auto;-webkit-overflow-scrolling:touch}table{border-collapse:separate;border-spacing:4px;width:100%}
.mx{min-width:720px}.mx thead th{font:500 13px/1.25 Inter,sans-serif;color:var(--ink2);vertical-align:bottom;padding:4px 2px;text-align:center;width:8%}.mx thead th span{display:block;color:var(--mute);font-size:12px}
.mx tbody th{text-align:left;font-weight:600;padding:6px 10px 6px 0;width:27%;font-size:16px}.mx tbody th small{display:block;font-weight:400;color:var(--mute);font-size:13px;line-height:1.35}
.mx td{height:38px;border-radius:8px;background:#1b2126;border:1px solid var(--line)}.mx td.done{background:var(--mint);border-color:var(--mint)}.mx td.doing{background:repeating-linear-gradient(135deg,#2c5a70 0 8px,#1d3f55 8px 16px);border-color:var(--info)}.mx td.rg{background:none;border:0;text-align:center}
.key{display:flex;flex-wrap:wrap;gap:8px 18px;font-size:15px;color:var(--ink2);margin:10px 0 0;max-width:none}.key i{display:inline-block;width:14px;height:14px;border-radius:4px;margin-right:6px;vertical-align:-2px;border:1px solid var(--line);background:#1b2126}.key i.done{background:var(--mint);border-color:var(--mint)}.key i.doing{background:#2c5a70;border-color:var(--info)}.key i.rag{border:0;border-radius:50%}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}
.rk{display:grid;grid-template-columns:minmax(240px,300px) minmax(0,1fr);gap:22px;align-items:start}@media(max-width:820px){.rk{grid-template-columns:1fr}}
.quad{display:grid;grid-template-columns:22px 1fr;grid-template-rows:1fr 22px;gap:6px}.qg{display:grid;grid-template-columns:repeat(3,1fr);grid-template-rows:repeat(3,72px);gap:4px}
.qc{border-radius:8px;background:#161b1f;border:1px solid var(--line);display:flex;flex-wrap:wrap;gap:6px;align-items:center;justify-content:center}.qc.s6{background:#2a2418}.qc.s9{background:#33201f}.qc.s4{background:#1f2320}
.ax{color:var(--mute);font-size:13px;letter-spacing:.04em;text-transform:uppercase;text-align:center}.ax.y{writing-mode:vertical-rl;transform:rotate(180deg)}.ax.x{grid-column:2}
.rd{width:30px;height:30px;border-radius:50%;background:var(--vio);color:#0b0d0e;font:600 15px/30px Inter,sans-serif;text-align:center}.rd.top{box-shadow:0 0 0 3px var(--bg),0 0 0 5px var(--warn)}
.rl{margin:0;padding-left:24px}.rl li{margin:0 0 14px;max-width:none}.rl p{margin:2px 0;font-size:17px;color:var(--ink2);max-width:none}.rl small{color:var(--mute);font-size:14px}.cee{color:var(--vio)}
.kp{display:grid;grid-template-columns:minmax(260px,340px) minmax(0,1fr);gap:22px;align-items:start}@media(max-width:900px){.kp{grid-template-columns:1fr}}
.out{margin-top:8px;padding:4px 18px 14px;border:1px solid #2c4252;border-radius:14px;background:#10171c}.out h3{color:var(--info);margin-top:16px}
.acts{border-spacing:0;font-size:16px;min-width:560px}.acts th,.acts td{text-align:left;padding:8px 10px;border-bottom:1px solid var(--line);vertical-align:top}.acts thead th{color:var(--mute);font-weight:500;font-size:14px}.kt td:last-child{color:var(--ink2)}
h3.sec{display:flex;align-items:center;gap:12px;margin:40px 0 8px;font-size:23px;color:var(--ink);border-top:1px solid var(--line);padding-top:24px}h3.sec span{display:inline-grid;place-items:center;flex:none;width:30px;height:30px;border-radius:50%;background:var(--mint);color:#0b0d0e;font:600 15px/1 Inter,sans-serif}
h4.sub4{margin:18px 0 4px;font-size:18px;color:var(--mint)}
.brief{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px;margin:0 0 14px}.bf{background:var(--panel);border:1px solid var(--line);border-top:3px solid var(--mint);border-radius:14px;padding:12px 16px}.bf.q{border-top-color:var(--vio)}.bf.a{border-top-color:var(--warn)}
.bk{font-size:13px;letter-spacing:.06em;text-transform:uppercase;color:var(--mute);display:flex;align-items:center;gap:8px}.bk::before{content:"";width:8px;height:8px;border-radius:50%;background:var(--mint)}.bf.q .bk::before{background:var(--vio)}.bf.a .bk::before{background:var(--warn)}.bf p{margin:4px 0 0;font-size:17px;max-width:none}
.wins{list-style:none;margin:0;padding:0;display:grid;gap:10px}.wins li{display:grid;grid-template-columns:28px minmax(0,1fr);gap:12px;margin:0;max-width:none;padding:12px 14px;border:1px solid var(--line);border-radius:12px;background:#10161a}.wins h4{font-size:18px}.wins p{margin:3px 0;color:var(--ink2);font-size:17px;max-width:none}.wins small{color:var(--mint);font-size:15px}
.wst{display:flex;flex-wrap:wrap;gap:4px 12px;align-items:baseline;margin:18px 0 8px;font-size:17px;color:var(--info)}.wst:first-child{margin-top:0}.wst span{color:var(--mute);font:400 14px Inter,system-ui,sans-serif}
.going li{border-style:dashed}.going small{color:var(--info)}.go{width:16px;height:16px;margin:5px 5px 0;border-radius:50%;border:2px solid var(--info);position:relative;flex:none}.go::after{content:"";position:absolute;inset:3px;border-radius:50%;background:var(--info)}
.tk{width:26px;height:26px;flex:none;fill:none;stroke:var(--mint);stroke-width:2;stroke-linecap:round;stroke-linejoin:round;transform-origin:50% 50%}.tk circle{opacity:.35}.tk path{stroke-dasharray:1 1}.tk.rg2{stroke:var(--info)}
.cols{display:flex;gap:20px;align-items:flex-end;overflow-x:auto;padding:6px 2px}.col{display:grid;justify-items:center;gap:4px;min-width:66px}.colb{height:150px;width:50px;display:flex;align-items:flex-end}
.stack{width:100%;height:var(--h);display:flex;flex-direction:column;border-radius:8px 8px 3px 3px;overflow:hidden;transform-origin:bottom}.stack .new{background:var(--mint)}.stack .old{background:#3f6b57}
.cv{font:600 22px/1.1 "Space Grotesk",Inter,sans-serif;color:var(--mint);font-variant-numeric:tabular-nums}.cl{font-size:14px;color:var(--ink2);white-space:nowrap}.cn{font-size:13px;color:var(--mute)}
.kp2 th small{display:block;font-weight:400;color:var(--mute);font-size:14px}.ks{white-space:nowrap}.ks .tk{vertical-align:-7px}.ks span{margin-left:8px;font-size:15px}.ks.d span{color:var(--mint)}.ks.c span{color:var(--info)}.ks.m span{color:var(--warn)}.ks.m .tk{stroke:var(--warn)}
.ppl{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:12px}.pc{background:#10161a;border:1px solid var(--line);border-radius:14px;padding:14px 16px}.pc h4{font-size:19px}.pr{display:block;color:var(--mute);font-size:14px;margin:2px 0 8px}.pc p{margin:4px 0;font-size:16.5px;max-width:none;color:var(--ink2)}.pc .made{color:var(--ink);border-left:3px solid var(--mint);padding-left:10px;margin-top:8px}
ul.low li::marker{color:var(--warn)}
footer{color:var(--mute);font-size:15px;margin-top:40px;border-top:1px solid var(--line);padding-top:14px}
/* motion: each kind of exhibit enters in the way that suits it when it comes into view, then keeps a loop of its own; the still state is complete */
.js .anim:not(.in) [data-a]{opacity:0}.js .anim:not(.in) .tl::before{transform:scaleY(0)}
.anim.in [data-a]{animation:rise .45s ease-in-out both;animation-delay:calc(var(--i,0)*.14s)}
.anim.in .tl::before{animation:grow .9s ease-in-out both}.anim.in .tl .next .dot,.anim.in .tl .here .dot{animation:ping 1.8s ease-in-out 1s infinite}
.anim.in .bt i[data-a]{background-image:linear-gradient(100deg,transparent 35%,rgba(255,255,255,.45) 50%,transparent 65%);background-size:220% 100%;background-repeat:no-repeat;animation:growx .9s ease-in-out .15s both,sheen 3.2s linear 1.2s infinite}
.anim.in[data-kind=grid] tr[data-a]{animation:fade .4s ease-in-out both;animation-delay:calc(var(--i)*.1s)}.anim.in[data-kind=grid] .rg .rag{animation:fade .4s ease-in-out .8s both,beat 2.4s ease-in-out 1.4s infinite}.anim.in[data-kind=grid] td.doing{background-size:23px 23px;animation:stripes 1.6s linear infinite}
.anim.in .rd[data-a]{animation:fade .5s ease-in-out .2s both}.anim.in .rd.top{animation:fade .5s ease-in-out .2s both,ping2 1.8s ease-in-out .9s infinite}
.tiles.anim.in .tile{animation:fade .5s ease-in-out both;animation-delay:calc(var(--i)*.1s)}.tiles.anim.in .tile b{animation:glow 3.6s ease-in-out calc(var(--i)*.4s + 1s) infinite}.anim.in .tl::after{content:"";position:absolute;left:5px;top:8px;width:8px;height:8px;border-radius:50%;background:var(--mint);opacity:0;animation:travel 5s ease-in-out 1.2s infinite}
@keyframes rise{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}@keyframes fade{from{opacity:0}to{opacity:1}}@keyframes grow{from{transform:scaleY(0)}to{transform:scaleY(1)}}@keyframes growx{from{opacity:1;transform:scaleX(0)}to{opacity:1;transform:scaleX(1)}}
.js .anim:not(.in) .tk path{stroke-dashoffset:1}.anim.in .tk path{animation:drawp .5s ease-in-out calc(var(--i,0)*.14s + .35s) both}.anim.in .tk{animation:nod 3.2s ease-in-out calc(var(--i,0)*.4s + 1.8s) infinite}
.anim.in .stack[data-a]{animation:growy .9s ease-in-out both}.anim.in .col.cur .new{background-image:linear-gradient(0deg,transparent 35%,rgba(255,255,255,.5) 50%,transparent 65%);background-size:100% 220%;background-repeat:no-repeat;animation:sheeny 3.2s linear 1.2s infinite}
.anim.in[data-kind=kept] tr[data-a]{animation:fade .4s ease-in-out calc(var(--i)*.12s) both}
.anim.in[data-kind=people] .pc{animation:fade .5s ease-in-out calc(var(--i)*.09s) both,halo 7s ease-in-out calc(var(--i)*1s + 1.5s) infinite}
.brief.anim.in .bk::before{animation:nod 2.4s ease-in-out infinite}
@keyframes drawp{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}@keyframes nod{0%,100%{transform:scale(1)}50%{transform:scale(1.16)}}@keyframes growy{from{opacity:1;transform:scaleY(0)}to{opacity:1;transform:scaleY(1)}}
@keyframes sheeny{from{background-position:0 140%}to{background-position:0 -60%}}@keyframes halo{0%,16%,100%{border-color:var(--line);box-shadow:none}8%{border-color:var(--mint);box-shadow:0 0 0 1px rgba(184,245,208,.4)}}
.anim.in[data-kind=started] .going li{animation:fade .5s ease-in-out calc(var(--i)*.12s) both}.anim.in[data-kind=started] .go::after{animation:beat 1.8s ease-in-out calc(var(--i)*.3s) infinite}
@keyframes sheen{from{background-position:140% 0}to{background-position:-60% 0}}@keyframes stripes{to{background-position:23px 0}}@keyframes beat{0%,100%{transform:scale(1)}50%{transform:scale(1.3)}}@keyframes glow{0%,100%{text-shadow:none}50%{text-shadow:0 0 18px rgba(184,245,208,.55)}}@keyframes travel{0%{top:8px;opacity:0}10%{opacity:.9}90%{opacity:.9}100%{top:calc(100% - 16px);opacity:0}}@keyframes ping{0%,100%{box-shadow:0 0 0 0 rgba(184,245,208,.5)}50%{box-shadow:0 0 0 9px rgba(184,245,208,0)}}@keyframes ping2{0%,100%{transform:scale(1)}50%{transform:scale(1.25)}}
.nomotion *,.nomotion *::before,.nomotion *::after{animation:none!important}.nomotion [data-a]{opacity:1!important}.nomotion .tl::before{transform:none!important}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;scroll-behavior:auto}.js .anim [data-a]{opacity:1!important}.js .anim .tl::before{transform:none!important}}
@media print{nav,.btn{display:none}details.week{break-inside:avoid}body{background:#fff;color:#000}}
"""

JS = """
document.documentElement.classList.add('js');
addEventListener('DOMContentLoaded',function(){
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{threshold:.15});
  document.querySelectorAll('.anim').forEach(function(a){io.observe(a)});
  document.querySelectorAll('details.week').forEach(function(d){d.addEventListener('toggle',function(){if(d.open)d.querySelectorAll('.anim').forEach(function(a){a.classList.remove('in');io.observe(a)})})});
  var b=document.getElementById('motion');b.addEventListener('click',function(){var off=document.body.classList.toggle('nomotion');b.textContent=off?'Motion: off':'Motion: on';b.setAttribute('aria-pressed',off?'false':'true')});
});
"""


def load(folder):
    d = json.load(open(os.path.join(folder, "data.json"), encoding="utf-8"))
    d["steps"] = d.get("steps") or house_steps()
    d["weeks"] = [json.load(open(f, encoding="utf-8")) for f in sorted(glob.glob(os.path.join(folder, "weeks", "*.json")))]
    return d


def build(d):
    asc = sorted(d["weeks"], key=lambda w: w["date"])
    num = {w["date"]: i + 1 for i, w in enumerate(asc)}          # week 1 is the first review, for ever
    weeks = asc[::-1]                                             # the newest on top: a new week is added above the others
    cur = weeks[0]
    c, lab = RAG[cur.get("rag", "green")]
    nav = "".join(f'<a href="#w{w["date"]}"{" class=now" if w is cur else ""}>{E(day(w["date"], False, False))}</a>' for w in weeks)
    body = "".join(week(w, d, num[w["date"]], w is cur) for w in weeks)
    held = sum(1 for w in weeks if w.get("state") == "held")
    crit = "".join(f'<li><span class="rag {k}"></span><span><b>{E(n)}</b>: {E(t)}</span></li>' for k, n, t in d["rag_criteria"])
    n_out = sum(len(w.get("wins") or []) for w in weeks)
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{E(d["title"])}</title><style>{CSS}</style><script>{JS}</script></head><body>
<nav aria-label="Weeks"><div class="in"><a href="#top">Overview</a>{nav}<button id="motion" type="button" aria-pressed="true">Motion: on</button></div></nav>
<main id="top"><p class="eyebrow">{E(house.get("platform.name"))} · {E(house.get("initiative.name"))} · leadership</p><h1>{E(d["title"])}</h1><p class="sub">{E(d["what"])}</p>
<div class="grid2"><div><div class="hero"><p class="eyebrow">This week · {E(day(cur["date"]))}</p><p class="big">{E(cur["headline"])}</p><p class="status"><span class="rag {c}"></span><b>Overall: {lab}.</b> {E(cur.get("why", ""))}</p><a class="btn" href="#w{cur["date"]}">Go to this week's agenda</a></div>
<p class="sofar"><b>{n_out}</b> outcomes delivered since the kick-off, across {plural(len(weeks), "review")}.</p><h3>How the status is rated</h3><ul class="crit">{crit}</ul><p class="sub">{E(d.get("roles", ""))}</p></div>{timeline(d["milestones"], d["as_of"], d.get("milestones_source", "the delivery plan"))}</div>
<h2 style="margin-top:34px">The weeks, newest first</h2><p class="sub">{plural(len(weeks), "week")} on record, {held} held. A week is the agenda before its review and the record after it. Earlier weeks stay as they were.</p>
{body}
<footer>Updated {E(d.get("updated", ""))} {E(house.get("comms.timezone_label"))}. Strategy only: build detail belongs to the {E(ENGINEERING)}.</footer></main></body></html>"""
    for b in BAD:
        assert b not in page, f"the page must not contain {b!r}"
    # wording: leadership reads "architecture design", never a bare "design" (the names of the house and of the steps are exempt)
    words = re.sub(r"<[^>]+>", " ", re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", page, flags=re.S))
    for name in sorted({ENGINEERING, *d["steps"], *(house.get("naming.steps", []))}, key=len, reverse=True):
        words = re.sub(re.escape(E(name)), " ", words, flags=re.I)
    bare = re.findall(r"(?<![Aa]rchitecture )\b[Dd]esigns?\b[^.]{0,40}", words)
    assert not bare, f"write 'architecture design', not a bare 'design': {bare[:3]}"
    return page


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    for a in ("add", "outcome", "as-of", "updated"):
        ap.add_argument("--" + a)
    A = ap.parse_args()
    wk = os.path.join(A.folder, "weeks")
    os.makedirs(wk, exist_ok=True)
    changed = ["index.html"]
    if A.add:
        w = json.load(open(A.add, encoding="utf-8"))
        shutil.copyfile(A.add, os.path.join(wk, w["date"] + ".json"))
        changed.append(f"weeks/{w['date']}.json")
    if A.outcome:
        o = json.load(open(A.outcome, encoding="utf-8"))
        f = os.path.join(wk, o["date"] + ".json")
        w = json.load(open(f, encoding="utf-8"))
        w["outcome"], w["state"] = {k: o[k] for k in ("decisions", "actions", "notes") if o.get(k)}, "held"
        dump(w, f)
        changed.append(f"weeks/{o['date']}.json")
    if A.as_of or A.updated:
        f = os.path.join(A.folder, "data.json")
        fr = json.load(open(f, encoding="utf-8"))
        fr.update({k: v for k, v in (("as_of", A.as_of), ("updated", A.updated)) if v})
        dump(fr, f)
        changed.append("data.json")
    d = load(A.folder)
    out = build(d)
    import oxkit  # noqa: E402  next steps and the bars per stream of work, above the week's agenda
    out = oxkit.apply_lead(out, d, d["weeks"])
    import pgskin  # noqa: E402  icons, colour by meaning and one family of cards; no text changes
    out = pgskin.skin(out, "lead")
    open(os.path.join(A.folder, "index.html"), "w", encoding="utf-8").write(out)
    print(f"leadership: {len(out) // 1024} KB, {plural(len(d['weeks']), 'week')}, newest {max(w['date'] for w in d['weeks'])}; publish: {', '.join(changed)}")


if __name__ == "__main__":
    main()
