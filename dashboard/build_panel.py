#!/usr/bin/env python3
"""Build the owner's personal panel from one data file.

    python3 build_panel.py data.json out.html

Everything on the page is derived here from data.json (schema: README.md beside this file), so the daily routine only
gathers facts. Names come from the house profile. Figures come from the plugin's engine (12 px floor, icons, entrances,
reading key)."""
import datetime as dt
import json
import os
import re
import sys

from common import D as day
from common import E, HERE, MO, NOBODY, WD, dm, dump, house, long_day, owner_key, person_colour, person_name, plural, step_of, steps, untag
import diagram as D
import diagram_catalog as CAT

# the long texts a data file may carry: {{LONG:<id>}} in panel_template.html
LONG_IDS = ["summary", "meetings", "room", "me", "todo", "scripts", "weekly", "deadlines_txt", "week_txt", "load_txt", "plan", "sources_txt", "kpis", "people_txt", "politics", "questions",
            "decisions", "risks", "artifacts", "glossary", "rules", "how"]
_LANE = None


def themes(d):
    """How the owner's cards are grouped: "themes" in the data, or panel.themes in the house profile, or groups made from the
    steps of the plan. [{name, words}]: the first group with a word in the title wins; the last one takes the rest."""
    own = d.get("themes") or house.get("panel.themes", [])
    if own:
        return own
    st = [s.lower() for s in steps()] or ["design"]
    return [{"name": "Design per source", "words": st[:1]}, {"name": "Leadership and governance", "words": ["leadership", "governance", "review"]},
            {"name": "Measures and reports", "words": ["measure", "report", "usage", "definition"]}, {"name": "Building the sources", "words": st[1:]},
            {"name": "Platform and data products", "words": []}]


def theme(i, th):
    s = i["summary"].lower()
    return next((t["name"] for t in th if any(w.lower() in s for w in t.get("words", []))), th[-1]["name"])


def short(i, n=58):
    s = untag(i["summary"])
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


def _inline(t):
    """escaped text with **bold**, `code` and [label](https://...) links"""
    t = E(str(t))
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    return re.sub(r"\[([^\]]+)\]\((https://[^)\s]+)\)", r'<a href="\2" target="_blank" rel="noopener">\1</a>', t)


def long_html(sec):
    """A long-form section from data.json: {id, title, lead, priv, blocks: [{h, p: [], ul: [], ol: [], dl: [[term, text]], table: {head, rows}, lane, note}]}.
    priv = personal part: marked as personal, and hidden by the meeting mode."""
    o = [f'<h2>{_inline(sec["title"])}</h2>']
    if sec.get("lead"):
        o.append(f'<p class="why">{_inline(sec["lead"])}</p>')
    body = []
    for b in sec.get("blocks", []):
        if b.get("h"):
            body.append(f'<h3>{_inline(b["h"])}</h3>')
        body += [f"<p>{_inline(x)}</p>" for x in b.get("p", [])]
        for tag in ("ul", "ol"):
            if b.get(tag):
                body.append(f"<{tag} class=\"txt\">" + "".join(f"<li>{_inline(x)}</li>" for x in b[tag]) + f"</{tag}>")
        if b.get("dl"):
            body.append('<dl class="kv">' + "".join(f"<dt>{_inline(k)}</dt><dd>{_inline(v)}</dd>" for k, v in b["dl"]) + "</dl>")
        if b.get("table"):
            t = b["table"]
            body.append('<div class="tw"><table><thead><tr>' + "".join(f"<th>{_inline(c)}</th>" for c in t["head"]) + "</tr></thead><tbody>"
                        + "".join("<tr>" + "".join(f"<td>{_inline(c)}</td>" for c in r) + "</tr>" for r in t["rows"]) + "</tbody></table></div>")
        if b.get("lane") and _LANE:
            body.append(_LANE(b["lane"]))
        if b.get("note"):
            body.append(f'<div class="note">{_inline(b["note"])}</div>')
    inner = "".join(body)
    if sec.get("priv"):
        return ("".join(o) + '<div class="priv-gate"><p><strong>Personal part.</strong> The meeting mode in the menu hides every personal part before you share your screen.</p></div>'
                f'<div class="priv-body" hidden>{inner}</div>')
    return "".join(o) + inner


def _link(key):
    return f'<a href="{E(house.tracker_url(key))}" target="_blank" rel="noopener">{E(key)}</a>'


def _tile(key, title, today, due=None, who=None, prog=False, extra="", done=None):
    """One card of a board: key (opens the tracker), subject, step text, due date, owner. done = the day it was closed."""
    sub, _, step = untag(title).partition(" \u2014 ")
    if done:
        return (f'<article class="bc done"><div class="bh">{_link(key)}<span class="due ok">done {dm(done)}</span></div>'
                f'<div class="bs">{E(sub)}</div><div class="bt">{E(step or sub)}</div>' + extra + "</article>")
    late = bool(due) and due < today.isoformat()
    mine = who is not None and who == owner_key()
    name = "" if who is None else "You" if mine else person_name(who)
    chip = f'<div class="bw{"" if who else " o0"}" style="color:{person_colour(who)}">{E(name)}</div>' if name else ""
    return (f'<article class="bc{" prog" if prog else ""}{" late" if late else ""}{" mine" if mine else ""}"><div class="bh">{_link(key)}'
            + (f'<span class="due">{"was due " if late else ""}{dm(due)}</span>' if due else '<span class="due nd">no date</span>') + "</div>"
            + (f'<div class="bs">{E(sub)}</div>' if step else "") + f'<div class="bt">{E(step or sub)}</div>' + chip + extra + "</article>")


TONE = {2: "+2 warm", 1: "+1 friendly", 0: "0 neutral", -1: "-1 cool, or asking for more", -2: "-2 hostile"}


def people_section(pr):
    """The reading of each person, from data['people_reading']: today's stance on top, then the dated log it rests on.
    The routine appends to the log after a meeting or a message; the stance moves only when the log supports it."""
    blocks = [{"p": [pr["how_to_read"]]}] if pr.get("how_to_read") else []
    for q in pr.get("people", []):
        dl = [[k, q[f]] for k, f in (("For you", "for_you"), ("Decides on", "power"), ("What they want", "wants"), ("What they ask of you", "asks")) if q.get(f)]
        if q.get("stance"):
            dl.append(["Reading of today", f'**{q["stance"]}. Confidence: {q.get("confidence", "low")}.** ' + (q.get("moved") or "")])
        dl += [[k, q[f]] for k, f in (("Trust", "trust"), ("How to work together", "how"), ("Take care with", "care"), ("Pending", "pending"), ("What would change this reading", "change")) if q.get(f)]
        blocks.append({"h": q["name"] + " \u00b7 " + q.get("role", ""), "dl": dl})
        if q.get("log"):
            rows = [[dm(x["date"]), x.get("where", ""), x.get("fact", ""), TONE.get(x.get("tone"), str(x.get("tone", ""))), x.get("reading", "")]
                    for x in sorted(q["log"], key=lambda x: x["date"], reverse=True)[:12]]
            blocks.append({"table": {"head": ["When", "Where", "What happened, in the words used (fact)", "Tone (reading)", "What it says (reading)"], "rows": rows}})
    blocks += pr.get("extra", [])
    return {"id": "people_txt", "priv": True, "title": pr.get("title", "Who each person is to you, meeting by meeting"), "lead": pr.get("lead", ""), "blocks": blocks}


def meetings_sections(rs):
    """Recap of the last meetings (open) and the reading of the room for each one (personal)."""
    facts, room = [], []
    for r in sorted(rs, key=lambda r: r["date"], reverse=True):
        dl = [[k, " ".join(f"({i + 1}) {t}" for i, t in enumerate(r[f]))] for k, f in (("Decided", "decided"), ("Left with you", "for_me"), ("Left with others", "for_others")) if r.get(f)]
        facts.append({"h": f'{dm(r["date"])} \u00b7 {r["title"]}', "p": [r["summary"]] if r.get("summary") else [], "dl": dl})
        if r.get("reading"):
            room.append([dm(r["date"]), r["title"], TONE.get(r.get("tone"), ""), r["reading"], r.get("outcome_for_me", "")])
    a = {"id": "meetings", "title": f"Recap of the last meetings: {len(rs)}, newest first",
         "lead": "Only what was decided, what was left with you and what was left with others. The routine adds each new meeting and drops the oldest.", "blocks": facts}
    b = {"id": "room", "priv": True, "title": "Reading of the room, meeting by meeting",
         "lead": "The tone of each meeting towards you, what it showed, and whether it was good, neutral or bad for you. It changes with each new meeting.",
         "blocks": [{"table": {"head": ["When", "Meeting", "Tone with you", "What it showed", "For you it was"], "rows": room}}]} if room else None
    return a, b


def my_cards(d, today):
    """The owner's open issues as a board by time horizon: in progress, due in 14 days, then one column per month, then no date."""
    iss = sorted(d.get("issues", []), key=lambda i: (i.get("due") or "9999", int(i["key"].split("-")[1])))
    lim = (today + dt.timedelta(days=14)).isoformat()
    rest = [i for i in iss if i.get("status") != "prog"]
    cols = [("In progress", [i for i in iss if i.get("status") == "prog"]), (f"Due by {dm(lim)}, or already late", [i for i in rest if i.get("due") and i["due"] <= lim])]
    later = [i for i in rest if i.get("due") and i["due"] > lim]
    for ym in sorted({i["due"][:7] for i in later}):
        cols.append((f"{MO[int(ym[5:7]) - 1]} {ym[:4]}", [i for i in later if i["due"][:7] == ym]))
    cols.append(("No date", [i for i in rest if not i.get("due")]))
    o = ['<div class="bd" role="list" aria-label="Your cards as a board">']
    for name, rows in cols:
        if rows:
            o.append(f'<section class="bcol" role="listitem"><h3>{E(name)} <span>{len(rows)}</span></h3>'
                     + "".join(_tile(i["key"], i["summary"], today, i.get("due"), prog=i.get("status") == "prog",
                                     extra="" if i.get("board") else '<div class="bx">outside the plan of the initiative</div>') for i in rows) + "</section>")
    return "".join(o) + "</div>"


DONE_COLS = [("delivered", "Delivered"), ("before", "Closed before the plan"), ("reorg", "Closed by reorganisation, nothing delivered")]


def done_section(d, today):
    """What is already completed: the numbers, the closed cards as a board (one column per kind) and what was delivered outside the tracker."""
    c = d.get("completed") or {}
    cs = c.get("cards") or []
    if not cs:
        return "", 0
    kind = lambda x: x.get("kind", "delivered")
    n = sum(1 for x in cs if kind(x) == "delivered")
    a, b = c.get("design_a") or [0, 0], c.get("design_b") or [0, 0]
    o = d.get("initiative", {})
    mine = o.get("by_owner", {}).get(house.get("owner.first"), [0, 0])
    first = min((x["date"] for x in cs if x.get("date")), default="")
    nums = [f"**Design A (source to conformed):** {a[0]} of {a[1]} sources approved.", f"**Design B (published products):** {b[0]} of {b[1]} sources.",
            f"**Your closed cards since {dm(first)}:** {len(cs)}. " + "; ".join(f"{sum(1 for x in cs if kind(x) == k)} {lab.lower()}" for k, lab in DONE_COLS) + ".",
            f"**Still open with you in the initiative:** {plural(mine[0], 'card')}, {mine[1]} h."] + [str(x) for x in c.get("numbers", [])]
    title = f"What you have completed: {plural(n, 'delivery', 'deliveries')}, Design A approved for {a[0]} of {a[1]} sources"
    h = [f'<section id="completed"><h2>{E(title)}</h2>',
         '<p class="why">Only a card that closed with a result counts as a delivery. A card closed by a reorganisation (merged, replaced, out of scope) is shown apart, so the number does not mislead.</p>',
         '<h3>In numbers</h3><ul class="lst">' + "".join(f"<li>{_inline(x)}</li>" for x in nums) + "</ul>",
         '<div class="bd" role="list" aria-label="Your closed cards as a board">']
    for k, lab in DONE_COLS:
        rows = [x for x in cs if kind(x) == k]
        if rows:
            h.append(f'<section class="bcol" role="listitem"><h3>{E(lab)} <span>{len(rows)}</span></h3>'
                     + "".join(_tile(x["key"], x["summary"], today, done=x.get("date"), extra=(f'<div class="bx">{E(x["note"])}</div>' if x.get("note") else "")) for x in rows) + "</section>")
    h.append("</div>")
    if c.get("outside"):
        h.append(f'<h3>Delivered outside {E(house.get("tracker.system", "the tracker"))}</h3><ul class="lst">' + "".join(f"<li>{_inline(str(x))}</li>" for x in c["outside"]) + "</ul>")
    h.append("</section>")
    return "".join(h), n


def lane(d, ep, today):
    """One source as a board: a column per step of the plan, a card per task, coloured by who carries it."""
    cards = [dict(v, k=k) for k, v in d.get("cards", {}).items() if v.get("ep") == ep]
    prog = {i["key"] for i in d.get("issues", []) if i.get("status") == "prog"}
    names = sorted({c["st"] for c in cards if c.get("st")}, key=lambda s: (step_of(s) is None, step_of(s) or 0, s))
    o = ['<div class="bd lane">']
    for s in names:
        rows = sorted([c for c in cards if c.get("st") == s], key=lambda c: (c.get("start") or "9999", int(c["k"].split("-")[1])))
        o.append(f'<section class="bcol"><h3>{E(s)} <span>{len(rows)}</span></h3>'
                 + "".join(_tile(c["k"], c.get("t", ""), today, c.get("end"), who=c.get("owner") or "", prog=c["k"] in prog,
                                 extra=(f'<div class="bx">{int(c["hours"])} h</div>' if c.get("hours") else "")) for c in rows) + "</section>")
    return "".join(o) + "</div>"


def build(d):
    today = day(d["as_of"])
    me = d.get("me", {})
    init, tracker = house.get("initiative.name", "the initiative"), house.get("tracker.system", "the tracker")
    url = house.tracker_url
    off = [(day(a), day(b)) for a, b in me.get("time_off", [])]
    hol = {day(x) for x in me.get("holidays", [])}
    is_off = lambda x: x.weekday() >= 5 or x in hol or any(a <= x <= b for a, b in off)
    cap = me.get("hours_per_week") or house.get("panel.hours_per_week", 40)
    tasks = [i for i in d["issues"] if i.get("type") != "epic"]
    epics = [i for i in d["issues"] if i.get("type") == "epic"]
    due = lambda i: day(i["due"]) if i.get("due") else None
    prog = sorted([i for i in tasks if i["status"] == "prog"], key=lambda i: i.get("due") or "9")
    overdue = sorted([i for i in tasks if due(i) and due(i) < today], key=lambda i: i["due"])
    in7 = [i for i in tasks if due(i) and today <= due(i) <= today + dt.timedelta(days=7)]
    in14 = sorted([i for i in tasks if due(i) and today <= due(i) <= today + dt.timedelta(days=14) and i["status"] != "prog"], key=lambda i: i["due"])
    wme, woth = d.get("waiting_on_me", []), d.get("waiting_on_others", [])
    since = lambda w: dm(w["since"]) if re.match(r"\d{4}-\d\d-\d\d$", str(w.get("since", ""))) else w.get("since", "")
    until = lambda w: dm(w["due"]) if re.match(r"\d{4}-\d\d-\d\d$", str(w.get("due", ""))) else w.get("due", "")

    # ---- today's actions: what is late, then what waits on the owner, then the card in progress that is due first, then what starts soon
    acts = []
    for i in overdue[:1]:
        acts.append((i["key"], f"Close {i['key']} or give it a new date: {short(i, 46)}", f"It was due on {dm(due(i))} and is still {'in progress' if i['status'] == 'prog' else 'open'}. A date in the past makes the weekly report wrong.",
                     "Open the card, write in one line what is missing, then close it or change the date.", url(i["key"])))
    for w in wme[:2]:
        acts.append(("w" + str(len(acts)), w["what"], w.get("why") or f"{w['who']} has been waiting for you since {since(w) or 'a few days ago'}.", w.get("how") or "Answer in one line, or say when you will answer.", w.get("link", "")))
    for i in [x for x in prog if x not in overdue][:2]:
        acts.append((i["key"], f"Move {i['key']} forward: {short(i, 46)}", f"It is in progress and {'due on ' + long_day(due(i)) if due(i) else 'has no date'}.", "Open the card and do the next step that takes two minutes.", url(i["key"])))
    for i in in14[:2]:
        acts.append((i["key"], f"Start {i['key']}: {short(i, 46)}", f"It is due on {long_day(due(i))} and has not started.", "Open the card and write its first step.", url(i["key"])))
    acts = acts[:3]
    num = ["Nothing urgent today", "One action unblocks your work today", "Two actions unblock your work today", "Three actions unblock your work today"][len(acts)]
    actions = "".join(f'<li data-id="{E(k)}"><b class="t">{E(t)}</b><p><strong>Why:</strong> {E(w)}</p><p><strong>First two minutes:</strong> {E(h)}</p>'
                      + (f'<p><a href="{E(u)}">Open</a></p>' if u else "") + '<label><input type="checkbox"> done</label></li>' for k, t, w, h, u in acts)

    # ---- workload per week from the planned window of each card
    wk = lambda x: x - dt.timedelta(days=x.weekday())
    weeks = [wk(today) + dt.timedelta(days=7 * n) for n in range(8)]
    load = {w: 0.0 for w in weeks}
    for i in tasks:
        if not i.get("hours") or not i.get("start") or not i.get("end"):
            continue
        a, b = max(day(i["start"]), today), day(i["end"])
        days = [a + dt.timedelta(days=n) for n in range(max(0, (b - a).days) + 1)]
        days = [x for x in days if not is_off(x)] or [x for x in days if x.weekday() < 5] or [b]
        for x in days:
            if wk(x) in load:
                load[wk(x)] += i["hours"] / len(days)
    capw = {w: round(cap * sum(1 for n in range(5) if not is_off(w + dt.timedelta(days=n))) / 5, 1) for w in weeks}

    F, said = {}, d.get("takeaways", {})
    # a data file may carry its own line under a figure ("takeaways": {figure id: text}); otherwise the line is a reading rule or computed
    fig = lambda fid, spec, take, modes="ait": F.__setitem__(fid, D.figure_block(spec, fid, E(said.get(fid, take)), CAT.why(spec), modes))
    nxt = min([due(i) for i in tasks if due(i) and due(i) >= today], default=None)
    comp_html, n_comp = done_section(d, today)
    a1 = (d.get("completed") or {}).get("design_a") or [0, 0]
    keys = lambda xs: ", ".join(i["key"] for i in xs)[:60]
    fig("kpis", {"type": "kpis", "title": f"Today in numbers: {len(prog)} in progress, {len(overdue)} past the due date" + (f", {n_comp} delivered" if comp_html else ""), "perRow": 3 if comp_html else 4, "items": ([
        {"label": "Completed", "value": n_comp, "tone": "good", "note": f"your deliveries; Design A for {a1[0]} of {a1[1]} sources"}] if comp_html else []) + [
        {"label": "In progress", "value": len(prog), "note": keys(prog)},
        {"label": "Past the due date", "value": len(overdue), "tone": "bad" if overdue else "good", "note": ", ".join(f"{i['key']} ({dm(due(i))})" for i in overdue)[:60] or "none"},
        {"label": "Due in 7 days", "value": len(in7), "tone": "watch" if in7 else "good", "note": keys(in7) or "none"},
        {"label": "Your open cards", "value": len(tasks), "note": "+ " + plural(len(epics), "epic")},
        {"label": "Hours in the plan", "value": round(sum(i.get("hours") or 0 for i in tasks)), "unit": "h", "note": f"{cap} h a week"},
        {"label": "Waiting for you", "value": len(wme), "tone": "watch" if wme else "good", "note": "answers and messages of yours"},
        {"label": "You wait for", "value": len(woth), "note": "answers and approvals"},
        {"label": "Next due date", "value": dm(nxt) if nxt else "—", "note": WD[nxt.weekday()] if nxt else ""}],
        "represents": "the numbers of your day: what moves, what is late, what is due and who waits for whom"},
        "Start with what is late and with who waits for you; the rest follows the plan.")
    th = themes(d)
    names = [t["name"] for t in th]
    hw = [wk(today) + dt.timedelta(days=7 * n) for n in range(10)]
    vals = [[sum(1 for i in tasks if theme(i, th) == t and due(i) and wk(due(i)) == w) for w in hw] for t in names]
    peak = max(((sum(v[n] for v in vals), -n) for n in range(len(hw))), default=(0, 0))
    fig("heat", {"type": "heatmap", "title": f"Due dates per week: the peak is the week of {dm(hw[-peak[1]])}, with {plural(peak[0], 'card')}", "subtitle": "How many of your cards are due in each week, by theme",
                 "rows": names, "cols": [dm(w) for w in hw], "values": vals, "represents": "how many of your cards are due in each of the next ten weeks, by theme"},
        "Dark weeks need preparation: bring forward what depends on nobody else.")
    ms = sorted(d.get("milestones", []), key=lambda m: m["date"])
    ahead = [m for m in ms if day(m["date"]) >= today]
    end = max([day(m["date"]) for m in ms] + [today + dt.timedelta(days=60)]) + dt.timedelta(days=7)
    items = [{"id": f"m{n}", "lane": "plan", "label": m["label"], "start": m["date"], "milestone": True, "kind": "decision"} for n, m in enumerate(ms)]
    items += [{"id": f"o{n}", "lane": "you", "label": "Your time off", "start": a.isoformat(), "end": b.isoformat(), "kind": "env"} for n, (a, b) in enumerate(off) if b >= today]
    if nxt:
        items.append({"id": "nx", "lane": "you", "label": f"Next due date ({plural(sum(1 for i in tasks if due(i) == nxt), 'card')})", "start": nxt.isoformat(), "milestone": True, "kind": "risk"})
    fig("milestones", {"type": "timeline", "title": f"{plural(len(ms), 'milestone')} of the {init}, up to {dm(ms[-1]['date'])}" if ms else "Milestones", "subtitle": "The dates of the plan, and yours",
                       "start": (today - dt.timedelta(days=3)).isoformat(), "end": end.isoformat(), "today": today.isoformat(),
                       "lanes": [{"id": "plan", "label": "Milestones"}, {"id": "you", "label": "You"}], "items": items,
                       "represents": f"the milestones of the {init}, your time off and your next due date on one line of time"},
        f"The next milestone sets the pace: {ahead[0]['label']}, on {long_day(ahead[0]['date'])}." if ahead else "Every milestone of the plan has passed.")
    cols = [("now", "Now", today + dt.timedelta(days=10), "risk"), ("next", "Next", today + dt.timedelta(days=41), "gold"), ("later", "Later", dt.date.max, "env")]
    col_of = lambda x: next(c for c, _, lim, _ in cols if x <= lim)
    ritems, hint = [], {c[0]: 0 for c in cols}
    for n, t in enumerate(names):
        for c, _, _, kd in cols:
            cell = [i for i in tasks if theme(i, th) == t and due(i) and col_of(due(i)) == c]
            hint[c] += len(cell)
            if cell:
                hrs = round(sum(i.get("hours") or 0 for i in cell))
                ritems.append({"id": f"{n}{c}", "lane": str(n), "col": c, "label": plural(len(cell), "card") + (f" · {hrs} h" if hrs else ""), "due": dm(max(due(i) for i in cell)), "kind": kd, "tip": ", ".join(i["key"] for i in cell)[:160]})
    fig("nnl", {"type": "roadmap", "title": f"Now, next, later: {plural(hint['now'], 'card')} due in the next 10 days", "subtitle": f"Now = up to {dm(cols[0][2])} · Next = up to {dm(cols[1][2])} · Later = the rest",
                "columns": [{"id": c, "label": lab, "hint": plural(hint[c], "card"), "kind": kd} for c, lab, _, kd in cols],
                "lanes": [{"id": str(n), "label": t} for n, t in enumerate(names)], "items": ritems,
                "represents": "your cards grouped by theme and by how soon they are due"},
        "What is in Now fits in the coming days; what is in Next has to start before it is due.")
    kc = []
    for i in overdue[:3]:
        kc.append({"id": "v" + i["key"], "col": "you", "tag": i["key"], "label": short(i, 44), "sub": f"was due {dm(due(i))}", "kind": "risk", "link": url(i["key"])})
    for n, w in enumerate(wme[:3]):
        kc.append({"id": f"w{n}", "col": "you", "tag": w["who"][:14], "label": w["what"][:60], "sub": f"since {since(w)}", "kind": "risk"})
    for i in prog[:5]:
        kc.append({"id": "p" + i["key"], "col": "doing", "tag": i["key"], "label": short(i, 44), "sub": f"due {dm(due(i))}" if due(i) else "no date", "kind": "consumer", "link": url(i["key"])})
    for i in in14[:5]:
        kc.append({"id": "b" + i["key"], "col": "soon", "tag": i["key"], "label": short(i, 44), "sub": f"due {dm(due(i))}", "kind": "gold", "link": url(i["key"])})
    for n, w in enumerate(woth[:4]):
        kc.append({"id": f"o{n}", "col": "others", "tag": w["who"][:14], "label": w["what"][:60], "sub": f"by {until(w)}" if w.get("due") else f"since {since(w)}", "kind": "env"})
    n_you = sum(1 for c in kc if c["col"] == "you")
    fig("kanban", {"type": "kanban", "title": f"Your board: {n_you} waiting for you, {len(prog)} in progress, {len(woth)} with others", "subtitle": "Your cards and the open points from conversations, by situation",
                   "columns": [{"id": "you", "label": "Waiting for you", "hint": "do these first", "kind": "risk"}, {"id": "doing", "label": "In progress", "hint": "finish before you open another", "kind": "consumer"},
                               {"id": "soon", "label": "Next 14 days", "hint": "not started yet", "kind": "gold"}, {"id": "others", "label": "You wait for", "hint": "ask on the date", "kind": "env"}],
                   "cards": kc, "represents": "what waits for you, what moves, what comes next and what depends on others"},
        "One column at a time, from left to right.")
    ag = sorted(d.get("agenda", []), key=lambda a: (a["date"], a["start"]))
    days5, x = [], today
    while len(days5) < 5:
        if x.weekday() < 5:
            days5.append(x)
        x += dt.timedelta(days=1)
    mins = lambda a: (int(a["end"][:2]) * 60 + int(a["end"][3:5])) - (int(a["start"][:2]) * 60 + int(a["start"][3:5]))
    hrs5 = [round(sum(mins(a) for a in ag if day(a["date"]) == x) / 60, 1) for x in days5]
    free = [WD[x.weekday()] for x, h in zip(days5, hrs5) if not h]
    fig("agenda", {"type": "chart", "mode": "bar", "title": f"Meetings in the next 5 working days: {sum(1 for a in ag if day(a['date']) in days5)}", "subtitle": "Hours of meetings per day",
                   "x": [f"{WD[x.weekday()][:3]} {dm(x)}" for x in days5], "series": [{"name": "hours of meetings", "values": hrs5}],
                   "y": {"label": "hours"}, "height": 220, "width": 560, "represents": "how many hours of meetings there are on each of the next five working days"},
        (f"No meeting on {' and '.join(free)}: keep that time for design work." if free else f"The lightest day is {WD[days5[hrs5.index(min(hrs5))].weekday()]}: keep its free hours for design work."))
    over = [w for w in weeks if load[w] > capw[w] + 0.5]
    top = round(max(load.values()))
    fig("load", {"type": "chart", "mode": "line", "title": (f"Load: {len(over)} of the next 8 weeks {'goes' if len(over) == 1 else 'go'} over your hours; the peak is {top} h" if over else f"Load: the peak is {top} h and fits in your hours"),
                 "subtitle": "Hours of your cards in the plan, and the hours you have, per week", "x": [dm(w) for w in weeks],
                 "series": [{"name": "in the plan", "values": [round(load[w], 1) for w in weeks]}, {"name": "available", "values": [capw[w] for w in weeks]}],
                 "y": {"label": "hours"}, "height": 260, "represents": "the hours planned on your cards against the hours you have in each of the next eight weeks"},
        "Where the line of the plan goes above the hours available, something has to move to another week or to another person.")
    fig("bullet", {"type": "bullet", "title": "This week and the next two: plan against capacity", "subtitle": "Mark = hours available in the week · bands: light / full / over",
                   "rows": [{"label": f"Week of {dm(w)}", "note": f"{round(load[w])} h in the plan · {capw[w]:g} h available", "value": round(load[w], 1), "target": capw[w] or 0.1,
                             "ranges": [round(0.6 * cap, 1), cap, round(1.4 * cap, 1)], "max": round(1.6 * cap), "unit": "h"} for w in weeks[:3]],
                   "represents": "the planned hours of the next three weeks against the hours available"},
        "A bar that passes the mark is work that does not fit in the week.")
    sp = d.get("sources_progress", [])
    idle = [s["name"] for s in sp if not s.get("doing")]
    fig("sources", {"type": "progress", "title": f"Sources of the {init}: {sum(1 for s in sp if s.get('doing'))} of {len(sp)} with a card in progress", "subtitle": "Cards done, in progress and in total, per source",
                    "items": [{"id": s["id"], "tag": s["id"], "label": s["name"], "sub": s.get("sub", ""), "done": s.get("done", 0), "doing": s.get("doing", 0), "total": s["total"], "rag": s.get("rag", "g"),
                               "due": s.get("next_due", "—"), "tip": f"{s['name']}: {s.get('done', 0)} done, {s.get('doing', 0)} in progress, of {s['total']}"} for s in sp],
                    "represents": f"how far each source of the {init} is, by the cards of the plan"},
        (f"No card in progress on {', '.join(idle)}: check whether it is waiting or forgotten." if idle else "Every source has a card in progress."))
    st, cards = d.get("steps") or steps(), d.get("cards", {})
    low = [s.lower() for s in st]
    grid = [[sum(1 for c in cards.values() if c.get("ep") == s["id"] and (c.get("st") or "").lower() == n) for n in low] for s in sp]
    if sp and st:
        fig("ladder", {"type": "heatmap", "title": f"Open cards per source and step: {sum(map(sum, grid))} across {plural(len(sp), 'source')}", "subtitle": "The steps every source takes, from first to last · number = cards still open in that step",
                       "rows": [s["name"] for s in sp], "cols": st, "values": grid, "represents": "how many open cards each source has in each step of the path"},
            "Every source takes the same steps; the column on the left unblocks the others.")
    else:
        F["ladder"] = ""
    o = d.get("initiative", {})
    by = o.get("by_owner", {})
    loose = by.get(NOBODY, [0])[0]
    fig("owners", {"type": "chart", "mode": "donut", "title": f"{plural(o.get('cards', 0), 'card')} in the plan: {by.get(house.get('owner.first'), [0])[0]} are yours", "x": list(by), "series": [{"name": "cards", "values": [v[0] for v in by.values()]}],
                   "unit": "cards", "width": 520, "represents": f"the cards of the {init} divided by owner"},
        f"{plural(loose, 'card has', 'cards have')} no owner yet: give each one a name before its step starts." if loose else "Every card has an owner.")
    moving, closed = o.get("in_progress", 0), o.get("done", 0)                     # "cards" counts the open ones; a stage holds everything that reached it
    whole = o.get("cards", 0) + closed
    fig("funnel", {"type": "funnel", "title": f"From plan to done: {moving} in progress, {closed} done", "stages": [
        {"label": "cards in the plan", "value": whole, "note": f"{o.get('hours', 0)} h still open"}, {"label": "with an owner", "value": whole - loose, "note": ""},
        {"label": "started", "value": moving + closed, "note": f"{moving} in progress"}, {"label": "done", "value": closed, "note": ""}],
        "represents": f"how many cards of the {init} have an owner, were started and are done"},
        "The funnel fills from the first step of the plan.")
    pp = d.get("people") or [{**p, "ring": 2} for p in house.people()]
    rings = [(1, "Decide or approve"), (2, "Build, support or check")]
    F["people"] = ('<div class="tw"><table><thead><tr><th>Person</th><th>Role</th><th>Ask them about</th></tr></thead><tbody>'
                   + "".join(f'<tr class="grp"><th colspan="3">{E(lab)} · {sum(1 for p in pp if p.get("ring") == r)}</th></tr>'
                             + "".join(f'<tr><td><strong>{E(p["name"])}</strong></td><td>{E(p.get("role", ""))}</td><td>{E(p.get("ask", ""))}</td></tr>' for p in pp if p.get("ring") == r) for r, lab in rings)
                   + "</tbody></table></div>")

    lst = lambda rows: "".join(rows) or "<li>Nothing here today.</li>"
    wait_me = lst([f'<li><b>{E(w["what"])}</b><small>{E(w["who"])} · since {E(since(w))}' + (f' · {E(w["how"])}' if w.get("how") else "") + "</small></li>" for w in wme])
    wait_o = lst([f'<li><b>{E(w["what"])}</b><small>{E(w["who"])} · ' + (f'by {E(until(w))}' if w.get("due") else f'since {E(since(w))}') + "</small></li>" for w in woth])
    agenda = []
    for a in ag:
        x = day(a["date"])
        if today <= x <= today + dt.timedelta(days=8):
            agenda.append(f'<li><span class="day">{E(WD[x.weekday()])} {dm(x)}</span> · {E(a["start"])}–{E(a["end"])} · <b>{E(a["title"])}</b>' + (f'<small>{E(a["note"])}</small>' if a.get("note") else "") + "</li>")
    side = [f'<div><span class="big">{len(prog)}</span><small>cards in progress</small></div>']
    if comp_html:
        side.append(f'<div class="row"><strong>Completed</strong><small>{E(plural(n_comp, "delivery", "deliveries"))} of yours; Design A approved for {a1[0]} of {a1[1]} sources</small></div>')
    if nxt:
        side.append(f'<div class="row"><strong>Next due date</strong><small>{E(long_day(nxt))}: {E(", ".join(i["key"] for i in tasks if due(i) == nxt)[:70])}</small></div>')
    if ahead:
        side.append(f'<div class="row"><strong>Next milestone</strong><small>{E(long_day(ahead[0]["date"]))} {day(ahead[0]["date"]).year}: {E(ahead[0]["label"])}</small></div>')
    for a, b in off:
        if b >= today:
            side.append(f'<div class="row"><strong>Your time off</strong><small>{dm(a)} to {dm(b)}</small></div>')
    stale, ch = d.get("stale", []), d.get("changes", [])
    rep = {"DATE_LONG": E(f"{long_day(today)} {today.year}"), "UPDATED": E(d.get("updated", "")), "SOURCES": E(", ".join(d.get("sources", []))),
           "STALE": (f'<div class="note"><strong>Take note:</strong> these could not be read today: {E(", ".join(stale))}. Those parts show the last known data.</div>' if stale else ""),
           "H1": E(num), "ACTIONS": actions or '<li data-id="none"><b class="t">Follow the plan of the week</b><p>Nothing is late and nobody waits for you.</p></li>', "SIDE": "".join(side),
           "CHANGES": ('<h3>What changed since the last run</h3><ul class="lst">' + "".join(f"<li>{E(c)}</li>" for c in ch) + "</ul>") if ch else "",
           "H2_DEADLINES": E(f"Your due dates: {len(overdue)} late, {len(in7)} in the next 7 days"),
           "H2_BOARD": E(f"Your board: {plural(len(wme), 'open point')} waiting for you"), "H2_WEEK": E(f"Your week: {plural(len(agenda), 'meeting')} in the coming days"),
           "H2_LOAD": "Load: the plan against your hours", "HOURS": E(f"{cap:g}"), "H2_SOURCES": E(f"Sources: {len(sp)} in the {init}"),
           "H2_INITIATIVE": E(f"The {init} in numbers: {plural(o.get('cards', 0), 'card')}, {o.get('hours', 0)} h"),
           "WAIT_ME": wait_me, "WAIT_OTHERS": wait_o, "AGENDA": lst(agenda), "SOPAV_CSS": D._BOARD_CSS + D._ANIM_CSS, "SOPAV_JS": D._SOPAV_JS, "DAY_JSON": json.dumps(d["as_of"])}
    global _LANE
    _LANE = lambda ep: lane(d, ep, today)
    texts = {x["id"]: x for x in d.get("sections", [])}
    if d.get("people_reading"):
        texts["people_txt"] = people_section(d["people_reading"])
    if d.get("meetings"):
        ra, rb = meetings_sections(d["meetings"])
        texts["meetings"] = ra
        if rb:
            texts["room"] = rb
    texts.setdefault("artifacts", {"id": "artifacts", "title": "Where everything is"})
    for sid in LONG_IDS:
        rep["LONG:" + sid] = long_html(texts[sid]) if sid in texts else ""
    import guard  # noqa: E402  which artifacts are updated and which are not
    rep["LONG:artifacts"] = re.sub(r"(</h2>)", lambda m: m.group(1) + guard.block(d), rep["LONG:artifacts"], count=1)
    rep["MYCARDS"] = my_cards(d, today)
    rep["COMPLETED"] = comp_html
    rep["NAV_COMPLETED"] = '<a href="#completed">Completed</a>' if comp_html else ""
    rep["TOC_COMPLETED"] = '<li><a href="#completed">What you have completed</a></li>' if comp_html else ""
    rep["WORDS"] = str(sum(len(re.sub(r"<[^>]+>", " ", v).split()) for k, v in rep.items() if k.startswith("LONG:")))
    with open(os.path.join(HERE, "panel_template.html"), encoding="utf-8") as f:
        h = house.fill(f.read())
    left = re.findall(r"\[\[[a-z_.0-9]+\]\]", h)
    assert not left, f"names the house profile does not have: {left}"
    for k, v in {**rep, **{"FIG:" + k: v for k, v in F.items()}}.items():
        h = h.replace("{{" + k + "}}", v)
    left = re.findall(r"\{\{[A-Za-z_:0-9]+\}\}", h)
    assert not left, left
    return h


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as src:
        data = json.load(src)
    out = build(data)
    import oxkit  # noqa: E402  the shared visual layer and the day-by-day history
    oxkit.roll_days(data)
    out = oxkit.apply_panel(out, data)
    import mirror  # noqa: E402  the mirror opens the page: am I doing well, what do people think, what next
    out = mirror.apply(out, data)
    import pgskin  # noqa: E402  icons, colour by meaning and one family of cards; no text changes
    out = pgskin.skin(out, "panel")
    dump(data, sys.argv[1])
    with open(sys.argv[2], "w", encoding="utf-8") as dst:
        dst.write(out)
    n_fig = out.count('class="sopa-fig')
    print(f"panel: {len(out) // 1024} KB, {n_fig} figures -> {sys.argv[2]}")
