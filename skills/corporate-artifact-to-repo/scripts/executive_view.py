"""Build the executive view of a design: two pages, one or two complete diagrams, the decisions in one line each.

    python3 executive_view.py --design <slug>-design.html --spec executive.json --out <slug>-executive-view.html

The executive view is derived from the design, never written apart from it: the diagrams are cut from the design page by
figure id, and the text comes from the spec, which only shortens what the design already says. It is self-contained
(no external font, script or image). Exits 1 when the spec breaks a rule; prints WARN lines for the soft ones.

Spec (JSON):
  eyebrow, answer (the headline: the design in one sentence), lead (two or three sentences), status, version, ticket
  kpis            [[value, label], ...]                     four to six
  calls           [{"who": role, "what": text}, ...]         what each deciding role is asked for, at most three
  figures         [figure id, ...]                           one, at most two, ids of <figure> elements in the design page
  captions        {figure id: caption}                       optional, replaces the design's caption
  decision_groups [{"name": theme, "items": [["D1", text], ...]}, ...]
  exception       {"status": ..., "rule": ..., "instead": ..., "why": ..., "until": end date, "record": ...}   or null; status says which role decided it and when
  platform        [text, ...]                                where the design touches the platform
  fits            {"summary": "all eight principles checked; one needs an Exception", "rules": [[rule, how this design meets it, source], ...]}
                  the platform rules an enterprise architect checks first: how data is captured, zones and environments,
                  sensitive data by layer, ownership, cost, each with its source (charter principle or ADR). Required, four to six rules
  set_aside       [[option, why it was set aside], ...]       the alternatives weighed, three or four
  stands          one line: where the work stands
  inputs          [[supplied by, what that role supplies], ...]   grouped by supplier, three to five lines
  inputs_note     one line under the inputs, e.g. what holds until they arrive
  risks           [[risk, mitigation], ...]                  at most six
  not_here        text                                       what a separate design covers
  links           {"design": file or URL of the full design, "pull_request": URL, "live": URL of the live page}
  roles           the roles line, e.g. "Data architect and author of this design: <name>. Enterprise architect: <name>."
"""
import argparse
import html
import json
import re
import sys

E = html.escape
CSS = """
:root{color-scheme:dark;--bg:#0b0d0e;--panel:#14181b;--panel2:#1a2024;--line:#2a3036;--ink:#f2f4f3;--ink2:#b9c3ca;--mute:#8d98a0;--mint:#b8f5d0;--warn:#f6c177;--hot:#ff9b9b;--info:#8fd3ff;--violet:#c4b5fd}
*{box-sizing:border-box;min-width:0}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 Inter,system-ui,-apple-system,"Segoe UI",sans-serif;overflow-x:clip}
main{max-width:1180px;margin:0 auto;padding:28px 20px 40px}h1,h2,h3{font-family:"Space Grotesk",Inter,system-ui,sans-serif;line-height:1.12;margin:0}
.eye{color:var(--mint);font-size:13.5px;font-weight:600;letter-spacing:.04em;text-transform:uppercase;margin:0 0 8px}
h1{font-size:clamp(26px,3.6vw,40px);max-width:26ch}.lead{font-size:17.5px;color:var(--ink2);max-width:80ch;margin:12px 0 0}.lead strong{color:var(--ink)}
.meta{display:flex;flex-wrap:wrap;gap:8px;margin:16px 0 0}.chip{border:1px solid var(--line);background:var(--panel);border-radius:999px;padding:3px 12px;font-size:13.5px;color:var(--ink2)}.chip b{color:var(--ink)}.chip a{color:var(--mint)}
.top{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:24px;align-items:start}
.kpis{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}.kpi{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:12px 14px}
.kpi b{display:block;font-family:"Space Grotesk",Inter,sans-serif;font-size:28px;line-height:1;color:var(--mint)}.kpi span{display:block;font-size:13px;color:var(--ink2);margin-top:5px}
h2{font-size:20px;margin:30px 0 10px;display:flex;align-items:baseline;gap:10px}h2 small{font:500 13.5px Inter,system-ui,sans-serif;color:var(--mute)}
.calls{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px;margin-top:22px}
.call{border-radius:14px;padding:14px 16px;background:var(--panel);border:1px solid var(--line);border-top:3px solid var(--mint)}.call:nth-child(2){border-top-color:var(--violet)}.call:nth-child(3){border-top-color:var(--warn)}
.call h3{font-size:14px;letter-spacing:.03em;text-transform:uppercase;color:var(--ink2);margin-bottom:6px}.call p{margin:0;font-size:15px}
figure{margin:14px 0 0;background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:14px}figure svg{display:block;width:100%;height:auto;min-width:0!important}
.figscroll{overflow-x:auto}figcaption{color:var(--ink2);font-size:14.5px;margin-top:10px;border-top:1px solid var(--line);padding-top:10px}
.groups{display:grid;grid-template-columns:repeat(auto-fit,minmax(330px,1fr));gap:12px}.grp{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:12px 14px}
.grp h3{font-size:14px;letter-spacing:.03em;text-transform:uppercase;color:var(--mint);margin-bottom:6px}.grp ul{list-style:none;margin:0;padding:0}
.grp li{display:grid;grid-template-columns:3.1em minmax(0,1fr);gap:8px;padding:6px 0;border-top:1px solid var(--line);font-size:14.5px;color:var(--ink2)}.grp li:first-child{border-top:0}
.grp li b{color:var(--ink);font-family:"Space Grotesk",Inter,sans-serif}
.cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(330px,1fr));gap:12px;align-items:start}.col{display:grid;gap:12px}.box{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:12px 14px}
.box h3{font-size:14px;letter-spacing:.03em;text-transform:uppercase;margin-bottom:6px}.box.exc{border-color:#5b4a8a}.box.exc h3{color:var(--violet)}.box.inp h3{color:var(--info)}.box.fit h3{color:var(--mint)}.box.alt h3{color:var(--ink2)}.box.rsk h3{color:var(--warn)}
.box dl{margin:0;display:grid;grid-template-columns:5.2em minmax(0,1fr);gap:4px 10px;font-size:14.5px}.box dt{color:var(--mute)}.box dd{margin:0;color:var(--ink2)}
.box ol,.box ul{margin:0;padding-left:20px;font-size:14.5px;color:var(--ink2)}.box li{margin:5px 0}.prt{display:none}.note{margin:8px 0 0;font-size:13.5px;color:var(--mute)}.box li b{color:var(--ink);font-weight:600}.box li i{font-style:normal;color:var(--mute)}
.foot{margin-top:26px;border-top:1px solid var(--line);padding-top:14px;color:var(--ink2);font-size:14px}.foot p{margin:5px 0;max-width:110ch}.foot a{color:var(--mint)}
.motion{float:right;font:inherit;font-size:13px;min-height:32px;border-radius:999px;border:1px solid var(--line);background:var(--panel);color:var(--ink2);padding:4px 12px;cursor:pointer}
.motion:focus-visible,a:focus-visible{outline:3px solid var(--mint);outline-offset:2px}
@media(max-width:860px){.top{grid-template-columns:1fr}.figscroll svg{min-width:760px!important}}
@media (prefers-reduced-motion:reduce){.pulse{display:none}}
@page{size:A4;margin:10mm}
@media print{main{display:flex;flex-direction:column}.page2{order:20}.foot{order:30}.scr{display:none}.prt{display:block;order:25;margin-top:5pt}.prt ul{display:grid;grid-template-columns:repeat(4,1fr);gap:8pt;list-style:none;padding-left:0}.prt li{margin:0}html{-webkit-print-color-adjust:exact;print-color-adjust:exact}body{font-size:8.6pt;line-height:1.27}main{max-width:none;padding:0}h1{font-size:15.5pt;max-width:none}.lead{font-size:8.9pt;margin-top:3pt;max-width:none}
.chip{font-size:8pt;padding:1pt 7pt}.meta{margin-top:7pt;gap:4pt}.top{grid-template-columns:1fr;gap:6pt}.kpis{gap:4pt;grid-template-columns:repeat(6,1fr)}.kpi{display:flex;align-items:baseline;gap:4pt}.kpi b{white-space:nowrap;flex:none}.kpi span{margin:0}.kpi{padding:3pt 5pt;border-radius:6pt}.kpi b{font-size:10pt}.kpi span{font-size:6.4pt;line-height:1.15}
.calls{margin-top:5pt;gap:6pt;grid-template-columns:repeat(auto-fit,minmax(0,1fr));grid-auto-flow:column}.call{padding:6pt 8pt;border-radius:7pt}.call h3,.grp h3,.box h3{font-size:7.8pt;margin-bottom:2pt}.call p{font-size:8pt}
h2{font-size:10.5pt;margin:5pt 0 3pt}h2 small{font-size:8pt}.groups{display:block;column-count:2;column-gap:5pt}.grp{margin-bottom:4pt}.cols{gap:5pt;grid-template-columns:1fr 1fr 1fr}.col{gap:5pt}.note{font-size:7.4pt;margin-top:3pt}.box dl{grid-template-columns:3.6em minmax(0,1fr)}.grp,.box{padding:5pt 8pt;border-radius:7pt;break-inside:avoid}
.grp li,.box dl,.box ol,.box ul{font-size:7.6pt;line-height:1.24}.box ol,.box ul{padding-left:11pt}.grp li{padding:1.4pt 0}.box li{margin:2pt 0}.foot{margin-top:6pt;padding-top:4pt;font-size:7.4pt}.foot p{margin:2pt 0;max-width:none}.motion,.pulse{display:none}
.page2{break-before:page}figure{padding:6pt;margin-top:4pt;border-radius:8pt;break-inside:avoid}figure svg{max-height:214mm;width:auto;max-width:100%;margin:0 auto}figcaption{font-size:8.4pt;margin-top:4pt;padding-top:4pt}
.figscroll{overflow:visible}}
"""
JS = """
(()=>{const NS='http://www.w3.org/2000/svg',rm=matchMedia('(prefers-reduced-motion: reduce)');let on=!rm.matches;
const btn=document.querySelector('.motion');
function build(){document.querySelectorAll('figure svg').forEach(svg=>{let i=0;svg.querySelectorAll('path.e').forEach(p=>{
const d=p.getAttribute('d'),len=p.getTotalLength?p.getTotalLength():200;if(len<24)return;const c=document.createElementNS(NS,'circle');
c.setAttribute('r','3.4');c.setAttribute('class','pulse');c.setAttribute('fill',p.getAttribute('stroke')||'#b8f5d0');c.setAttribute('opacity','.95');
const a=document.createElementNS(NS,'animateMotion');a.setAttribute('path',d);a.setAttribute('dur',Math.max(2.2,len/70).toFixed(1)+'s');
a.setAttribute('begin','0s');i++;a.setAttribute('repeatCount','indefinite');c.appendChild(a);p.parentNode.insertBefore(c,p.nextSibling);});});}
function set(){document.querySelectorAll('.pulse').forEach(c=>c.style.display=on?'':'none');document.querySelectorAll('figure svg').forEach(s=>{try{on?s.unpauseAnimations():s.pauseAnimations()}catch(e){}});
if(btn){btn.textContent='Motion: '+(on?'on':'off');btn.setAttribute('aria-pressed',String(on));}}
build();set();if(btn)btn.addEventListener('click',()=>{on=!on;set()});})();
"""


def cut_figure(page, fid):
    m = re.search(r'(?s)<figure\b[^>]*\bid="' + re.escape(fid) + r'"[^>]*>.*?</figure>', page)
    if not m:
        raise SystemExit(f'BLOCKED\n- figure id "{fid}" is not in the design page')
    fig = m.group(0)
    svg = re.search(r"(?s)<svg\b.*</svg>", fig)  # greedy: nodes carry nested icon SVGs
    if not svg:
        raise SystemExit(f'BLOCKED\n- figure "{fid}" holds no inline SVG')
    cap = re.search(r"(?s)<figcaption>(.*?)</figcaption>", fig)
    return svg.group(0), (re.sub(r"<[^>]+>", "", cap.group(1)).strip() if cap else "")


def words(h):
    h = re.sub(r'(?s)<figure\b.*?</figure>|<(script|style)\b.*?</\1>|<div class="box rsk prt".*?</div>', " ", h)
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'+./-]*", re.sub(r"<[^>]+>", " ", h)))


def link(u, text):
    return f'<a href="{E(u, quote=True)}">{E(text)}</a>'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for a in ("design", "spec", "out"):
        ap.add_argument("--" + a, required=True)
    A = ap.parse_args()
    page = open(A.design, encoding="utf-8").read()
    S = json.load(open(A.spec, encoding="utf-8"))
    err, warn = [], []
    for k in ("eyebrow", "answer", "lead", "figures", "decision_groups", "calls", "roles", "links", "fits"):
        if not S.get(k):
            err.append(f'the spec has no "{k}"')
    figs = S.get("figures") or []
    if len(figs) > 2:
        err.append(f"{len(figs)} figures: an executive view carries one complete diagram, two at most")
    if len(S.get("calls") or []) > 3:
        err.append("more than three calls: name at most three roles and what each is asked for")
    if len(S.get("risks") or []) > 6:
        err.append("more than six risks: keep the six that set the pace; the rest are in the design")
    ids = [i for g in S.get("decision_groups") or [] for i, _ in g["items"]]
    if len(ids) != len(set(ids)):
        err.append("a decision number appears twice")
    if not re.search(r"(?i)data architect", S.get("roles", "") + " ".join(c.get("who", "") for c in S.get("calls") or [])):
        err.append("the data architect is not named: the roles line and the calls name that role")
    if S.get("fits") and not 4 <= len(S["fits"].get("rules", [])) <= 6:
        err.append("fits: give four to six platform rules, each with how the design meets it and its source")
    if not S.get("set_aside"):
        warn.append("no set_aside: an architect reviewing the decisions asks which alternatives were weighed")
    if err:
        print("BLOCKED\n" + "\n".join("- " + x for x in err)); sys.exit(1)
    L = S["links"]
    out = [f'<!DOCTYPE html>\n<html lang="en-GB">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1">\n<title>{E(S["title"])}</title>\n'
           f'<meta name="description" content="{E(S.get("search", S["answer"]), quote=True)}">\n<style>{CSS}</style>\n</head>\n<body>\n<main>\n']
    chips = [f'<span class="chip"><b>Executive view</b> of the full design</span>']
    if S.get("version"):
        chips.append(f'<span class="chip">Design version <b>{E(S["version"])}</b> · {E(S.get("status", ""))}</span>')
    if S.get("ticket"):
        chips.append(f'<span class="chip">{E(S["ticket"])}</span>')
    if S.get("stands"):
        chips.append(f'<span class="chip"><b>Stands:</b> {E(S["stands"])}</span>')
    if L.get("design"):
        chips.append(f'<span class="chip">{link(L["design"], "Full design")}</span>')
    if L.get("live"):
        chips.append(f'<span class="chip">{link(L["live"], "Live design page")}</span>')
    if L.get("pull_request"):
        chips.append(f'<span class="chip">{link(L["pull_request"], "Pull request (exceptions here)")}</span>')
    out.append('<div class="top"><header><button class="motion" type="button" aria-pressed="true">Motion: on</button>'
               f'<p class="eye">{E(S["eyebrow"])}</p><h1>{E(S["answer"])}</h1><p class="lead">{S["lead"]}</p><div class="meta">{"".join(chips)}</div></header>\n')
    out.append('<div class="kpis">' + "".join(f'<div class="kpi"><b>{E(str(v))}</b><span>{E(t)}</span></div>' for v, t in S.get("kpis", [])) + "</div></div>\n")
    out.append('<div class="calls">' + "".join(f'<div class="call"><h3>{E(c["who"])}</h3><p>{c["what"]}</p></div>' for c in S["calls"]) + "</div>\n")
    n = sum(len(g["items"]) for g in S["decision_groups"])
    caps = S.get("captions") or {}
    figs_html = []
    for k, fid in enumerate(figs):
        svg, cap = cut_figure(page, fid)
        label = E(re.search(r'aria-label="([^"]*)"', svg).group(1)) if re.search(r'aria-label="([^"]*)"', svg) else ""
        head = "The whole architecture on one page" if k == 0 else "Where it stands"
        figs_html.append(f'<section class="page2"><h2>{head} <small>{"read top to bottom; a pulse along an arrow shows its direction" if k == 0 else "what is done, what waits and on whom"}</small></h2>\n'
                   f'<figure aria-label="{label}"><div class="figscroll">{svg}</div><figcaption>{E(caps.get(fid) or cap)}</figcaption></figure></section>\n')
    out.extend(figs_html)
    out.append(f'<h2>Decisions taken <small>{n} numbered; an exception is raised on the pull request by decision number</small></h2>\n<div class="groups">')
    for g in S["decision_groups"]:
        out.append(f'<div class="grp"><h3>{E(g["name"])}</h3><ul>' + "".join(f"<li><b>{E(i)}</b><span>{t}</span></li>" for i, t in g["items"]) + "</ul></div>")
    out.append("</div>\n")
    out.append('<h2>What the decision rests on <small>the recorded Exception, the fit with the platform, the alternatives weighed and what execution needs</small></h2>\n<div class="cols"><div class="col">')
    d = S.get("exception")
    box = '<div class="box exc"><h3>Recorded Exception and platform</h3>'
    if d:
        box += "<dl>" + "".join(f"<dt>{E(k)}</dt><dd>{d[f]}</dd>" for k, f in (("Status", "status"), ("Rule", "rule"), ("Instead", "instead"), ("Why", "why"), ("Until", "until"), ("Record", "record")) if d.get(f)) + "</dl>"
    else:
        box += "<p>No Exception is proposed.</p>"
    if S.get("platform"):
        box += '<ul style="margin-top:8px">' + "".join(f"<li>{x}</li>" for x in S["platform"]) + "</ul>"
    out.append(box + "</div>")
    if S.get("risks"):
        out.append('<div class="box rsk scr"><h3>Delivery risks and their mitigations</h3><ul>' + "".join(f"<li><b>{a}</b>: {b}</li>" for a, b in S["risks"]) + "</ul></div>")
    ft = S["fits"]
    out.append('</div><div class="col"><div class="box fit"><h3>Fits the platform</h3>' + (f'<p class="note" style="margin:0 0 6px">{E(ft["summary"])}</p>' if ft.get("summary") else "")
               + "<ul>" + "".join(f"<li><b>{a}</b>: {b} <i>· {E(c)}</i></li>" for a, b, c in ft["rules"]) + "</ul></div>")
    out.append('</div><div class="col">')
    if S.get("set_aside"):
        out.append('<div class="box alt"><h3>Weighed and set aside</h3><ul>' + "".join(f"<li><b>{a}</b>: {b}</li>" for a, b in S["set_aside"]) + "</ul></div>")
    if S.get("inputs"):
        out.append('<div class="box inp"><h3>Execution inputs, by supplier</h3><ul>' + "".join(f"<li><b>{E(x[0])}</b>: {x[1]}</li>" for x in S["inputs"]) + "</ul>"
                   + (f'<p class="note">{S["inputs_note"]}</p>' if S.get("inputs_note") else "") + "</div>")
    out.append("</div></div>\n")
    if S.get("risks"):  # in print the risks sit under the diagram, so that page one holds the text
        out.append('<div class="box rsk prt" aria-hidden="true"><h3>Delivery risks and their mitigations</h3><ul>' + "".join(f"<li><b>{a}</b>: {b}</li>" for a, b in S["risks"]) + "</ul></div>")
    foot = [f"<p><strong>Roles.</strong> {E(S['roles'])}</p>"]
    if S.get("not_here"):
        foot.append(f"<p><strong>Not in this design.</strong> {S['not_here']}</p>")
    foot.append("<p><strong>How this page relates to the design.</strong> It is cut from the full design and adds nothing to it: every diagram, decision, input and risk here is in the design, "
                "which also holds the C4 views, the sensitive-data inventory, the standards check and the decision history. Where the two differ, the design is the record.</p>")
    out.append('<div class="foot">' + "".join(foot) + "</div>\n</main>\n<script>" + JS + "</script>\n</body>\n</html>\n")
    doc = "".join(out)
    w = words(doc)
    if w > 1100:
        warn.append(f"{w} words outside the diagrams: above about 1,100 the text no longer fits page one; print it to PDF and count the pages")
    if re.search(r"\b(I|we|our|my)\b", re.sub(r"(?s)<figure\b.*?</figure>|<(script|style)\b.*?</\1>|<[^>]+>", " ", doc)):
        warn.append("first-person wording in the text: write by role, in the third person")
    open(A.out, "w", encoding="utf-8").write(doc)
    print(f"OK {A.out}: {len(doc.encode('utf-8')) // 1024} KB, {len(figs)} diagram(s), {n} decisions, {w} words outside the diagrams")
    for x in warn:
        print("WARN " + x)


if __name__ == "__main__":
    main()
