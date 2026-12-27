#!/usr/bin/env python3
"""The shared visual layer of the tracking pages (the panel, the project manager's page, the leadership agenda): the same
skeleton on the three, drawn with the figure renderers and the icon set in oxkit_assets/.

    now (one screen) -> next steps -> bars per stream of work -> evolution -> history, newest first

Each apply_* takes the page a builder wrote and its data, and returns the page with the layer in place. Nothing here
invents a fact: every mark comes from a field of the page's own data."""
import datetime as dt
import json
import os
import re

from common import E, HERE, MO, dm, house, plural

J = lambda o: json.dumps(o, ensure_ascii=False).replace("</", "<\\/")
MINT, SKY, PINK, LIME, VIO, AMB = "#5EEAD4", "#8fd3ff", "#F472B6", "#BEF264", "#A78BFA", "#FBBF24"
PAL = [MINT, SKY, PINK, LIME, VIO, AMB, "#CBD5E1"]

CSS = """
.ox{margin:0 0 10px}.ox h2{margin-top:26px}.ox .oxwhy{color:#b3c1d1;font-size:15px;max-width:900px;margin:4px 0 10px}
.ox .oxhero{border-radius:20px;overflow:hidden;border:1px solid #2a3441;margin:0 0 16px}.ox .oxhero svg{display:block;width:100%;height:auto}
.ox .oxfig{margin:16px 0;background:#0f1419;border:1px solid #2a3441;border-radius:14px;padding:12px 14px;overflow-x:auto}
.ox .oxfig svg{display:block;width:100%;height:auto}
.ox .oxt{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin:14px 0}
.ox .oxt>div{position:relative;overflow:hidden;background:#0f1419;border:1px solid #2a3441;border-radius:14px;padding:14px 16px}
.ox .oxt b{display:block;font-size:34px;line-height:1.1;color:#e6edf3}.ox .oxt span{display:block;font-size:14px;color:#b3c1d1;margin-top:4px}
.ox .oxt svg{position:absolute;right:12px;top:12px;width:26px;height:26px;color:#5EEAD4;opacity:.9}
.ox .oxt>div::after{content:"";position:absolute;left:0;bottom:0;height:3px;width:40%;background:linear-gradient(90deg,transparent,#5EEAD4,transparent);animation:oxsweep 3.6s linear infinite}
.ox table.oxtb{width:100%;border-collapse:collapse;font-size:15px;margin:10px 0}.ox .oxtb th,.ox .oxtb td{text-align:left;padding:8px 10px;border-bottom:1px solid #2a3441;vertical-align:top}
.ox .oxtb th{color:#b3c1d1;font-weight:600;font-size:13px;letter-spacing:.03em;text-transform:uppercase}
.ox .oxnav{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}.ox .oxnav a{font-size:14px;padding:5px 12px;border:1px solid #2a3441;border-radius:999px;text-decoration:none;color:#e6edf3;background:#0f1419}
.ox details.oxd{border:1px solid #2a3441;border-radius:12px;background:#0f1419;margin:10px 0;padding:0 14px}
.ox details.oxd>summary{cursor:pointer;padding:12px 0;font-size:16px;color:#e6edf3}.ox details.oxd>summary b{color:#5EEAD4}
.ox details.oxd ul{margin:0 0 12px;padding-left:20px}.ox details.oxd li{margin:6px 0;font-size:15px;line-height:1.45}
details.oxlong{margin:8px 0}details.oxlong>summary{cursor:pointer;color:#5EEAD4;font-size:15px;padding:6px 0}
.ox svg .n,.ox svg .e,.ox svg .el{opacity:0;animation:oxrise .55s cubic-bezier(.2,.7,.2,1) var(--d,0ms) both}
.ox svg .tw{animation:oxtw 3.2s ease-in-out infinite;animation-delay:var(--fd,0s)}.ox svg .float{animation:oxbob 5s ease-in-out infinite}
.ox svg .oxdraw{stroke-dasharray:var(--len);stroke-dashoffset:var(--len);animation:oxdraw 1.4s ease-out forwards}
@keyframes oxrise{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}@keyframes oxtw{0%,100%{opacity:.25}50%{opacity:.95}}
@keyframes oxbob{0%,100%{transform:translateY(0)}50%{transform:translateY(-5px)}}@keyframes oxsweep{from{transform:translateX(-110%)}to{transform:translateX(280%)}}
@keyframes oxdraw{to{stroke-dashoffset:0}}
@media (prefers-reduced-motion:reduce){.ox svg .n,.ox svg .e,.ox svg .el{animation:none;opacity:1}.ox svg .tw,.ox svg .float,.ox .oxt>div::after{animation:none}.ox svg .pulse{display:none}.ox svg .oxdraw{animation:none;stroke-dashoffset:0}}
"""

LINE_JS = r"""
function line(id,title,sub,X,S,key){const W=960,x0=64,x1=W-150,top=74,ph=220,H=top+ph+96,svg=frame(id,W,H,title,sub);if(!svg)return;
 const all=[].concat.apply([],S.map(s=>s.v.filter(v=>v!==null))),mn=Math.min(0,Math.min.apply(null,all)),mx=Math.max(1,Math.max.apply(null,all)),n=X.length;
 const px=i=>n>1?x0+(x1-x0)*i/(n-1):(x0+x1)/2,py=v=>top+ph-(v-mn)/(mx-mn)*ph;
 for(let g=0;g<=4;g++){const v=mn+(mx-mn)*g/4,y=py(v);el('line',{x1:x0,y1:y,x2:x1,y2:y,stroke:'#2a3441'},svg);tx(svg,x0-10,y+4,(Math.round(v*10)/10).toString(),{'text-anchor':'end','font-size':12,fill:'#9aa8ba'})}
 X.forEach((l,i)=>tx(svg,px(i),top+ph+22,l,{'text-anchor':'middle','font-size':12.5,fill:'#b3c1d1'}));
 S.forEach((s,k)=>{const pts=[];s.v.forEach((v,i)=>{if(v!==null)pts.push([px(i),py(v)])});if(!pts.length)return;
  const dd='M'+pts.map(p=>p[0].toFixed(1)+' '+p[1].toFixed(1)).join(' L'),p=el('path',{d:dd,fill:'none',stroke:s.c,'stroke-width':2.6,'stroke-linejoin':'round','stroke-linecap':'round',class:'oxdraw'},svg);
  let len=600;try{len=p.getTotalLength()||600}catch(e){}p.style.setProperty('--len',len);p.style.animationDelay=(k*180)+'ms';
  pts.forEach((q,i)=>{const c=el('circle',{cx:q[0],cy:q[1],r:4.2,fill:'#0f1419',stroke:s.c,'stroke-width':2,class:'n',style:`--d:${400+i*90+k*120}ms`},svg);el('title',{},c).textContent=s.l+' · '+X[i]+': '+s.v[i]});
  const last=pts[pts.length-1];tx(svg,Math.min(last[0]+12,x1+12),last[1]+4+(s.dy||0),s.l,{'font-size':12.5,'font-weight':650,fill:s.c});
  if(pts.length>1)pulse(svg,dd,s.c,k*.6)});
 keyline(svg,W,H,key)}
"""


def delivered(d, until=""):
    """Closed cards that delivered something; cards closed by a merge, a new plan or a change of scope do not count."""
    return sum(1 for c in (d.get("completed") or {}).get("cards") or [] if c.get("kind", "delivered") == "delivered" and (not until or c.get("date", "") <= until))


def _assets():
    base = os.environ.get("OXKIT_ASSETS") or os.path.join(HERE, "oxkit_assets")
    render = open(os.path.join(base, "render.js"), encoding="utf-8").read()
    render += "\n" + open(os.path.join(base, "heroes.js"), encoding="utf-8").read()
    icons = open(os.path.join(base, "icons.svg"), encoding="utf-8").read()
    return render, icons


def _script(calls, extra=""):
    render, _ = _assets()
    return ("<script>(function(){const DATA={ic:{}};" + render + LINE_JS + "\nconst OXC=" + J(calls) + ";const F={draw,lanes,rel,fan,cycle,scene,hero:function(id,label,kind){return kind&&HERO[kind]?HERO[kind](id,label):HERO.panel(id,label)},strip,stair,barsn,bars,line};"
            "function go(c){try{const h=document.getElementById(c[1]);if(h&&!h.firstChild)F[c[0]].apply(null,c.slice(1))}catch(e){console.error('ox',c[1],e)}}"
            "function all(){OXC.forEach(c=>{const h=document.getElementById(c[1]);if(h&&h.offsetParent!==null)go(c)})}"
            "all();document.addEventListener('click',()=>setTimeout(all,60));document.addEventListener('toggle',()=>setTimeout(all,60),true);" + extra + "})();</script>")


def _fig(fid):
    return f'<div class="oxfig" id="{fid}"></div>'


def _tiles(ts):
    return '<div class="oxt">' + "".join(f'<div><svg aria-hidden="true"><use href="#i-{E(i)}"/></svg><b>{E(v)}</b><span>{E(l)}</span></div>' for v, l, i in ts) + "</div>"


def _short(s, n):
    s = re.sub(r"\s+", " ", str(s or "")).strip()
    return s if len(s) <= n else s[: n - 1].rsplit(" ", 1)[0] + "…"


def _put(h, marker, block, before=True):
    assert marker in h, marker
    return h.replace(marker, (block + marker) if before else (marker + block), 1)


def _head(h):
    _, icons = _assets()
    h = _put(h, "</style>", CSS)
    return re.sub(r"(<body[^>]*>)", lambda m: m.group(1) + icons, h, count=1)


# ---------------------------------------------------------------- the panel (personal)
def roll_days(d, backfill=()):
    """One block per day, newest first: today's block is rewritten on every refresh, earlier days are never touched."""
    days = {x["d"]: x for x in d.get("days", [])}
    for b in backfill:
        days.setdefault(b["as_of"], _snap(b))
    days[d["as_of"]] = _snap(d)
    d["days"] = [days[k] for k in sorted(days, reverse=True)][:60]
    return d


def _snap(d):
    a = d.get("initiative", {})
    return {"d": d["as_of"], "upd": d.get("updated", ""), "ch": list(d.get("changes", [])),
            "snap": {"done": a.get("done", 0), "prog": a.get("in_progress", 0), "cards": a.get("cards", 0), "mine": len(d.get("issues", [])),
                     "delivered": delivered(d), "wme": len(d.get("waiting_on_me", [])), "wo": len(d.get("waiting_on_others", [])),
                     "src": {s["name"]: [s.get("done", 0), s.get("doing", 0), s.get("total", 0)] for s in d.get("sources_progress", [])}}}


FOLDED = ["room", "me", "people-txt", "politics", "summary", "meetings", "todo", "scripts", "weekly", "plan", "kpis", "questions", "decisions", "risks", "artifacts", "glossary", "how", "rules"]
SHARE = lambda s: (s.get("done", 0) + 0.5 * s.get("doing", 0)) / max(1, s.get("total", 1))


def apply_panel(h, d):
    today = dt.date.fromisoformat(d["as_of"])
    init, tracker = house.get("initiative.name"), house.get("tracker.system")
    days = sorted(d.get("days", []), key=lambda x: x["d"])
    sp, steps = d.get("sources_progress", []), d.get("steps", [])
    wme, wo = d.get("waiting_on_me", []), d.get("waiting_on_others", [])
    a1 = (d.get("completed") or {}).get("design_a") or [0, len(sp)]
    ms = [m for m in sorted(d.get("milestones", []), key=lambda m: m["date"]) if dt.date.fromisoformat(m["date"]) >= today]
    left = lambda m: (dt.date.fromisoformat(m["date"]) - today).days
    mirror = bool(d.get("mirror") and d.get("log"))         # the mirror opens the page with its own illustration
    calls = [] if mirror else [["hero", "ox-hero", f"{house.get('panel.title')}: the day on one screen", "panel"]]
    tiles = [(d.get("initiative", {}).get("in_progress", 0), "cards of the initiative in progress", "refresh"), (delivered(d), "deliveries of yours", "trophy"),
             (f"{a1[0]}/{a1[1]}", "sources with Design A approved", "charter"), (len(wme), "open points waiting for you", "hourglass"), (len(wo), "answers you wait for", "chat")]
    if ms:
        tiles.append((left(ms[0]), f"days to {dm(ms[0]['date'])}: {ms[0]['label']}", "flag"))
    # next steps
    nxt = [{"i": "target", "l": f"STEP {i + 1}", "t": _short(x["what"], 44), "s": _short(x.get("why") or x.get("how") or "", 150), "c": PAL[i % 6]} for i, x in enumerate(wme[:5])]
    if nxt:
        calls.append(["strip", "ox-next", f"{plural(len(wme), 'next step waits', 'next steps wait')} for you" + ("; these come first" if len(wme) > len(nxt) else ""), "Left to right, in the order that helps most", nxt, [["How to read:", "each card is one open point of yours; the text says why it matters."], ["Source:", f"the open points of this panel on {dm(d['as_of'])}."]]])
    # bars per source
    bars = [{"l": f"{s['name']} · {steps[max(0, min(s.get('step', 0), len(steps) - 1))] if steps else ''}", "v": round(100 * SHARE(s))} for s in sp]
    if bars:
        best = max(sp, key=SHARE)
        calls.append(["bars", "ox-sources", f"{best['name']} is the furthest of the {len(sp)} sources of the {init}", "Share of the cards of each source: done counts in full, in progress counts as half", bars, "%", [["How to read:", "the bar is how far the source is; the name carries the step it is on."], ["Source:", f"{tracker}, cards of the {init} on {dm(d['as_of'])}."]]])
    # evolution
    if days:
        X = [dm(x["d"]) for x in days]
        S = [{"l": "done", "c": MINT, "v": [x["snap"]["done"] for x in days]}, {"l": "in progress", "c": SKY, "v": [x["snap"]["prog"] for x in days], "dy": 14},
             {"l": "waiting for you", "c": PINK, "v": [x["snap"]["wme"] for x in days], "dy": -12}]
        f, l = days[0]["snap"], days[-1]["snap"]
        calls.append(["line", "ox-evo", f"In {plural(len(days), 'day')} on record, the cards done went from {f['done']} to {l['done']}", "One point per day of refresh · the line grows from left to right", X, S, [["How to read:", "each line is a count at the end of the day; the moving point shows the direction of time."], ["Source:", f"the daily blocks of this panel ({tracker} and open points)."]]])
    # who waits for whom
    when = lambda x: dm(x) if re.match(r"\d{4}-\d\d-\d\d$", str(x or "")) else str(x or "")
    R = [{"i": "hourglass", "col": PAL[i % 6], "t": _short(x.get("who") or "", 34), "s": _short(x["what"], 120), "c": "since " + when(x.get("since"))} for i, x in enumerate(wo[:6])]
    if R:
        calls.append(["rel", "ox-rel", f"You wait for {plural(len(wo), 'answer')}" + ("; these block the most" if len(wo) > len(R) else ""), "You at the top · each card is who the answer depends on, and what is missing", {"i": "person", "t": "You", "s": house.get("owner.role", "")}, R, [["How to read:", "the line goes from you to each person an answer depends on."], ["Source:", f"the open points of this panel on {dm(d['as_of'])}."]]])
    # decisions
    rs = sorted(d.get("meetings", []), key=lambda r: r["date"])[-5:]
    T = [{"i": "gavel", "l": dm(r["date"]), "t": _short(re.sub(r"\s*\(.*?\)", "", r["title"]), 40), "s": _short((r.get("decided") or [r.get("summary", "")])[0], 150), "c": PAL[i % 6]} for i, r in enumerate(rs)]
    if T:
        calls.append(["strip", "ox-dec", f"The last {plural(len(T), 'meeting')} and the first decision of each", "Oldest to newest · the full recap is in the section on meetings", T, [["How to read:", "each card is a meeting; the text is the first decision recorded in it."], ["Source:", "the recaps this panel has read."]]])
    # milestones
    M = [{"l": dm(m["date"]), "i": "flag", "t": _short(m["label"], 40), "s": f"{plural(left(m), 'day')} left", "c": PAL[i % 6]} for i, m in enumerate(ms[:4])]
    if M:
        calls.append(["stair", "ox-milestones", f"{plural(len(ms), 'milestone')} ahead; the next is on {dm(ms[0]['date'])}", "Left to right, going up · the dates are those of the plan", M, [["How to read:", "each step is a milestone of the plan; the text says how many days are left."], ["Source:", f"the plan of the {init}."]]])
    blk = ['<section id="overview" class="ox" style="border-top:0">' + ("" if mirror else '<div class="oxhero" id="ox-hero"></div>'), "<h2>The day on one screen</h2>",
           '<p class="oxwhy">First the numbers of today, then the next steps, the progress per source, how the numbers moved, whom you wait for and the milestones. The long text of each section is folded, right below.</p>', _tiles(tiles)]
    blk += [_fig(c[1]) for c in calls if c[0] != "hero"]
    # history, one block per day
    hist = ['<h2 id="history">History: one block per day</h2><p class="oxwhy">The newest day is open. Each block keeps what changed on that day and the numbers at the end of it.</p>',
            '<div class="oxnav">' + "".join(f'<a href="#day-{x["d"]}">{dm(x["d"])}</a>' for x in reversed(days)) + "</div>"]
    for i, x in enumerate(reversed(days)):
        s = x["snap"]
        hist.append(f'<details class="oxd" id="day-{x["d"]}"{" open" if i == 0 else ""}><summary><b>{dm(x["d"])}</b> · {plural(len(x["ch"]), "change")} · {s["done"]} done and {s["prog"]} in progress · {plural(s["wme"], "open point")} of yours</summary><ul>'
                    + "".join(f"<li>{E(c)}</li>" for c in x["ch"]) + "</ul></details>")
    blk += hist + ["</section>"]
    h = _head(h)
    h = _put(h, '<section id="today"', "".join(blk))
    h = h.replace('<a href="#today">Today</a>', '<a href="#overview">The day</a><a href="#history">Day by day</a><a href="#today">Today</a>', 1)
    # the personal figure: how each person's tone moved, inside the personal part
    ppl = [p for p in (d.get("people_reading") or {}).get("people", []) if p.get("log")]
    dates = sorted({l["date"] for p in ppl for l in p["log"]})[-10:]
    anchor = '<section id="politics" class="priv">'
    gate = h.find('<div class="priv-body" hidden>', h.index(anchor)) if anchor in h else -1
    if dates and 0 < gate < h.index("</section>", h.index(anchor)):
        S = []
        for k, p in enumerate(ppl[:6]):
            by, cur, v = {l["date"]: l.get("tone", 0) for l in p["log"]}, None, []
            for x in sorted({*by, *dates}):
                cur = by.get(x, cur)
                if x in dates:
                    v.append(cur)
            S.append({"l": p["name"].split()[0], "c": PAL[k % 7], "v": v, "dy": (k % 3 - 1) * 12})
        calls.append(["line", "ox-tone", "How the tone of each person with you moved, entry by entry", "From -2 (hostile) to +2 (support) · the value stays where it is until the next entry of that person", [dm(x) for x in dates], S,
                      [["How to read:", "each line is a person; up is more support. This is a reading, not a measure."], ["Source:", "the dated entries of the people section of this panel."]]])
        j = gate + len('<div class="priv-body" hidden>')
        h = h[:j] + '<div class="ox">' + _fig("ox-tone") + "</div>" + h[j:]
    # long text stays, folded
    fold = ("document.querySelectorAll('section').forEach(function(s){if(s.classList.contains('ox')||s.classList.contains('pers'))return;"
            "if(" + json.dumps(FOLDED).replace('"', "'") + ".indexOf(s.id)<0)return;"
            "var h2=s.querySelector('h2');if(!h2)return;var d=document.createElement('details');d.className='oxlong';var m=document.createElement('summary');m.textContent='Read the full text of this section';d.appendChild(m);"
            "var n=h2.nextSibling;while(n){var x=n.nextSibling;if(!(n.classList&&n.classList.contains('keep')))d.appendChild(n);n=x}s.appendChild(d)});"
            "if(location.hash){var t=document.getElementById(location.hash.slice(1));if(t){var p=t.closest('details');if(p)p.open=true}}")
    return _put(h, "</body>", _script(calls, fold))


# ---------------------------------------------------------------- the leadership agenda (the stakeholder reads it)
def apply_lead(h, d, weeks):
    w = sorted(weeks, key=lambda x: x["date"])[-1]
    today = dt.date.fromisoformat(d.get("as_of") or w["date"])
    steps = d.get("steps", [])
    ms = [m for m in sorted(d.get("milestones", []), key=lambda m: m["date"]) if dt.date.fromisoformat(m["date"]) > today]
    lday = lambda iso: f"{dt.date.fromisoformat(iso).day} {MO[dt.date.fromisoformat(iso).month - 1]}"
    calls = [["hero", "ox-hero", d["title"], "lead"]]
    plans = w.get("plans", [])
    T = [{"i": "target", "l": f"STEP {i + 1}", "t": _short(p["what"], 60), "s": _short(f"{p.get('who', '')} · {p.get('by', '')}", 130), "c": PAL[i % 6]} for i, p in enumerate(plans[:5])]
    blk = ['<section class="ox" id="next"><h2>Next steps</h2><p class="oxwhy">What happens next, who carries it and by when. The streams of work follow, each with the step it is on and its next milestone.</p>']
    if T:
        calls.append(["strip", "ox-next", f"{plural(len(plans), 'next step')}, each with its owner and its date", "Left to right · each card names the step, then who carries it and by when", T, [["How to read:", "one card per next step; the small text is who carries it and the date."], ["Source:", f"the plans of the week of {lday(w['date'])}."]]])
        blk.append(_fig("ox-next"))
    src = w.get("sources", [])
    if src and steps:
        share = lambda s: s.get("done", 0) + (0.5 if s.get("doing") else 0)
        B = [{"l": s["name"], "v": round(100 * share(s) / len(steps))} for s in src]
        lead = max(src, key=share)
        calls.append(["bars", "ox-streams", f"{lead['name']} is the furthest of the {len(src)} sources along the {len(steps)} steps", "Share of the steps of the plan each source has passed; a step under way counts as half", B, "%", [["How to read:", "the bar is how far the source is along the steps of the plan."], ["Source:", f"the source grid of the week of {lday(w['date'])}."]]])
        blk.append(_fig("ox-streams"))
        rows = []
        for s in src:
            done = s.get("done", 0)
            nx = s.get("next") or (f"{ms[0]['label']}, {lday(ms[0]['date'])}" if ms else "")
            rows.append(f"<tr><td><b>{E(s['name'])}</b></td><td>{E(steps[done] if done < len(steps) else 'All steps done')}</td><td>{E(s.get('note', ''))}</td><td>{E(nx)}</td></tr>")
        blk.append('<div style="overflow-x:auto"><table class="oxtb"><tr><th>Stream of work</th><th>Step now</th><th>Where it stands</th><th>Next milestone</th></tr>' + "".join(rows) + "</table></div>")
    blk.append('<div class="oxnav">' + "".join(f'<a href="#w{x["date"]}">Week of {E(lday(x["date"]))}</a>' for x in sorted(weeks, key=lambda x: x["date"], reverse=True)) + "</div></section>")
    h = _head(h)
    h = _put(h, '<div class="grid2">', '<div class="ox"><div class="oxhero" id="ox-hero"></div></div>')
    m = re.search(r'<(?:section|article|div|details)[^>]*id="w' + re.escape(w["date"]) + '"', h)
    assert m, "week anchor"
    h = h[: m.start()] + "".join(blk) + h[m.start():]
    return _put(h, "</body>", _script(calls))


# ---------------------------------------------------------------- the project manager's page
def apply_weekly(h, d):
    r, jr = d.get("report", {}), d.get("jira", {})
    init, tracker = house.get("initiative.name"), house.get("tracker.system")
    calls = [["hero", "ox-hero", f"{house.get('platform.name')}: weekly report", "weekly"]]
    tiles = [(r.get("status", ""), "status of the week", "flag"), (jr.get("cards", 0), "open cards", "list"), (jr.get("in_progress", 0), "in progress", "refresh"), (jr.get("done", 0), "done", "trophy")]
    blk = ['<section class="ox" id="overview"><div class="oxhero" id="ox-hero"></div><h2>The week on one screen</h2><p class="oxwhy">The numbers of today, the next milestones of the plan and how far each source is. The block to copy stays above, unchanged.</p>', _tiles(tiles)]
    T = [{"i": "flag", "l": _short(c.get("when", ""), 16).upper(), "t": _short(c.get("what", ""), 70), "s": "", "c": PAL[i % 6]} for i, c in enumerate(r.get("coming", [])[:5])]
    if T:
        calls.append(["strip", "ox-next", f"The next {plural(len(T), 'milestone')} of the plan, in the order they arrive", "Left to right · the same milestones as the field Coming up of the report", T, [["How to read:", "each card is a milestone; the label says when."], ["Source:", "the report of this week."]]])
        blk.append(_fig("ox-next"))
    done, src, ps = d.get("sources_done", {}), d.get("sources", []), jr.get("per_source", {})
    if src:
        total = lambda s: max(1, done.get(s["name"], 0) + ps.get(s["name"], {}).get("total", 0))
        B = [{"l": s["name"], "v": round(100 * done.get(s["name"], 0) / total(s))} for s in src]
        n = sum(1 for s in src if done.get(s["name"], 0))
        calls.append(["bars", "ox-sources", f"{n} of {len(src)} sources {'has' if n == 1 else 'have'} finished at least one card of the plan", "Share of the cards of each source that is done", B, "%", [["How to read:", "the bar is how much of the path the source has covered."], ["Source:", f"{tracker}, cards of the {init}."]]])
        blk.append(_fig("ox-sources"))
    hist = d.get("history", [])
    if hist:
        blk.append('<h3>Reports on record</h3><div class="oxnav"><a href="#report">This week: ' + E(r.get("week_label", "")) + "</a>" + "".join(f'<a href="#earlier">{E(x.get("week_label", ""))} · {E(x.get("status", ""))}</a>' for x in hist) + "</div>")
    blk.append("</section>")
    h = _head(h)
    h = _put(h, '<section id="status">', "".join(blk))
    return _put(h, "</body>", _script(calls))
