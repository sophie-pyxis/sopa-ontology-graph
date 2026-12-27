#!/usr/bin/env python3
"""Page skin: one visual level for the tracking pages (the panel, the project manager's page, the leadership agenda, the
card board). Presentation only: it adds an icon and a colour by meaning to every section, one family of cards, a
reading-progress bar, the current section marked in the menu and two slow background lights. No word, number, link or
figure of the page changes (`same_text` proves it), everything added is aria-hidden and dropped in print, and motion
stops with the page's own motion switch and with reduced motion.

    import pgskin; html = pgskin.skin(html, "weekly" | "lead" | "panel" | "board")

Colour says what a section is about, the same on every page:
mint = where things stand and what is done · sky = explanation and reference · violet = plan and architecture ·
amber = dates, load and risk · pink = people · teal = work in the tracker and the sources.
"""
import html as _h
import re
from html.parser import HTMLParser

C = dict(mint="#b8f5d0", sky="#8fd3ff", violet="#A78BFA", amber="#f6c177", pink="#F472B6", teal="#5EEAD4", silver="#CBD5E1")

# section id -> (icon, colour)
SECTIONS = {
    "weekly": {"overview": ("eye", "mint"), "report": ("doc", "mint"), "status": ("flag", "mint"), "with-you": ("usercheck", "amber"), "questions": ("chat", "sky"),
               "platform": ("layers", "violet"), "project": ("rocket", "violet"), "sources": ("db", "teal"), "people": ("people", "pink"), "tracker": ("ticket", "teal"),
               "words": ("book", "sky"), "earlier": ("folder", "silver")},
    "panel": {"mirror": ("search", "mint"), "said": ("chat", "pink"), "lenses": ("eye", "sky"), "window": ("bulb", "violet"), "story": ("stairs", "mint"), "vault": ("trophy", "amber"),
              "overview": ("eye", "mint"), "today": ("target", "mint"), "summary": ("doc", "sky"), "meetings": ("cal", "violet"), "room": ("eye", "pink"),
              "me": ("person", "pink"), "todo": ("check", "mint"), "scripts": ("chat", "sky"), "weekly": ("mail", "teal"), "deadlines": ("clock", "amber"),
              "board": ("table", "teal"), "cards": ("ticket", "teal"), "completed": ("trophy", "mint"), "week": ("cal", "violet"), "load": ("scale", "amber"),
              "plan": ("map", "violet"), "sources": ("db", "teal"), "kpis": ("chart", "mint"), "initiative": ("trend", "mint"), "people": ("people", "pink"), "people-txt": ("people", "pink"),
              "politics": ("scale", "pink"), "questions": ("chat", "sky"), "decisions": ("gavel", "mint"), "risks": ("alert", "amber"), "artifacts": ("folder", "sky"), "glossary": ("book", "sky"),
              "rules": ("shield", "violet"), "how": ("gear", "silver")},
    "lead": {"next": ("target", "violet")},
    "board": {},
}
# heading text -> (icon, colour), first match wins; used for a heading that opens no section of its own
WORDS = [
    (r"history|earlier", "folder", "silver"), (r"risk|problem|attention", "alert", "amber"), (r"deadline|dates|holiday|time off", "cal", "amber"),
    (r"capacity|hours|load|budget", "scale", "amber"), (r"people|person|recognition|who made", "people", "pink"),
    (r"gantt|weeks|week", "cal", "violet"), (r"plan|next steps|path|goes live", "map", "violet"), (r"architecture|structure|rules", "charter", "violet"),
    (r"kpi|numbers|burn|coverage|progress|delivered|completed", "trend", "mint"), (r"decis|decid", "gavel", "mint"), (r"status|position|stands|late", "flag", "mint"),
    (r"cards|ticket|epic|board", "ticket", "teal"), (r"source|step", "db", "teal"), (r"estimate|how |why ", "bulb", "sky"),
    (r"question|script|word|gloss", "chat", "sky"),
]
LEAD_SEC = [(r"progress", "trophy", "mint"), (r"recognition", "star", "pink"), (r"position", "map", "sky"), (r"problem", "alert", "amber"), (r"plan|next", "target", "violet")]
STATUS = {"st-open": "hourglass", "st-inprogress": "refresh", "st-done": "check", "st-toconfirm": "chat", "st-everyweek": "cal"}
SKIP_H2_ID = {"gTitle", "exHead"}  # the board fills these two from script

CSS = r"""
/* page skin: presentation only */
.sk-orb{position:fixed;inset:auto -12vw -22vh auto;width:60vw;height:60vw;max-width:760px;max-height:760px;border-radius:50%;background:radial-gradient(circle at 30% 30%,#b8f5d01c,#8fd3ff0e 45%,transparent 70%);filter:blur(30px);pointer-events:none;z-index:0;animation:sk-drift 19s ease-in-out infinite alternate}
.sk-orb.b{inset:-20vh auto auto -15vw;background:radial-gradient(circle at 60% 40%,#a78bfa18,#f472b60a 45%,transparent 70%);animation-duration:23s;animation-direction:alternate-reverse}
body>nav,body>header,body>main,body>section,body>footer,body>div:not(.sk-orb):not(.sk-prog){position:relative;z-index:1}body>nav{z-index:8}
@keyframes sk-drift{to{transform:translate3d(-4vw,-5vh,0) scale(1.08)}}
@keyframes sk-pop{from{opacity:0;transform:scale(.6) rotate(-8deg)}to{opacity:1;transform:none}}
@keyframes sk-glow{0%,100%{box-shadow:0 0 0 0 color-mix(in srgb,var(--sk) 0%,transparent)}50%{box-shadow:0 0 0 6px color-mix(in srgb,var(--sk) 12%,transparent)}}
.sk-prog{position:fixed;left:0;top:0;height:3px;width:0;background:linear-gradient(90deg,#b8f5d0,#8fd3ff,#A78BFA);z-index:99;transition:width .25s ease-out;pointer-events:none}
.sk-it{display:inline-grid;place-items:center;flex:none;width:44px;height:44px;border-radius:12px;color:var(--sk,#b8f5d0);background:color-mix(in srgb,var(--sk,#b8f5d0) 14%,#0b0d0e);border:1px solid color-mix(in srgb,var(--sk,#b8f5d0) 42%,#0b0d0e);animation:sk-glow 5s ease-in-out infinite}
.sk-it svg{width:24px;height:24px;fill:none;stroke:currentColor;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round}
.sk-it.s{width:30px;height:30px;border-radius:9px}.sk-it.s svg{width:17px;height:17px}
.sk-it.x{width:18px;height:18px;border:0;background:none;animation:none;vertical-align:-3px;margin-right:4px}.sk-it.x svg{width:15px;height:15px}
h2:has(>.sk-it),h3:has(>.sk-it){display:flex;align-items:center;gap:12px;max-width:none}h3:has(>.sk-it){gap:9px}
html.sk-js h2>.sk-it,html.sk-js h3>.sk-it{opacity:0}html.sk-js .sk-in>.sk-it{animation:sk-pop .5s cubic-bezier(.2,.8,.2,1.2) both,sk-glow 5s ease-in-out .6s infinite}
[data-sk]>h2:first-of-type,h2[data-sk]{padding-bottom:12px;border-bottom:1px solid color-mix(in srgb,var(--sk) 30%,var(--line,#2a3036))}
[data-sk] ul>li::marker,[data-sk] ol>li::marker{color:var(--sk)}
[data-sk]>.why,[data-sk]>.oxwhy,[data-sk]>p.sub{border-left:3px solid var(--sk);padding:8px 14px;margin-top:12px;background:linear-gradient(90deg,color-mix(in srgb,var(--sk) 8%,transparent),transparent 75%);border-radius:0 10px 10px 0;max-width:980px}
[data-sk] dt{color:var(--sk)}[data-sk] h3{scroll-margin-top:80px}
[data-sk] table:not(.oxtb){border:1px solid var(--line,#2a3036);border-radius:14px;border-collapse:separate;border-spacing:0;overflow:hidden;background:#101417}
[data-sk] table:not(.oxtb) th{background:#151b1f;color:var(--ink2,#b9c3ca);text-transform:uppercase;letter-spacing:.04em;font-size:12.5px;border-bottom:1px solid color-mix(in srgb,var(--sk) 30%,var(--line,#2a3036))}
[data-sk] table:not(.oxtb) tr:last-child>td{border-bottom:0}[data-sk] table:not(.oxtb) tbody tr:hover>td{background:#161d21}
[data-sk] details:not(.oxd):not(.week)>summary{cursor:pointer}
nav a.sk-on{background:var(--mint,#b8f5d0);color:#0b0d0e!important;font-weight:600;border-radius:999px}
section.ox{margin-left:auto;margin-right:auto}
.sk-card,.sk-hov{transition:transform .22s ease,border-color .22s ease,box-shadow .22s ease}
.sk-hov:hover{transform:translateY(-2px);border-color:color-mix(in srgb,var(--sk,#b8f5d0) 50%,var(--line,#2a3036));box-shadow:0 10px 28px #0007}
.nomotion .sk-orb,.sopa-still .sk-orb,.nomotion .sk-it,.sopa-still .sk-it,.sk-still .sk-orb,.sk-still .sk-it{animation:none!important;opacity:1!important}
@media (prefers-reduced-motion:reduce){.sk-orb,.sk-it{animation:none!important;opacity:1!important}.sk-prog{transition:none}.sk-hov:hover{transform:none}}
@media print{.sk-orb,.sk-prog,.sk-it{display:none!important}}
"""

PAGE_CSS = {
    "weekly": r"""
.cd{position:relative;overflow:hidden;transition:transform .22s ease,border-color .22s ease,box-shadow .22s ease}.cd::before{content:"";position:absolute;inset:0 0 auto 0;height:3px;background:var(--ck,var(--line))}
.cd:has(.st-open){--ck:#f6c177}.cd:has(.st-inprogress){--ck:#8fd3ff}.cd:has(.st-done){--ck:#b8f5d0}.cd:has(.st-toconfirm){--ck:#A78BFA}.cd:has(.st-everyweek){--ck:#5EEAD4}
.cd:hover{transform:translateY(-2px);border-color:color-mix(in srgb,var(--ck,#b8f5d0) 55%,var(--line));box-shadow:0 10px 28px #0007}
.cd .st{display:inline-flex;align-items:center;color:var(--ck);border-color:color-mix(in srgb,var(--ck) 45%,var(--line))}
.two>div,.two>.why{transition:border-color .22s ease}#status .two>div:first-child{border-top:3px solid #b8f5d0}#status .two>div:last-child{border-top:3px solid #f6c177}
[data-sk] .tg{transition:background .2s ease,border-color .2s ease}[data-sk] .tg:hover{border-color:var(--sk)}
#earlier details{border-left:3px solid #CBD5E1}
""",
    "panel": r"""
.bcol{border-top:3px solid color-mix(in srgb,var(--sk,#5EEAD4) 60%,var(--line));border-radius:12px}
.bc{transition:transform .2s ease,border-color .2s ease,box-shadow .2s ease}.bc:hover{transform:translateY(-2px);border-color:color-mix(in srgb,var(--sk,#b8f5d0) 55%,var(--line));box-shadow:0 8px 22px #0007}
section.priv[data-sk]{background:linear-gradient(180deg,color-mix(in srgb,var(--sk) 5%,transparent),transparent 240px)}
[data-sk] .txt h3{display:flex;align-items:center;gap:9px}[data-sk] .txt h3::before{content:"";flex:none;width:8px;height:8px;border-radius:3px;background:var(--sk);box-shadow:0 0 0 4px color-mix(in srgb,var(--sk) 18%,transparent)}
[data-sk] .txt{border-left:1px solid color-mix(in srgb,var(--sk) 22%,var(--line));padding-left:16px}
[data-sk] .kv{border-left:3px solid var(--sk)}
#todo ol>li,#today ol>li{transition:border-color .2s ease}
""",
    "lead": r"""
h3.sec[data-sk]{border-bottom:1px solid color-mix(in srgb,var(--sk) 30%,var(--line));padding-bottom:10px}h3.sec[data-sk]>span:first-child{background:var(--sk);color:#0b0d0e}
h3.sec[data-sk]+figure,h3.sec[data-sk]+.fig{border-top:3px solid color-mix(in srgb,var(--sk) 70%,var(--line))}
.tile{position:relative;overflow:hidden;transition:transform .22s ease,border-color .22s ease}.tile::after{content:"";position:absolute;inset:0 0 auto 0;height:3px;background:linear-gradient(90deg,#b8f5d0,#8fd3ff)}.tile:hover{transform:translateY(-2px);border-color:#2f6b4c}
figure.fig{transition:border-color .22s ease,box-shadow .22s ease}figure.fig:hover{box-shadow:0 10px 30px #0006}
details.week>summary{transition:background .2s ease}details.week[open]>summary{border-bottom:1px solid color-mix(in srgb,var(--mint) 30%,var(--line))}
""",
    "board": r"""
header.top .wrap{position:relative}.sk-bhero{display:none}
@media (min-width:1240px){header.top .wrap:has(.sk-bhero){display:grid;grid-template-columns:minmax(0,1fr) 430px;column-gap:28px;align-items:start}header.top .wrap>*{grid-column:1}header.top .wrap>.tabs{grid-column:1/-1}
 .sk-bhero{display:block;grid-column:2!important;grid-row:1/span 3;align-self:center}.sk-bhero .oxhero{margin:0}}
.panel{transition:border-color .22s ease,box-shadow .22s ease}.panel:hover{border-color:color-mix(in srgb,var(--sk,#b8f5d0) 35%,var(--line));box-shadow:0 10px 30px #0005}
.panel:has(>h2>.sk-it),.panel:has(>.flex>h2>.sk-it){border-top:3px solid color-mix(in srgb,var(--sk,#b8f5d0) 65%,var(--line))}
.kpis .kpi{position:relative;overflow:hidden;transition:transform .22s ease,border-color .22s ease}.kpis .kpi::after{content:"";position:absolute;inset:0 0 auto 0;height:3px;background:linear-gradient(90deg,#b8f5d0,#8fd3ff)}
.kpis .kpi:nth-child(3n+2)::after{background:linear-gradient(90deg,#8fd3ff,#A78BFA)}.kpis .kpi:nth-child(3n)::after{background:linear-gradient(90deg,#f6c177,#F472B6)}.kpis .kpi:hover{transform:translateY(-2px);border-color:#2f6b4c}
.tabs [role=tab]{transition:background .2s ease,color .2s ease,transform .2s ease}.tabs [role=tab]:hover{transform:translateY(-1px)}
.note{border-left:3px solid #8fd3ff}
""",
}

JS = r"""(function(){var d=document,H=d.documentElement;H.classList.add('sk-js');
var bar=d.querySelector('.sk-prog');function prog(){var m=H.scrollHeight-innerHeight;if(bar)bar.style.width=(m>0?Math.min(100,scrollY/m*100):0)+'%'}
addEventListener('scroll',prog,{passive:true});addEventListener('resize',prog);prog();
var hs=[].slice.call(d.querySelectorAll('h2:has(>.sk-it),h3:has(>.sk-it)'));
if('IntersectionObserver' in window){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('sk-in');io.unobserve(e.target)}})},{rootMargin:'0px 0px -8% 0px'});hs.forEach(function(h){io.observe(h)})}
else hs.forEach(function(h){h.classList.add('sk-in')});
setTimeout(function(){hs.forEach(function(h){var r=h.getBoundingClientRect();if(r.top<innerHeight)h.classList.add('sk-in')})},900);
var links=[].slice.call(d.querySelectorAll('nav a[href^="#"]')),tg=links.map(function(a){return d.getElementById(a.getAttribute('href').slice(1))});
function spy(){var cur=-1,best=-1e9;for(var i=0;i<tg.length;i++){if(!tg[i]||!tg[i].offsetParent)continue;var y=tg[i].getBoundingClientRect().top;if(y<=130&&y>best){best=y;cur=i}}links.forEach(function(a,i){a.classList.toggle('sk-on',i===cur)})}
if(links.length){addEventListener('scroll',spy,{passive:true});spy()}
})();"""


def _ico(name, colour, cls=""):
    return f'<span class="sk-it{(" " + cls) if cls else ""}" aria-hidden="true" style="--sk:{C[colour]}"><svg viewBox="0 0 24 24"><use href="#i-{name}"/></svg></span>'


def _by_words(text, table=WORDS):
    t = re.sub(r"<[^>]+>", " ", text).lower()
    for pat, ic, col in table:
        if re.search(pat, t):
            return ic, col
    return None


def _add_style(tag, colour):
    """Give an opening tag the section colour without touching what it already carries."""
    var = f"--sk:{C[colour]}"
    if 'style="' in tag:
        tag = tag.replace('style="', f'style="{var};', 1)
    else:
        tag = tag[:-1] + f' style="{var}">'
    return tag[:-1] + ' data-sk>' if "data-sk" not in tag else tag


def skin(h, page, icons=None):
    """Return the page with the skin. Safe to call twice: a page that already has it comes back unchanged."""
    if 'id="sk-skin"' in h:
        return h
    secmap = SECTIONS.get(page, {})
    out, pos, cur, first = [], 0, None, True
    # walk the document outside <script>; headings written by script templates are left alone
    spans = [(m.start(), m.end()) for m in re.finditer(r"<script\b.*?</script>", h, flags=re.S | re.I)]
    inside = lambda i: any(a <= i < b for a, b in spans)
    pat = re.compile(r"<section\b[^>]*>|</section>|<h2\b[^>]*>|<h3 class=\"sec\">|<span class=\"st (st-[a-z]+)\">", flags=re.I)
    for m in pat.finditer(h):
        if inside(m.start()):
            continue
        tag = m.group(0)
        out.append(h[pos:m.start()])
        pos = m.end()
        low = tag.lower()
        if low.startswith("<section"):
            sid = re.search(r'id="([^"]+)"', tag)
            cur, first = (sid.group(1) if sid else None), True
            if cur in secmap:
                tag = _add_style(tag, secmap[cur][1])
        elif low == "</section>":
            cur = None
        elif low.startswith("<h2"):
            hid = re.search(r'id="([^"]+)"', tag)
            end = h.find("</h2>", pos)
            text = h[pos:end] if end > 0 else ""
            if not (hid and hid.group(1) in SKIP_H2_ID) and text.strip():
                if first and cur in secmap:
                    ic, col = secmap[cur]
                    tag += _ico(ic, col)
                else:
                    got = _by_words(text) or (("list", secmap[cur][1]) if cur in secmap else ("list", "sky"))
                    tag = _add_style(tag, got[1]) + _ico(got[0], got[1], "" if page == "board" or not (cur in secmap) else "s")
            first = False
        elif low.startswith("<h3"):
            end = h.find("</h3>", pos)
            got = _by_words(h[pos:end], LEAD_SEC) or ("list", "sky")
            close = h.find("</span>", pos)
            tag = _add_style(tag, got[1])
            if 0 < close < end:  # the icon goes after the step number
                out.append(tag + h[pos:close + 7] + _ico(got[0], got[1], "s"))
                pos = close + 7
                continue
            tag += _ico(got[0], got[1], "s")
        else:  # a status chip on a card of the project manager's page
            tag += f'<span class="sk-it x" aria-hidden="true"><svg viewBox="0 0 24 24"><use href="#i-{STATUS.get(m.group(1), "flag")}"/></svg></span>'
        out.append(tag)
    out.append(h[pos:])
    h = "".join(out)
    if 'id="i-flag"' not in h:  # the icon sprite, once
        if icons is None:
            import os
            base = os.environ.get("OXKIT_ASSETS") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "oxkit_assets")
            icons = open(os.path.join(base, "icons.svg"), encoding="utf-8").read()
        h = re.sub(r"(<body[^>]*>)", lambda m: m.group(1) + icons, h, count=1)
    deco = '<div class="sk-orb" aria-hidden="true"></div><div class="sk-orb b" aria-hidden="true"></div><div class="sk-prog" aria-hidden="true"></div>'
    tail = f'<style id="sk-skin">{CSS}{PAGE_CSS.get(page, "")}</style><script id="sk-skin-js">{JS}</script>'
    i = h.rfind("</body>")
    assert i > 0, "no </body>"
    h = h[:i] + tail + h[i:]
    return re.sub(r"(<body[^>]*>)", lambda m: m.group(1) + deco, h, count=1)


class _T(HTMLParser):
    def __init__(self):
        super().__init__()
        self.t, self.skip = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "svg"):
            self.skip += 1

    def handle_endtag(self, tag):
        if tag in ("script", "style", "svg") and self.skip:
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip and data.strip():
            self.t.append(" ".join(data.split()))


def text_of(h):
    p = _T()
    p.feed(h)
    return " ".join(p.t)


def same_text(a, b):
    """True when two pages read the same: every visible word outside script, style and drawings."""
    return text_of(a) == text_of(b)


def board(h):
    """The card board is one hand-kept page, not a built one: give it the hero and the skin once (safe to repeat)."""
    if 'id="sk-skin"' in h:
        return h
    import oxkit
    from common import house
    h = oxkit._head(h)
    h = oxkit._put(h, '<div class="tabs" role="tablist">', '<div class="ox sk-bhero" aria-hidden="true"><div class="oxhero" id="ox-hero"></div></div>')
    h = oxkit._put(h, "</body>", oxkit._script([["hero", "ox-hero", house.get("initiative.name") + ": card board", "board"]]))
    return skin(h, "board")


if __name__ == "__main__":
    import sys
    src, page, dst = sys.argv[1], sys.argv[2], sys.argv[3]
    a = open(src, encoding="utf-8").read()
    b = board(a) if page == "board" else skin(a, page)
    open(dst, "w", encoding="utf-8").write(b)
    print(page, len(a), "->", len(b), "same text:", same_text(a, b), "icons:", b.count('class="sk-it'))
