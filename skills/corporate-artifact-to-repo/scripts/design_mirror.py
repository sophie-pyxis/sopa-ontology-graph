"""Keep a design's page (the Claude artifact) and its markdown as mirrors.

    python3 design_mirror.py draft --page <slug>-design.html --out <slug>-design.md [--ticket KEY-1] [--owner "<role>"] [--date YYYY-MM-DD]
    python3 design_mirror.py check --page <slug>-design.html --md <slug>-design.md
    python3 design_mirror.py selftest

House order: the artifact is written first (visual rules), the markdown is its token-dense mirror. Page and markdown change in
the same commit and state the same facts; if they ever differ, the markdown wins. The sections and the
front matter are the charter's (`charter/reference/design-page.md`). `check` enforces it and exits 1 on any error:
  head       status, owner, version (a whole number from 1) and updated are the same on the page (<meta name="design:...">) and in the front matter
  outline    the chapters are the charter's ten sections, in its order
  titles     chapters (data-chapter; a <section data-chapter> is a chapter with its own content, as Open questions
             and Changelog are) and sections (<section> headings) of the page = the markdown's ## and ### headings, in order
  changelog  the page's changelog (<section id="changelog"> items) = the markdown's "## Changelog" entries, "- v<n> (YYYY-MM-DD): ..."
  decisions  every "**D<n>. ...**" entry of the markdown has a "Role:" line that names the role that chose
  numbers    every number in the page's visible English text (figure labels included) is in the markdown, and the reverse
  charter    the charter's own check (server/charter.py, the code behind kb_charter_check) passes; when it cannot run, that is
             printed as "charter check NOT RUN", never as a pass
`draft` writes the first mirror from a page: same chapters and sections, tables as rows, figures as title + takeaway + labels
(the reading key is dropped, the source line kept), prose condensed (articles, copulas and auxiliaries dropped, ASCII operators,
short forms: DA-arch = data architect, EA = enterprise architect, PR, prod, env, docs, repo, pipe). Review it: it is a draft."""
import argparse
import datetime as dt
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

SERVER = Path(__file__).resolve().parents[3] / "server"

VOID = {"meta", "link", "br", "hr", "img", "input", "use", "path", "circle", "rect", "line", "stop", "polygon", "polyline", "ellipse", "source", "col", "wbr", "animate", "animatemotion", "animatetransform", "set", "mpath"}
SKIP = {"script", "style", "template", "noscript", "defs", "nav"}
STATUSES = ("draft", "review", "accepted", "retired")
HEAD = ("status", "owner", "version", "updated")
OUTLINE = ("Purpose", "Scope", "Context", "Design", "Data handling", "Alternatives", "Risks", "Rollout", "Open questions", "Changelog")
ENTRY = re.compile(r"v(\d+)\s*\((\d{4}-\d{2}-\d{2})\):\s*(\S.*)")


class N:
    def __init__(s, tag, attrs, parent=None):
        s.tag, s.a, s.kids, s.parent = tag, dict(attrs), [], parent

    def cls(s):
        return (s.a.get("class") or "").split()

    def text(s):
        out = []
        for k in s.kids:
            if isinstance(k, str):
                out.append(k)
            elif k.tag not in SKIP and "pt" not in k.cls() and k.a.get("aria-hidden") != "true" and "data-design-head" not in k.a:
                out.append(k.text())
        return re.sub(r"\s+", " ", " ".join(out)).strip()

    def find(s, pred, out=None):
        out = [] if out is None else out
        for k in s.kids:
            if not isinstance(k, str):
                if pred(k):
                    out.append(k)
                k.find(pred, out)
        return out


class P(HTMLParser):
    def __init__(s):
        super().__init__(convert_charrefs=True)
        s.root = N("root", []); s.cur = s.root

    def handle_starttag(s, tag, attrs):
        n = N(tag, attrs, s.cur); s.cur.kids.append(n)
        if tag not in VOID:
            s.cur = n

    def handle_startendtag(s, tag, attrs):
        s.cur.kids.append(N(tag, attrs, s.cur))

    def handle_endtag(s, tag):
        n = s.cur
        while n is not s.root and n.tag != tag:
            n = n.parent
        if n is not s.root:
            s.cur = n.parent

    def handle_data(s, d):
        if s.cur.tag not in ("script", "style"):
            s.cur.kids.append(d)


def parse(html):
    p = P(); p.feed(html); return p.root


def page_model(html):
    root = parse(html)
    meta = {m.a.get("name", "")[7:]: m.a.get("content", "") for m in root.find(lambda n: n.tag == "meta" and n.a.get("name", "").startswith("design:"))}
    title = (root.find(lambda n: n.tag == "title") or [N("t", [])])[0].text()
    items = []  # ("chapter", title) | ("section", title, node)
    for n in root.find(lambda n: n.a.get("data-chapter") is not None or n.tag == "section"):
        if n.a.get("data-chapter") is not None:
            items.append(("chapter", n.a["data-chapter"].strip(), n if n.tag == "section" else None))
        elif n.tag == "section":
            h = n.find(lambda k: k.tag in ("h2", "h3"))
            items.append(("section", h[0].text() if h else n.a.get("id", ""), n))
    log = []
    for sec in root.find(lambda n: n.tag == "section" and n.a.get("id") == "changelog"):
        for li in sec.find(lambda k: k.tag == "li"):
            m = re.match(r"v?\s*(\d+)\s*\((\d{4}-\d{2}-\d{2})\):\s*(.*)", li.text())
            if m:
                log.append((int(m.group(1)), m.group(2), m.group(3)))
    body = (root.find(lambda n: n.tag == "body") or [root])[0]
    return meta, title, items, log, body.text()


def md_model(md):
    fm = re.match(r"\A---[ \t]*\n(.*?)^---[ \t]*$", md, re.M | re.S)
    front = dict(re.findall(r"^([A-Za-z_]+):[ \t]*([^\n#]*?)[ \t]*(?:#.*)?$", fm.group(1), re.M)) if fm else {}
    heads = [(len(m.group(1)), m.group(2).strip()) for m in re.finditer(r"^(#{2,3})[ \t]+(.+?)[ \t]*$", md, re.M)]
    cl = re.findall(r"^##[ \t]+[\d. ]*Changelog[ \t]*$(.*?)(?=^##[ \t]|\Z)", md, re.M | re.S)
    log = []
    for line in re.findall(r"^[-*+][ \t]+(.*)$", cl[-1] if cl else "", re.M):
        m = ENTRY.match(line)
        log.append((int(m.group(1)), m.group(2), m.group(3)) if m else (None, "", line))
    return front, heads, log, md[fm.end():] if fm else md


def norm(t):
    return re.sub(r"[^a-z0-9]+", " ", re.sub(r"^\d+[.)]\s*", "", t.lower())).strip()


def numbers(t):
    t = re.sub(r"\bD\d+\b", " ", t)  # a decision id is a label: on the page it may live in data-choice only
    out = set()
    for x in re.findall(r"\d[\d.,:]*\d|\d", t):
        x = re.sub(r"(?<=\d),(?=\d{3}\b)", "", x).strip(".,:")
        out.add(x)
    return out


def charter_check(md):
    """The charter's own check, through the plugin's server module: {ran, errors, warnings, why}."""
    out = {"ran": False, "errors": [], "warnings": [], "why": ""}
    sys.path.insert(0, str(SERVER))
    try:
        import charter
        r = charter.check(text=md)
        out.update(ran=bool(r.get("ran")), errors=list(r.get("errors") or []), warnings=list(r.get("warnings") or []), why=str(r.get("reason") or ""))
        if out["ran"] and not r.get("ok", True) and not out["errors"]:
            out["errors"] = ["the check failed and gave no detail"]
    except Exception as e:
        out["why"] = f"{type(e).__name__}: {e}"
    finally:
        sys.path.remove(str(SERVER))
    return out


def check(html, md):
    err, warn = [], []
    meta, _, items, plog, ptext = page_model(html)
    front, heads, mlog, mbody = md_model(md)
    for k in ("title",) + HEAD:
        if not front.get(k):
            err.append(f"markdown front matter has no '{k}'")
    if front.get("status") not in STATUSES:
        err.append(f"markdown status '{front.get('status')}' is not one of {', '.join(STATUSES)}")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", front.get("updated", "")):
        err.append(f"markdown updated '{front.get('updated')}' is not YYYY-MM-DD")
    if not re.fullmatch(r"[1-9]\d*", front.get("version", "")):
        err.append(f"markdown version '{front.get('version')}' is not a whole number from 1")
    for k in HEAD:
        if meta.get(k) != front.get(k):
            err.append(f"{k}: page says '{meta.get(k)}', markdown says '{front.get(k)}'")
    pt = [(2 if i[0] == "chapter" else 3, norm(i[1])) for i in items]
    mt = [(lvl, norm(t)) for lvl, t in heads]
    if pt != mt:
        only_p = [t for t in pt if t not in mt][:4]; only_m = [t for t in mt if t not in pt][:4]
        err.append(f"titles differ or are out of order: only on the page {only_p}; only in the markdown {only_m}" if only_p or only_m else "titles are the same but in a different order")
    chapters = [t for lvl, t in mt if lvl == 2]
    if chapters != [norm(t) for t in OUTLINE]:
        lost = [t for t in OUTLINE if norm(t) not in chapters]
        extra = [t for t in chapters if t not in [norm(o) for o in OUTLINE]]
        err.append(f"chapters are not the charter's sections: missing {lost}, not in the charter {extra}" if lost or extra else "chapters are the charter's sections, but not once each in its order")
    if any(v is None for v, _, _ in mlog):
        err.append("a changelog entry is not '- v<version> (<YYYY-MM-DD>): <what changed>'")
    vs = [v for v, _, _ in mlog if v is not None]
    if vs and (str(vs[0]) != front.get("version") or vs != list(range(vs[0], 0, -1))):
        err.append("changelog versions do not open with the design's version and run down to 1, each once")
    if [(v, d) for v, d, _ in plog] != [(v, d) for v, d, _ in mlog]:
        err.append(f"changelog: page has {[(v, d) for v, d, _ in plog]}, markdown has {[(v, d) for v, d, _ in mlog]}")
    for blk in re.split(r"(?m)^[ \t]*(?:[-*+][ \t]+)?(?=\*\*D\d+\.)", mbody)[1:]:
        did = re.match(r"\*\*(D\d+)", blk).group(1)
        by = re.search(r"(?im)^[ \t]*(?:[-*+][ \t]+)?\**Role:\**[ \t]*(\S.*)", blk)
        if not by:
            err.append(f"decision {did} names no role: add a 'Role:' line")
    pn, mn = numbers(ptext), numbers(mbody)
    if pn - mn:
        err.append(f"{len(pn - mn)} number(s) on the page are not in the markdown: " + ", ".join(sorted(pn - mn)[:25]))
    if mn - pn:
        err.append(f"{len(mn - pn)} number(s) in the markdown are not on the page: " + ", ".join(sorted(mn - pn)[:25]))
    words = lambda t: len(re.findall(r"[A-Za-z0-9][\w./%:-]*", t))
    pw, mw = words(ptext), words(mbody)
    if pw and mw / pw > 0.75:
        warn.append(f"markdown is {mw} words against {pw} on the page ({mw * 100 // pw}%): a mirror is token-dense, aim under 75%")
    ch = charter_check(md)
    err += ["charter: " + str(x) for x in ch["errors"]]
    warn += ["charter: " + str(x) for x in ch["warnings"]]
    if not ch["ran"]:
        warn.append("charter check NOT RUN (" + ch["why"] + "): do not report it as passed")
    return err, warn, {"charter_check": ch["ran"], "page_words": pw, "markdown_words": mw, "titles": len(pt), "numbers": len(pn)}


SUBS = [(r"\bHow to read:.*?(?=Source:|In short:|$)", lambda m: m.group(0) if re.search(r"\d", m.group(0)) else ""),  # a reading key with a number is a fact
        (r"\bin order to\b", "to"), (r"\binstead of\b", "vs"), (r"\bfor example\b", "e.g."), (r"\bthat is\b", "i.e."),
        (r"\bas well as\b", "+"), (r"\b(?:results? in|leads? to)\b", "->"), (r"\b(?:which means|this means|so that)\b", "=>"), (r"\b(?:is|are|was|were) not\b", "!="),
        (r"\b(?:does|do|did) not\b", "!"), (r"\bcannot\b", "can't"), (r"\bmore than\b", ">"), (r"\bless than\b", "<"), (r"\bat least\b", ">="), (r"\bat most\b", "<="),
        (r"\b(?:about|approximately|around|roughly|almost)\s+(?=\d)", "~"), (r"\b(?:versus|against)\b", "vs"), (r"\bwithout\b", "w/o"), (r"\bwith\b", "w/"), (r"\bbecause\b", "b/c"),
        (r"\bbetween\b", "btw"), (r"\bnumber of\b", "#"), (r"\bminutes?\b", "min"), (r"\bseconds?\b", "s"), (r"\bhours?\b", "h"), (r"\bpull requests?\b", "PR"),
        (r"\bproduction\b", "prod"), (r"\benvironments?\b", "env"), (r"\bdocumentation\b", "docs"), (r"\brepository\b", "repo"), (r"\bconfiguration\b", "config"),
        (r"\bdata architect\b", "DA-arch"), (r"\benterprise architect\b", "EA"), (r"\bengineering\b", "eng"), (r"\bpipelines?\b", "pipe"), (r"\bdeployments?\b", "deploy"),
        (r"\b(?:the|a|an|that|which|this|these|those|there|it|its|their|they|them|very|also|just|only|already|itself|themselves|each of|both|own)\s+", ""),
        (r"\b(?:is|are|was|were|be|been|being|has|have|had|does|do|did|will|would|can|could)\s+(?=[a-z])", ""), (r"\s+and\s+", " + "), (r"\s+of\s+the\s+", " of "),
        (r"\s+([,.;:])", r"\1"), (r"\s+", " ")]


def dense(t):
    for rx, to in SUBS:
        t = re.sub(rx, to, t, flags=re.I)
    t = re.sub(r"`", "", t)
    return t.strip()


def blocks(n, out):
    for k in n.kids:
        if isinstance(k, str):
            if k.strip():
                out.append(dense(k))
            continue
        c = k.cls()
        if k.tag in SKIP or "pt" in c or k.a.get("aria-hidden") == "true" or k.tag in ("h2", "section") or "data-design-head" in k.a:  # a nested section is its own item
            continue
        if k.a.get("data-choice"):  # a decision record: "**D<n>. ...**", then "Role:" and "Instead of:" lines
            st = k.find(lambda x: x.tag == "p"); nc = k.find(lambda x: x.tag == "small")
            out.append(f"- **{k.a['data-choice']}. {dense(st[0].text()) if st else ''}**")
            out.append(f"  Role: {k.a.get('data-role', '')}")
            if nc:
                out.append("  Instead of: " + dense(re.sub(r"^Instead of:\s*", "", nc[0].text())))
        elif k.tag in ("h3", "h4"):
            if n.tag == "section" and n.a.get("data-chapter") is None and k is n.find(lambda x: x.tag in ("h2", "h3"))[0]:
                continue  # the section's own title is already the ### heading
            out.append("#### " + k.text())
        elif k.tag == "table":
            rows = [[dense(c.text()).replace("|", "/") for c in r.find(lambda x: x.tag in ("th", "td"))] for r in k.find(lambda x: x.tag == "tr")]
            for i, r in enumerate([r for r in rows if r]):
                out.append("| " + " | ".join(r) + " |")
                if i == 0:
                    out.append("|" + "-|" * len(r))
        elif k.tag in ("ul", "ol"):
            out += ["- " + dense(li.text()) for li in k.find(lambda x: x.tag == "li")]
        elif k.tag == "figure":
            cap = k.find(lambda x: x.tag == "figcaption")
            capt = cap[0].text() if cap else ""
            rest = dense(k.text().replace(capt, " ", 1)) if capt else dense(k.text())
            out.append("- fig: " + dense(capt) + (" || " + rest if rest else ""))
        elif k.tag == "p" or "card" in c or not k.find(lambda x: x.tag in ("p", "table", "ul", "ol", "figure", "h3", "h4", "div", "section")):
            t = dense(k.text())
            if t:
                out.append(("- [card] " if "card" in c else "") + t)
        else:
            blocks(k, out)


def draft(html, ticket="", owner="", date=""):
    meta, title, items, plog, _ = page_model(html)
    ticket = ticket or meta.get("ticket", "")
    out = ["---", f"title: {title}", f"status: {meta.get('status', 'draft')}", f"owner: {meta.get('owner') or owner}", f"version: {meta.get('version', '1')}",
           f"updated: {meta.get('updated') or date}"] + ([f"ticket: {ticket}"] if ticket else []) + ["---", "",
           f"# {title}", "", "Mirror of the design page, token-dense: same chapters, sections, numbers, changelog. `->` leads to, `=>` so, `+` and, `w/` with, `w/o` without, `~` about, `!=` is not, `!` does not, `vs` instead of or against, `btw` between, `#` number of, `b/c` because. DA-arch = data architect, EA = enterprise architect, PR = pull request, pipe = pipeline.", ""]
    for it in items:
        out += [("## " if it[0] == "chapter" else "### ") + it[1], ""]
        if it[2] is None:
            continue
        if it[2].a.get("id") == "changelog":
            out += [f"- v{v} ({d}): {t}" for v, d, t in plog] + [""]
            continue
        b = []; blocks(it[2], b)
        seen = set(); out += [x for x in b if x.startswith("  ") or not (x in seen or seen.add(x))] + [""]  # a record line under a decision is never a duplicate
    return "\n".join(out)


def selftest():
    body = {"Purpose": '<section id="exec"><h3>The ask</h3><p>The nightly load takes about 14 minutes.</p></section>',
            "Design": '<p>One pipeline.</p><section><h3>Decisions</h3><div data-choice="D1" data-role="data architect"><p>Load once a night.</p><small>Instead of: hourly loads.</small></div></section>',
            "Changelog": "<ul><li><b>v1</b> (2025-10-17): first version</li></ul>"}
    page = ('<html><head><title>T</title><meta name="design:status" content="draft"><meta name="design:owner" content="Data architect"><meta name="design:version" content="1">'
            '<meta name="design:updated" content="2025-10-17"></head><body>'
            + "".join(f'<section data-chapter="{c}"' + (' id="changelog"' if c == "Changelog" else "") + f"><h2>{c}</h2>{body.get(c, '<p>None.</p>')}</section>" for c in OUTLINE) + "</body></html>")
    md = draft(page)
    own = lambda errs: [x for x in errs if not x.startswith("charter: ")]  # the charter's check has its own tests
    e = own(check(page, md)[0])
    assert not e, e
    for broken, word in ((md.replace("~14", "~15"), "number"), (md.replace("## Risks", "## Dangers"), "chapters"), (md.replace("status: draft", "status: review"), "status"),
                         (md.replace("  Role: data architect\n", ""), "names no role"), (md.replace("- v1 (2025", "- v2 (2025"), "changelog")):
        assert any(word in x for x in own(check(page, broken)[0])), word
    print("selftest ok")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=("draft", "check", "selftest"))
    ap.add_argument("--page"); ap.add_argument("--md"); ap.add_argument("--out"); ap.add_argument("--ticket", default=""); ap.add_argument("--owner", default="Data architect")
    ap.add_argument("--date", default=dt.date.today().isoformat())
    A = ap.parse_args()
    if A.cmd == "selftest":
        return selftest()
    html = open(A.page, encoding="utf-8").read()
    if A.cmd == "draft":
        open(A.out, "w", encoding="utf-8").write(draft(html, A.ticket, A.owner, A.date)); print("drafted", A.out); return
    err, warn, st = check(html, open(A.md, encoding="utf-8").read())
    print(("MIRROR OK " if not err else "MIRROR BROKEN ") + str(st))
    for x in err:
        print("- ERROR " + x)
    for x in warn:
        print("- WARN " + x)
    sys.exit(1 if err else 0)


if __name__ == "__main__":
    main()
