#!/usr/bin/env python3
"""The mirror: the part of the personal panel that answers "am I doing good work, what do people think, what comes next?".

Everything it draws comes from two blocks of data.json:
    log      every dated act of a person towards the owner (or that the owner watched), since the first day; never cut:
             {id, date, who, where, fact, tone -2..+2, reading, act, sought, to_me 0|1}
    mirror   verdict, authority ladder, share of speech, decisions, lenses, what nobody said, evidence vault
The schema is in README.md beside this file.

One rule for the eye: colour = tone, in every figure. One rule for honesty: what can be counted is marked "fact", what is
interpretation is marked "reading", with its confidence; there is no overall score. Personal: the meeting mode hides it."""
import datetime as dt
import json
import os
import re

from common import D, E, HERE, MO, dm, house, long_day, plural

ACTS = [("decides", "Hands you a decision", "gavel"), ("praises", "Praises", "star"), ("supports", "Supports or guides", "people"), ("seeks", "Comes to you", "search"), ("negotiates", "Negotiates", "scale"), ("limits", "Corrects or sets a limit", "no")]
SOUGHT = [("decision", "Your decision"), ("review", "Your technical review"), ("plan", "The plan and who does what"), ("text", "A text or a document of yours"), ("clarity", "To understand what is needed")]
TONE = {2: "strong support", 1: "positive", 0: "neutral", -1: "cool, or setting a limit", -2: "hostile"}
# words of a stance -> position on the scale, first match wins
STANCES = [("against", 0), ("critical", 1), ("leaning", 2.5), ("neutral", 2), ("undecided", 2), ("growing", 3.4), ("at times", 3), ("collaborat", 3), ("support", 4), ("ally", 4)]
SCALE = ["Against", "Critical", "Undecided", "Supports at times", "Supports"]
BAND = {"high": .28, "medium to high": .42, "medium": .6, "low": 1.05}
LADDER = ["You hear what was decided", "You are heard before the decision", "People ask you first", "You decide in your own area", "Your decision changes the plan", "What you decided runs, and others build on it"]
ANCHORS = ["Not visible yet", "First signs", "Seen more than once", "Solid", "Others learn from it"]
WE = lambda x: ' we' if D(x).weekday() > 4 else ''
ico = lambda n, c="": f'<svg class="mi-i {c}" viewBox="0 0 24 24" aria-hidden="true"><use href="#i-{n}"/></svg>'
QUOTE = re.compile(r'"([^"]{6,})"')


def act_of(e):
    """Default act for a new line that came without one."""
    t = e.get("tone", 0)
    return e.get("act") or ("praises" if t >= 2 else "supports" if t == 1 else "limits" if t < 0 else "context")


def merge(prev, notes):
    """The log grows and is never cut; the lists of the mirror grow; its written parts are replaced only when the notes bring them."""
    log = [dict(x) for x in prev.get("log", [])]
    if not log and not notes.get("log"):          # first run on a data file without a log: start from the people section
        for q in (prev.get("people_reading") or {}).get("people", []):
            for x in q.get("log", []):
                log.append({"who": q["name"].split()[0], **{k: x.get(k, "") for k in ("date", "where", "fact", "reading")}, "tone": x.get("tone", 0), "act": act_of(x), "sought": "", "to_me": 1})
    seen = {(x["who"], x["date"], x["fact"][:60]) for x in log}
    for x in notes.get("log", []) + notes.get("readings_new", []):
        q = x.get("who") or x["name"].split()[0]
        k = (q, x["date"], x["fact"][:60])
        if k in seen:
            continue
        seen.add(k)
        log.append({"who": q, "date": x["date"], "where": x.get("where", ""), "fact": x["fact"], "tone": x.get("tone", 0), "reading": x.get("reading", ""), "act": act_of(x), "sought": x.get("sought", ""), "to_me": x.get("to_me", 1), **{k: x[k] for k in ("person", "quote") if x.get(k)}})
    log.sort(key=lambda e: (e["date"], e["who"]))
    for i, e in enumerate(log):
        e["id"] = f"r{i + 1:03d}"
    mir = json.loads(json.dumps(prev.get("mirror", {})))
    for k, v in notes.get("mirror", {}).items():
        if k in ("ladder", "voice", "decisions", "vault", "milestones_done") and mir.get(k):
            have = {json.dumps(x, sort_keys=True, ensure_ascii=False) for x in mir[k]}
            mir[k] += [x for x in v if json.dumps(x, sort_keys=True, ensure_ascii=False) not in have]
        elif k == "lenses" and mir.get(k):
            by = {x["id"]: x for x in mir[k]}
            for x in v:
                by[x["id"]] = {**by.get(x["id"], {}), **x}
            mir[k] = list(by.values())
        else:
            mir[k] = v
    return log, mir


# ---------------------------------------------------------------- figures (static HTML first, so the page reads without script)
def _spark(vals, colour, step=False, lo=0, hi=None):
    if not vals:
        return ""
    hi = max(max(vals), 1) if hi is None else hi
    W, H, n = 360, 54, len(vals)
    X = lambda i: 4 + (W - 14) * (i / (n - 1) if n > 1 else 1)
    Y = lambda v: H - 6 - (H - 14) * (v - lo) / ((hi - lo) or 1)
    p = f"M{X(0):.1f} {Y(vals[0]):.1f}"
    for i in range(1, n):
        p += (f" H{X(i):.1f}" if step else "") + (f" V{Y(vals[i]):.1f}" if step else f" L{X(i):.1f} {Y(vals[i]):.1f}")
    return (f'<svg class="mi-sp" viewBox="0 0 {W} {H}" aria-hidden="true"><path d="{p} V{H - 4} H{X(0):.1f}Z" fill="{colour}" opacity=".12"/><path d="{p}" class="mi-draw" pathLength="1" fill="none" stroke="{colour}" stroke-width="2.4" stroke-linejoin="round"/>'
            f'<circle cx="{X(n - 1):.1f}" cy="{Y(vals[-1]):.1f}" r="4.5" fill="{colour}" class="mi-pulse"/></svg>')


def _days(a, b):
    a, b = D(a), D(b)
    return [(a + dt.timedelta(days=i)).isoformat() for i in range((b - a).days + 1)]


def _delivered(d):
    return [c for c in (d.get("completed") or {}).get("cards", []) if c.get("kind", "delivered") == "delivered" and c.get("date")]


def _measures(d, log, mir, first):
    """Six instruments: four can be counted, two are readings; each says what good looks like."""
    today = d["as_of"]
    days = _days(first, today)
    cards = _delivered(d)
    dl = sorted(c["date"] for c in cards)
    dec = mir.get("decisions", [])
    de = sorted(x["d"] for x in dec)
    notyet = sum(1 for x in dec if str(x.get("v", "")).lower() in ("no", "not yet"))
    cum = lambda ds: [sum(1 for x in ds if x <= day) for day in days]
    lad = sorted(mir.get("ladder", []), key=lambda x: x["d"])
    lvl = [max([x["n"] for x in lad if x["d"] <= day][-1:] or [0]) for day in days]
    voice = mir.get("voice", [])
    ok = sum(1 for v in voice if v["p"] >= 100 / v["n"])
    wk = {}
    for r in log:
        if r.get("to_me"):
            wk.setdefault((D(r["date"]) - dt.timedelta(days=D(r["date"]).weekday())).isoformat(), []).append(r["tone"])
    ton = [round(sum(v) / len(v), 2) for _, v in sorted(wk.items())]
    live = mir.get("live") or {"v": 0, "of": len(d.get("sources_progress", [])) or 1, "s": "sources in use"}
    n_you = sum(1 for r in log if r.get("to_me"))
    best = max(set(dl), key=lambda x: (dl.count(x), x)) if dl else ""
    ahead = next((m for m in sorted(d.get("milestones", []), key=lambda m: m["date"]) if m["date"] >= today), None)
    scale = mir.get("scale") or LADDER
    return [
        dict(k="step", ic="stairs", t="Authority", v=f"{lvl[-1]} of {len(scale)}", s=scale[max(0, lvl[-1] - 1)], sp=_spark(lvl, "#5EEAD4", True, 0, len(scale)), tag="reading", good="Good is not to go down. The last step rests on results, not on talk.",
             rows=[[x["d"], x["t"] + ". " + x["f"], f"step {x['n']}"] for x in reversed(lad)]),
        dict(k="decisions", ic="gavel", t="Your decisions", v=str(len(de)), s=(f"recorded since {dm(de[0])}" if de else "none recorded yet") + (f"; {notyet} of them said no, or not yet" if notyet else ""), sp=_spark(cum(de), "#5EEAD4", True), tag="fact", good="Good is to decide something every week and, at times, to say no and give the reason.",
             rows=[[x["d"], x["t"], x["v"]] for x in sorted(dec, key=lambda x: x["d"], reverse=True)]),
        dict(k="deliveries", ic="trophy", t="Deliveries", v=str(len(dl)), s="cards that delivered something", sp=_spark(cum(dl), "#5EEAD4", True), tag="fact", good="Good is a line that grows in small steps." + (f" The fullest day was {dm(best)}, with {plural(dl.count(best), 'card')}." if best else ""),
             rows=[[c["date"], (c["key"] + " · " + c.get("summary", "")).strip(" ·"), ""] for c in sorted(cards, key=lambda c: c["date"], reverse=True)]),
        dict(k="live", ic="rocket", t="Sources in use", v=f"{live['v']} of {live['of']}", s=live["s"], sp=_spark([0] * 6 + [live["v"]], "#8d98a0", True, 0, live["of"]), tag="fact", good="This is the number the plan is for." + (f" The next milestone is on {long_day(ahead['date'])}: {ahead['label']}." if ahead else ""),
             rows=live.get("rows", [])),
        dict(k="voice", ic="megaphone", t="Share of speech", v=f"{ok} of {len(voice)}", s="meetings where you spoke an equal share or more", sp=_spark([v["p"] for v in voice], "#5EEAD4", False, 0, max([40] + [v["p"] for v in voice])), tag="fact", good="Good is not to speak more everywhere. It is to lead when the subject is yours.",
             rows=[[v["d"], f"{v['r']}: {v['p']}% of the words, {v['n']} people. {v['o']}", "above" if v["p"] >= 100 / v["n"] else "below"] for v in reversed(voice)]),
        dict(k="tone", ic="chat", t="Tone with you", v=("+" if ton and ton[-1] > 0 else "") + (f"{ton[-1]:.1f}" if ton else "0"), s=f"average of the week, from -2 to +2; {plural(n_you, 'act')} addressed to you so far", sp=_spark(ton, "#5EEAD4", False, -2, 2), tag="reading", good="Good is to stay above zero over many acts. A high average over few acts says little.", rows=[]),
    ]


HERO = """<svg viewBox="0 0 1200 380" role="img" aria-label="A mirror that shows a ladder: the steps reached are lit, the next ones are not">
<defs><linearGradient id="mhs" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#141b3a"/><stop offset=".62" stop-color="#2a1f3d"/><stop offset="1" stop-color="#3a2a33"/></linearGradient>
<linearGradient id="mhg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0f2d33"/><stop offset="1" stop-color="#152042"/></linearGradient><clipPath id="mhc"><ellipse cx="600" cy="190" rx="236" ry="150"/></clipPath></defs>
<rect width="1200" height="380" fill="url(#mhs)"/>%s
<ellipse cx="600" cy="190" rx="252" ry="166" fill="none" stroke="#f6c177" stroke-width="3" opacity=".9"/><ellipse cx="600" cy="190" rx="236" ry="150" fill="url(#mhg)" stroke="#5EEAD4" stroke-width="2"/>
<g clip-path="url(#mhc)">%s<path class="mi-glint" d="M330 60 L420 20 L300 360 L210 380Z" fill="#fff" opacity=".07"/></g>%s
<path d="M0 350 Q300 326 600 344 T1200 336 V380 H0Z" fill="#16211c"/></svg>"""


def _hero(level):
    import random
    rnd = random.Random(7)
    stars = "".join(f'<circle class="mi-tw" style="animation-delay:{rnd.random() * 3:.1f}s" cx="{rnd.randint(10, 1190)}" cy="{rnd.randint(8, 250)}" r="{rnd.choice([1, 1.3, 1.8])}" fill="#cbd5e1"/>' for _ in range(46))
    st = ""
    for i in range(6):
        x, h = 456 + i * 48, 30 + i * 26
        on = i < level
        fill, cls, dash = ("#5EEAD4", "mi-rise", "") if on else ("none", "mi-tw", ' stroke-dasharray="5 5"')
        st += (f'<rect x="{x}" y="{306 - h}" width="42" height="{h}" rx="6" fill="{fill}" opacity="{.28 + i * .12 if on else 1}" stroke="#5EEAD4" stroke-width="1.6"{dash} class="{cls}" style="animation-delay:{i * .12:.2f}s"/>')
    px, py = 456 + (level - 1) * 48 + 21, 306 - (30 + (level - 1) * 26)
    st += f'<g class="mi-bob"><circle cx="{px}" cy="{py - 40}" r="10" fill="none" stroke="#f472b6" stroke-width="3"/><path d="M{px - 16} {py - 6} q0 -20 16 -20 q16 0 16 20" fill="none" stroke="#f472b6" stroke-width="3" stroke-linecap="round"/></g>'
    lens = ""
    for i, (x, y, r, ic, c) in enumerate([(150, 120, 40, "brief", "#8fd3ff"), (92, 238, 32, "building", "#A78BFA"), (252, 236, 34, "charter", "#5EEAD4"), (1046, 118, 40, "people", "#f472b6"), (1110, 236, 32, "alert", "#f6c177"), (948, 238, 34, "shield", "#8fd3ff")]):
        lens += f'<g class="mi-bob" style="animation-delay:{i * .5}s"><circle cx="{x}" cy="{y}" r="{r}" fill="#0f1419" stroke="{c}" stroke-width="2.4"/><path d="M{x + r * .72:.0f} {y + r * .72:.0f} l{r * .5:.0f} {r * .5:.0f}" stroke="{c}" stroke-width="6" stroke-linecap="round"/><svg x="{x - 15}" y="{y - 15}" width="30" height="30" viewBox="0 0 24 24" style="color:{c}"><use href="#i-{ic}"/></svg></g>'
    return HERO % (stars, st, lens)


def _stance(q):
    p, c = q.get("stance", "").lower(), q.get("confidence", "low").lower()
    pos = next((v for k, v in STANCES if k in p), 2)
    return pos, BAND.get(c, BAND["medium"])


def lower1(t):
    """The first letter in lower case, for a sentence that goes on after a colon; a name keeps its capital."""
    names = [house.get("platform.name"), house.get("company.short"), house.get("initiative.name")] + house.source_names() + house.first_names()
    return t if t[1:2].isupper() or any(n and t.startswith(n) for n in names) else t[:1].lower() + t[1:]


def sections(d):
    """The six sections as one HTML string, and the data the script needs."""
    log, mir = d["log"], d["mirror"]
    first, today = log[0]["date"], d["as_of"]
    you = [r for r in log if r.get("to_me")]
    v, now = mir["verdict"], mir["now"]
    lad = sorted(mir["ladder"], key=lambda x: x["d"])
    lvl = lad[-1]["n"]
    scale = mir.get("scale") or LADDER
    ms = _measures(d, log, mir, first)
    read = lambda key, label="Read it all": f'<button type="button" class="mi-read" data-read="{key}">{ico("book")}{label}</button>'
    head = lambda q, a, key, tag="fact": f'<header class="mi-h"><div><p class="mi-q">{E(q)}</p><h3>{E(a)}</h3></div><div class="mi-hr"><span class="mi-tag {tag}">{tag}</span>{read(key)}</div></header>'
    how = lambda t: f'<p class="mi-how"><b>How to read:</b> {E(t)}</p>'
    count = {}
    for r in log:
        count[r["who"]] = count.get(r["who"], 0) + 1
    names = sorted(count, key=lambda n: -count[n])
    full = {q["name"].split()[0]: q for q in (d.get("people_reading") or {}).get("people", [])}
    last_ms = max(d.get("milestones", []), key=lambda m: m["date"], default=None)

    mini = '<ul class="mi-mini">' + "".join(f'<li><a href="#lenses" data-lens="{x["id"]}">{ico(x["ic"])}<span><b>{E(x["name"])}</b>{E(x["v"])}</span></a></li>' for x in mir["lenses"]) + "</ul>"
    ch = d.get("changes", [])                         # the page opens with what changed since the last run
    cut = lambda t, n: t if len(t) <= n else t[:n].rsplit(" ", 1)[0].rstrip(",;:") + "…"
    more = read("rec", "Read " + ("the change" if len(ch) == 1 else f"all {len(ch)} changes"))
    rec = (f'<div class="mi-rec"><header><p class="mi-q">What changed since the last run · {E(d.get("updated", ""))}</p>{more}</header><ol>' + "".join(f"<li>{E(cut(c, 150))}</li>" for c in ch[:4]) + "</ol></div>") if ch else ""
    # ---- 1. the answer on one screen
    s1 = [f'<section id="mirror" class="mi pers"><div class="mi-hero">{_hero(lvl)}</div>{rec}',
          f'<h2>Are you doing well?</h2><div class="mi-ver"><div><p class="mi-big">{E(v["t"])}</p><p class="mi-sub">{E(v["s"])}</p><p>{E(v["why"])}</p><p class="mi-mut"><b>Confidence: {E(v["confidence"])}.</b> What would change this answer: {E(lower1(v["would_change"]))}</p>{mini}</div>',
          f'<div class="mi-now"><p class="mi-q">Now</p><p class="mi-nt">{E(now["t"])}</p><p>{E(now["s"])}</p><ol>' + "".join(f'<li><b>{E(a)}</b><span>{E(b)}</span><em>{E(c)}</em></li>' for a, b, c in now["steps"]) + "</ol></div></div>",
          '<h3 class="mi-t">Six instruments, from the first day to today</h3><p class="mi-mut">Click an instrument to read every entry behind it.</p><div class="mi-ins">'
          + "".join(f'<button type="button" class="mi-in" data-read="m-{m["k"]}"><span class="mi-inh">{ico(m["ic"])}<b>{E(m["t"])}</b><i class="mi-tag {m["tag"]}">{m["tag"]}</i></span><span class="mi-v">{E(m["v"])}</span><span class="mi-s">{E(m["s"])}</span>{m["sp"]}<span class="mi-g">{E(m["good"])}</span></button>' for m in ms) + "</div>"]
    nx = mir.get("ladder_next")
    steps = "".join(f'<li class="mi-st{" now" if i == len(lad) - 1 else ""}" style="--n:{x["n"]};--dl:{i * 90}ms"><button type="button" data-step="{i}"><time>{dm(x["d"])}</time><b>{E(x["t"])}</b><span>{E(x["q"])}</span></button><i><u>{x["n"]}</u></i></li>' for i, x in enumerate(lad))
    if nx:
        steps += f'<li class="mi-st fut" style="--n:{nx["n"]}"><div><time>next</time><b>{E(nx["t"])}</b><span>{E(nx["f"])}</span></div><i><u>{nx["n"]}</u></i></li>'
    span = (D(today) - D(first)).days
    moved = f"You went from step {lad[0]['n']} to step {lvl} in {plural(span, 'day')}" if lvl != lad[0]["n"] else f"You are on step {lvl}, as on the first day"
    moved += ". Next: " + lower1(nx["t"]) if nx else ""
    s1.append(f'<div class="mi-fig" id="f-ladder">{head("How much room have you gained?", moved, "ladder", "reading")}<ol class="mi-stairs">{steps}</ol>'
              '<ol class="mi-scale">' + "".join(f"<li><b>{i + 1}</b> {E(t)}</li>" for i, t in enumerate(scale)) + f'</ol>{how("each column is a day on which your room moved or was tested; the height is the step. Click to read what was said.")}</div></section>')

    # ---- 2. who said what
    dd = _days(first, today)
    cell = {}
    for r in log:
        cell.setdefault((r["who"], r["date"]), []).append(r)
    mcol = lambda rs: round(sum(r["tone"] for r in rs) / len(rs))
    hd = lambda i, x: f'{D(x).day}<small>{MO[D(x).month - 1][:3]}</small>' if i == 0 or D(x).day == 1 else str(D(x).day)
    heat = f'<div class="mi-heat" style="--c:{len(dd)}"><span class="hd"></span>' + "".join(f'<span class="hd{WE(x)}">{hd(i, x)}</span>' for i, x in enumerate(dd))
    for n in names:
        heat += f'<button type="button" class="nm" data-who="{E(n)}">{E(n)}<small>{count[n]}</small></button>'
        for x in dd:
            rs = cell.get((n, x))
            heat += (f'<button type="button" class="c t{mcol(rs)}" data-cell="{E(n)}|{x}" aria-label="{E(n)}, {dm(x)}: {plural(len(rs), "entry", "entries")}, tone {TONE[mcol(rs)]}">{len(rs)}</button>' if rs else f'<span class="c{WE(x)}"></span>')
    heat += "</div>"
    big = max(cell.items(), key=lambda kv: len(kv[1]))
    last7 = sum(1 for r in log if r["date"] >= (D(today) - dt.timedelta(days=6)).isoformat())
    praise = [r for r in log if r["act"] == "praises"]
    topn = max(names, key=lambda n: sum(1 for r in praise if r["who"] == n))
    ntop, npr = sum(1 for r in praise if r["who"] == topn), len({r["who"] for r in praise})
    praise_t = "No praise is recorded yet" if not praise else plural(len(praise), "entry", "entries") + f" of praise, from {plural(npr, 'person or group', 'people or groups')}" + (f"; {ntop} of them from {topn}" if npr > 1 and ntop / len(praise) > 1 / npr else "")
    mat = '<div class="mi-sc"><table class="mi-mat"><thead><tr><th></th>' + "".join(f'<th>{ico(i)}<span>{E(l)}</span></th>' for _, l, i in ACTS) + "</tr></thead><tbody>"
    for n in names:
        row = [[r for r in log if r["who"] == n and r["act"] == a] for a, _, _ in ACTS]
        if any(row):
            mat += f"<tr><th>{E(n)}</th>" + "".join((f'<td><button type="button" class="t{mcol(rs)}" style="--k:{len(rs)}" data-act="{E(n)}|{a}" aria-label="{E(n)}, {E(l)}: {len(rs)}">{len(rs)}</button></td>' if rs else "<td></td>") for rs, (a, l, _) in zip(row, ACTS)) + "</tr>"
    mat += "<tr class='tot'><th>Total</th>" + "".join(f"<td>{sum(1 for r in log if r['act'] == a)}</td>" for a, _, _ in ACTS) + "</tr></tbody></table></div>"
    seek = [r for r in log if r.get("sought")]
    core = sum(1 for r in seek if r["sought"] in ("decision", "review"))
    order = sorted((n for n in names if n in full), key=lambda n: (-_stance(full[n])[0], _stance(full[n])[1]))
    rule = '<div class="mi-rule"><div class="ax">' + "".join(f"<span>{E(x)}</span>" for x in SCALE) + "</div>"
    for n in order:
        p, b = _stance(full[n])
        lo, hi = max(0, p - b), min(4, p + b)
        rule += f'<button type="button" class="rw" data-who="{E(n)}"><b>{E(n)}</b><span class="tr"><i style="left:{lo * 25:.1f}%;width:{(hi - lo) * 25:.1f}%"></i><u style="left:{p * 25:.1f}%"></u></span><em>confidence: {E(full[n].get("confidence", "low"))}</em></button>'
    rule += "</div>"
    # the headline of the rule is computed: who stands against, and whose reading rests on the least evidence
    against = [n for n in order if _stance(full[n])[0] <= 1]
    widest = max(order, key=lambda n: (_stance(full[n])[1], -count[n]), default="")
    rule_t = (f"{', '.join(against)} {'stands' if len(against) == 1 else 'stand'} on the critical side" if against else "Nobody stands against you") + (f"; the least certain reading is the one of {widest}" if widest and _stance(full[widest])[1] >= BAND["medium"] else "")
    q = [r for r in you if QUOTE.search(r["fact"])]
    q.sort(key=lambda r: (-abs(r["tone"]), r["act"] not in ("decides", "limits"), r["date"]))
    strong = lambda r: r.get("quote") or max(QUOTE.findall(r["fact"]), key=len)
    clip = lambda t, n: t if len(t) < n else t[: n - 4].rsplit(" ", 1)[0] + "…"
    who = lambda r: r.get("person") or r["who"]
    mural = '<div class="mi-chips" id="mu-f"><button type="button" class="on" data-m="">Everyone</button>' + "".join(f'<button type="button" data-m="{E(n)}">{E(n)}</button>' for n in names if any(r["who"] == n for r in q)) + "</div>"
    mural += '<div class="mi-mural">' + "".join(f'<button type="button" class="mq w{2 if r["tone"] in (2, -1, -2) else 1} t{r["tone"]}" data-id="{r["id"]}" data-m="{E(r["who"])}"><span>“{E(clip(strong(r), 190))}”</span><small>{E(who(r))} · {dm(r["date"])}</small></button>' for r in q) + "</div>"
    vz = mir["voice"]
    top = max(vz, key=lambda x: x["p"])
    wide = 100 / max(45, top["p"] + 5)
    voice = '<div class="mi-voice">' + "".join(f'<div class="vr{" up" if x["p"] >= 100 / x["n"] else ""}" title="{E(x["o"])}"><span>{dm(x["d"])} · {E(x["r"])}</span><b>{x["p"]}%</b><span class="tr"><i style="width:{x["p"] * wide:.1f}%"></i><u style="left:{100 / x["n"] * wide:.1f}%"></u></span></div>' for x in vz) + "</div>"
    bl = mir["balance"]
    side = lambda k, t, c: f'<div class="mbs {k}"><h4>{E(t)}</h4>' + "".join(f'<div class="bk" style="--dl:{i * 80}ms"><b>{E(x[0])}</b><span>{E(x[1])}</span></div>' for i, x in enumerate(bl[c])) + "</div>"
    even = "Both sides show the same number of blocks on purpose: the strongest of each. " if len(bl["for"]) == len(bl["against"]) else ""
    heat_how = f"one line per person, one column per day; the number is how many entries. The fullest cell is {dm(big[0][1])}, with {big[0][0]}. An empty stretch is not coldness: it means that little was written down."
    voice_t = f"The highest share was {top['p']}%, on {dm(top['d'])}: {top['r']}"
    mural_t = plural(len(q), "exact sentence") + ", the strongest in larger type"
    n_for, n_against = len(bl["for"]), len(bl["against"])
    s2 = [f'<section id="said" class="mi pers"><h2>What people say about your work</h2><p class="mi-lead">There are {plural(len(log), "entry", "entries")} from {plural(len(names), "person or group", "people or groups")}, from {dm(first)} to {dm(log[-1]["date"])}; {len(you)} are addressed to you. The same entries appear in every figure. Click any point to read the exact words, where they were said and the reading.</p>',
          '<p class="mi-leg"><b>Colour is always tone, and tone is a reading. The numbers are counts:</b><span><i class="t-1"></i>cool, or a limit</span><span><i class="t0"></i>neutral</span><span><i class="t1"></i>positive</span><span><i class="t2"></i>strong support</span></p>',
          f'<div class="mi-fig" id="f-heat">{head("How does each person treat you over time?", f"{last7} of the {len(log)} entries are from the last seven days", "heat")}<div class="mi-sc">{heat}</div>{how(heat_how)}</div>',
          f'<div class="mi-fig" id="f-mat">{head("What do they do with you?", praise_t, "mat")}{mat}{how("the circle grows with the number of times. Look at the first column first: handing you a decision says more than praise.")}</div>',
          f'<div class="mi-fig" id="f-flow">{head("Who comes to you, and what for?", f"{core} of the {len(seek)} requests want your decision or your review", "flow")}<div class="mi-sc"><div id="mi-flow"></div></div>{how("each ribbon goes from a person to what that person wanted from you; the width is the number of times.")}</div>',
          f'<div class="mi-two"><div class="mi-fig" id="f-rule">{head("Where does each person stand?", rule_t, "rule", "reading")}{rule}{how("the dot is the reading of today; the band is the doubt. A wide band means little evidence, not ill will.")}</div>',
          f'<div class="mi-fig" id="f-voice">{head("How much do you speak in meetings?", voice_t, "voice")}{voice}{how("the bar is your share of the words; the mark is the equal share, if everybody spoke the same. Counted from transcripts.")}</div></div>',
          f'<div class="mi-fig" id="f-mural">{head("What did they tell you, in their own words?", mural_t, "mural")}{mural}</div>',
          f'<div class="mi-fig" id="f-bal">{head("What weighs for and against?", bl["title"], "bal", "reading")}<div class="mi-bal">{side("fv", f"For: {n_for}", "for")}{side("ct", f"Against, or not shown yet: {n_against}", "against")}</div>{how(even + "This is not a score.")}</div></section>']

    # ---- 3. lenses
    an, le = mir.get("anchors") or ANCHORS, mir["lenses"]
    dots = lambda x: f'<span class="dots" aria-label="{E(an[x["level"] - 1])}">' + "".join(f'<i class="{"on" if k < x["level"] else ""}"></i>' for k in range(5)) + "</span>"
    tab = "".join(f'<button type="button" role="tab" id="lt-{x["id"]}" aria-controls="lp-{x["id"]}" aria-selected="{"true" if i == 0 else "false"}" tabindex="{0 if i == 0 else -1}">{ico(x["ic"])}<span><b>{E(x["name"])}</b>{dots(x)}<small>{E(an[x["level"] - 1])}</small></span></button>' for i, x in enumerate(le))
    ul = lambda xs: "<ul>" + "".join(f"<li>{E(t)}</li>" for t in xs) + "</ul>"
    pan = "".join(f'<div role="tabpanel" id="lp-{x["id"]}" aria-labelledby="lt-{x["id"]}"{"" if i == 0 else " hidden"}><p class="mi-q">{E(x["q"])}</p><p class="mi-big s">{E(x["v"])}</p><p class="mi-mut"><b>{E(an[x["level"] - 1])}</b> · confidence: {E(x["confidence"])}</p>'
                  f'<div class="mi-lc"><div class="fv"><h4>What supports it</h4>{ul(x["for"])}</div><div class="ct"><h4>What weighs against it</h4>{ul(x["against"])}</div></div><div class="mi-lt">' + "".join(f"<p>{E(t)}</p>" for t in x["txt"]) + "</div>"
                  f'<div class="mi-step">{ico("target")}<div><p class="mi-q">One step</p><p class="mi-nt">{E(x["step"])}</p><p><b>First two minutes:</b> {E(x["min2"])}</p><p class="mi-mut"><b>What would change this reading:</b> {E(lower1(x["change"]))}</p></div></div></div>' for i, x in enumerate(le))
    s3 = [f'<section id="lenses" class="mi pers"><h2>Your work seen through {plural(len(le), "lens", "lenses")}</h2><p class="mi-lead">Each lens is a reading of the same evidence from the point of view of one role. It is not the opinion of anybody in the team. The dots show how much the evidence supports so far.</p><div class="mi-lens"><div role="tablist" aria-label="Lenses" aria-orientation="vertical">{tab}</div><div class="mi-lp">{pan}</div></div></section>']

    # ---- 4. what nobody said
    wi = mir["window"]
    wq = lambda cls, i, t, sub, body: f'<div class="jq {cls}"><h3>{ico(i)}{E(t)}</h3><p class="mi-mut">{E(sub)}</p>{body}</div>'
    dl = lambda xs: "<ul>" + "".join(f"<li>{E(a)}<small>{E(b)}</small></li>" for a, b in xs) + "</ul>"
    n_ask = plural(len(wi["unsaid"]), "question")
    s4 = ['<section id="window" class="mi pers"><h2>What nobody has told you yet</h2><p class="mi-lead">Four windows: what is clear to everybody, what was said and may have passed you by, what you know and others have not seen, and what only a question can answer.</p><div class="mi-jan">',
          wq("a", "eye", "Clear to everybody", "You know it, and it has been said", ul(wi["open"])), wq("b", "alert", "Said, and it may have passed you by", "Worth reading again", dl(wi["unheard"])), wq("c", "lock", "You know it, and they have not seen it", "Worth showing", dl(wi["unseen"])),
          wq("d", "search", f"Nobody has said it: {n_ask} ready to ask", "One per person, at the right moment", '<div class="jqs">' + "".join(f'<article><header><b>{E(x["who"])}</b><small>{E(x["when"])}</small></header><p>{E(x["what"])}</p><blockquote>{E(x["ask"])}</blockquote><button type="button" class="mi-cp" data-copy="{E(x["ask"])}">{ico("doc")}Copy the question</button><small>{E(x["note"])}</small></article>' for x in wi["unsaid"]) + "</div>"), "</div></section>"]

    # ---- 5. the whole story
    weeks = {}
    wk = lambda iso: (D(iso) - dt.timedelta(days=D(iso).weekday())).isoformat()
    lane = lambda k: weeks.setdefault(k, {"a": [], "e": [], "s": [], "f": []})
    for x in lad:
        lane(wk(x["d"]))["a"].append((x["d"], x["t"], f'step {x["n"]}', ""))
    for a, t in mir.get("milestones_done", []):
        lane(wk(a))["e"].append((a, t, "", ""))
    for r in you:
        if r["act"] in ("praises", "decides") and QUOTE.search(r["fact"]):
            lane(wk(r["date"]))["s"].append((r["date"], "“" + clip(strong(r), 90) + "”", who(r), r["id"]))
        elif r["act"] == "limits":
            lane(wk(r["date"]))["f"].append((r["date"], r["reading"].split(". ")[0].rstrip(".") + ".", r["who"], r["id"]))
    it = lambda xs: "".join((f'<button type="button" class="hi" data-id="{i}">' if i else '<div class="hi">') + f"<time>{dm(a)}</time>{E(t)}" + (f"<small>{E(s)}</small>" if s else "") + ("</button>" if i else "</div>") for a, t, s, i in xs) or '<span class="hv">nothing recorded</span>'
    COLS = [("a", "Your room"), ("e", "What you did"), ("s", "What they said"), ("f", "Limits and corrections")]
    hist = '<div class="mi-hist"><div class="hh"><span></span>' + "".join(f"<b>{t}</b>" for _, t in COLS) + "</div>"
    for k in sorted(weeks, reverse=True):
        n = sum(1 for r in you if wk(r["date"]) == k)
        hist += f'<div class="hw"><div class="hk"><b>{dm(k)} to {dm(D(k) + dt.timedelta(days=4))}</b><small>{plural(n, "act") + " with you" if n else "nothing addressed to you"}</small></div>' + "".join(f'<div data-l="{t}">{it(weeks[k][c])}</div>' for c, t in COLS) + "</div>"
    hist += "</div>"
    byw = {}
    for r in log:
        byw.setdefault(wk(r["date"]), []).append(r)
    full_log = "".join(f'<h4>Week of {dm(k)}</h4>' + "".join(_entry(r) for r in rs) for k, rs in sorted(byw.items(), reverse=True))
    left = max(0, (D(last_ms["date"]) - D(today)).days) if last_ms else 0
    life = f"{plural(span, 'day')} of story" + (f", {plural(left, 'day')} to the last milestone" if last_ms else "")
    s5 = [f'<section id="story" class="mi pers"><h2>Your story here, all of it</h2><p class="mi-lead">From the first day to {E("“" + last_ms["label"] + "”, on " + long_day(last_ms["date"])) if last_ms else "today"}. The past is what was recorded; the future is the plan.</p><div class="mi-fig" id="f-life">{head("Where were you, where are you, where are you going?", life, "life")}<div class="mi-sc"><div id="mi-life"></div></div>{how("the line is your step of authority. Dots above are praise and decisions handed to you; dots below are limits and corrections. Flags are the milestones of the plan.")}</div>',
          f'<h3 class="mi-t">Week by week, newest first</h3>{hist}', f'<details class="mi-all"><summary>Read the whole log: {plural(len(log), "act")}, with the words, the place and the reading</summary><div class="mi-log">{full_log}</div></details></section>']

    # ---- 6. evidence vault
    kinds = list(dict.fromkeys(x["kind"] for x in mir["vault"]))
    s6 = [f'<section id="vault" class="mi pers"><h2>Evidence vault: {plural(len(mir["vault"]), "result")} ready to use</h2><p class="mi-lead">For a one-to-one, a review or a CV. The text to copy names no client and no person.</p><div class="mi-chips" id="co-f"><button type="button" class="on" data-m="">All</button>' + "".join(f'<button type="button" data-m="{E(k)}">{E(k)}</button>' for k in kinds) + '</div><div class="mi-cof">'
          + "".join(f'<article data-m="{E(x["kind"])}"><header><span>{E(x["kind"])}</span><time>{dm(x["d"])}</time></header><h3>{E(x["t"])}</h3><p>{E(x["text"])}</p><small>Evidence: {E(x["proof"])}</small><button type="button" class="mi-cp" data-copy="{E(x["text"])}">{ico("doc")}Copy the text</button></article>' for x in mir["vault"]) + "</div></section>"]
    data = {"log": log, "acts": {**{a: l for a, l, _ in ACTS}, "context": "Context"}, "sought": dict(SOUGHT), "tone": {str(k): t for k, t in TONE.items()}, "ladder": lad, "m": {m["k"]: {"t": m["t"] + ": " + m["v"], "p": [m["s"][:1].upper() + m["s"][1:] + ".", m["good"]], "rows": m["rows"]} for m in ms},
            "milestones": sorted(d.get("milestones", []), key=lambda m: m["date"]), "txt": mir.get("texts", {}), "ch": ch, "today": today, "first": first, "bal": bl, "voice": vz, "who": {n: {k: full[n].get(k, "") for k in ("role", "stance", "confidence", "moved", "wants", "asks", "care", "change")} for n in full}, "scale": scale}
    return "".join(s1 + s2 + s3 + s4 + s5 + s6), data


def _entry(r):
    return f'<div class="en t{r["tone"]}"><p class="eh"><time>{dm(r["date"])}</time><b>{E(r["who"])}</b><span>{E(r["where"])}</span><i>{E(TONE[r["tone"]])}</i></p><p>{E(r["fact"])}</p><p class="mi-mut">{E(r["reading"])}</p></div>'


NAV = "".join(f'<a class="pers" href="#{i}">{t}</a>' for i, t in (("mirror", "Mirror"), ("said", "What they said"), ("lenses", "Lenses"), ("window", "Not said"), ("story", "Story"), ("vault", "Vault")))


def apply(h, d):
    if not d.get("mirror") or not d.get("log"):
        return h
    with open(os.path.join(HERE, "mirror.css"), encoding="utf-8") as f:
        css = f.read()
    with open(os.path.join(HERE, "mirror.js"), encoding="utf-8") as f:
        js = f.read()
    body, data = sections(d)
    m = re.search(r'<section id="(?:overview|today)"', h)
    assert m, "no first section"
    drawer = '<aside id="mi-dr" class="pers" role="dialog" aria-modal="false" aria-labelledby="mi-drt" hidden><header><h3 id="mi-drt"></h3><button type="button" id="mi-x">Close</button></header><div id="mi-drb" tabindex="0"></div></aside>'
    h = h[:m.start()] + body + h[m.start():]
    h = h.replace("</style>", css + "</style>", 1)
    h = re.sub(r'(<nav[^>]*><div class="in">)', lambda k: k.group(1) + NAV, h, count=1)
    script = "<script>(function(){var M=" + json.dumps(data, ensure_ascii=False).replace("</", "<\\/") + ";" + js + "})();</script></body>"
    return h.replace("</body>", drawer + script, 1)
