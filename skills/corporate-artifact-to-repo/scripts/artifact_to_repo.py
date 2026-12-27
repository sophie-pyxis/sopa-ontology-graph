"""Turn an exported Claude artifact (the design page, its markdown mirror and any data files) into a design folder for the repo.

    python3 artifact_to_repo.py --html design.html --markdown <slug>-design.md --out <work dir> --slug <source>-ingestion
        --title "<Source>: design A (source to conformed)" --kind sources|products|general --version 1 --ticket KEY-1
        --artifact-slug <id> --artifact-version <id> --artifact-url <url> --change "Added: first version" [--change ...] [--file data.json ...]
        [--executive-html executive.html --executive-artifact-slug <id> --executive-artifact-version <id> --executive-artifact-url <url>]
        [--status draft|review|accepted|retired] [--date YYYY-MM-DD] [--author-role "<title>"] [--forbid "term" ...]
        [--changelog <existing CHANGELOG.md from the repo>]

Writes <out>/<kind>/<slug>/: <slug>-design.html (the design page, bytes unchanged), <slug>-design.md (its mirror), CHANGELOG.md (new
entry on top; older entries never rewritten), design.json (provenance of each page: artifact, version, sha256; ticket, status) and
README.md; with --executive-html also <slug>-executive-view.html. The slug names the design: <source>-ingestion = design A (source to
conformed, kind sources), <source>-products = design B (published products, kind products). The mirror check and the charter check run
first. With --changelog and no --change, the status alone moves: same version, changelog untouched. The owner's title and the ticket keys come from the house profile. Exits 1 on a blocking finding and writes nothing."""
import argparse
import datetime as dt
import hashlib
import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2] / "server")]
import design_mirror
import house

KINDS = ("sources", "products", "general")
BLOCK = [(r"teams\.microsoft\.com", "Teams link"), (r"[?&]sk=[A-Za-z0-9_-]{8,}", "artifact share key"), (r"AKIA[0-9A-Z]{16}", "AWS access key id"),
         (r"-----BEGIN [A-Z ]*PRIVATE KEY-----", "private key"), (r"(?i)passcode\s*[:=]\s*\S+", "passcode"), (r"(?i)\b(password|secret|token)\s*[:=]\s*['\"][^'\"]{6,}['\"]", "credential value"),
         (r"\b(SOW|MSA|rate card)\b", "commercial term")]
WHOLE = re.compile(r"^[1-9]\d*$")  # a whole number from 1, as the charter asks


def visible(h):
    h = re.sub(r"(?s)<(script|style)[^>]*>.*?</\1>", " ", h)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h))


def check(h, forbid):
    fail, warn = [], []
    for m in re.finditer(r'<script[^>]+src=["\'](https?:)?//[^"\']+', h):
        fail.append("external script: " + m.group(0)[:120])
    ext = sorted(set(re.findall(r'(?:href|src)=["\']((?:https?:)?//[^"\']+)["\']', re.sub(r"(?s)<a\b[^>]*>", " ", h))))
    if ext:
        warn.append(f"{len(ext)} external resource(s) loaded by the page (fonts, images, styles): " + ", ".join(ext[:4]))
    t = visible(h)
    for rx, name in BLOCK:
        if re.search(rx, h):
            fail.append(f"{name} found in the page")
    for term in forbid:
        n = len(re.findall(re.escape(term), t))
        if n:
            fail.append(f'forbidden term "{term}" appears {n} time(s) in the visible text')
    fp = len(re.findall(r"\b(I|we|our|my)\b", t))
    if fp > 3:
        warn.append(f"{fp} first-person words (I, we, our, my) in the visible text: a reference architecture is written in the third person, by role")
    if len(h.encode("utf-8")) > 1_500_000:
        warn.append(f"page is {len(h.encode('utf-8')) // 1024} KB: large for a repo document")
    if not re.search(r"(?i)<title>[^<]{4,}</title>", h):
        warn.append("no <title>")
    if not re.search(r"(?i)\bdata architect\b", t):
        warn.append("the visible text never names the data architect: every design names that role (roles line, people view, asks, decision history)")
    if re.search(r"(?i)enterprise architect\s*\(approval\)", t):
        warn.append('"enterprise architect (approval)" in the visible text: the data architect gives the go or no-go; the enterprise architect rules on Exceptions and the platform')
    return fail, warn


def changelog(existing, title, version, date, lines, artifact_version, ticket, status):
    head = (f"# Changelog: {title}\n\nEvery version of this design taken into the repo, newest first. An entry is never rewritten: a correction is a new entry.\n"
            "Version rule: a whole number from 1. New content or a changed decision is the next number (a changed decision needs a new go or no-go); wording or visuals alone are not a version.\n")
    body = existing[existing.index("\n## ["):] if existing and "\n## [" in existing else "\n"
    seen = re.findall(r"^## \[(\d+)\]", existing or "", flags=re.M)
    if not lines and seen and version == max(seen, key=int):
        return existing  # only the status moved: no new entry
    if not lines:
        raise SystemExit("a new version needs at least one --change line")
    if version in seen:
        raise SystemExit(f"version {version} is already in the changelog: an entry is never rewritten, use a new version")
    if seen and int(version) < max(int(v) for v in seen):
        raise SystemExit(f"version {version} is lower than the latest in the changelog ({max(seen, key=int)})")
    groups = {}
    for ln in lines:
        k, _, v = ln.partition(":")
        k = k.strip().capitalize() if v and k.strip().lower() in ("added", "changed", "removed", "fixed", "decided") else "Changed"
        groups.setdefault(k, []).append((v or ln).strip())
    entry = f"\n## [{version}] - {date}\n\nStatus: {status} · Ticket: {ticket} · Artifact version: {artifact_version}\n"
    for k in ("Decided", "Added", "Changed", "Removed", "Fixed"):
        if groups.get(k):
            entry += f"\n### {k}\n" + "".join(f"- {x}\n" for x in groups[k])
    return head + entry + body.rstrip("\n") + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for a in ("html", "out", "slug", "title", "kind", "version", "ticket", "artifact-slug", "artifact-version"):
        ap.add_argument("--" + a, required=True)
    ap.add_argument("--artifact-url", default=""); ap.add_argument("--status", default="draft", choices=design_mirror.STATUSES)
    ap.add_argument("--date", default=dt.date.today().isoformat()); ap.add_argument("--author-role", default=house.get("owner.role", "Data architect"))
    ap.add_argument("--change", action="append", default=[]); ap.add_argument("--file", action="append", default=[]); ap.add_argument("--forbid", action="append", default=[])
    ap.add_argument("--changelog", default="")
    ap.add_argument("--markdown", default="", help="the token-dense mirror of the page (design_mirror.py draft); checked against the page and written beside it")
    for a in ("executive-html", "executive-artifact-slug", "executive-artifact-version", "executive-artifact-url"):
        ap.add_argument("--" + a, default="")
    A = ap.parse_args()
    err = []
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", A.slug): err.append("slug must be kebab-case")
    if A.kind not in KINDS: err.append("kind must be one of " + ", ".join(KINDS))
    if not WHOLE.match(A.version): err.append("version must be a whole number from 1 (a changed decision or changed content is the next number)")
    if not re.fullmatch(rf"(?:{house.key_pattern()})-\d+", A.ticket): err.append(f"ticket must look like {house.get('tracker.main_key', 'KEY')}-1 (keys in the house profile: {', '.join(house.get('tracker.keys', []))})")
    if not A.change and not A.changelog: err.append("give at least one --change line (Added:, Changed:, Removed:, Fixed: or Decided:)")
    h = open(A.html, encoding="utf-8").read()
    fail, warn = check(h, A.forbid)
    if A.executive_html:
        f2, w2 = check(open(A.executive_html, encoding="utf-8").read(), A.forbid)
        fail += ["executive view: " + x for x in f2]; warn += ["executive view: " + x for x in w2]
    md = ""
    if A.markdown:
        md = open(A.markdown, encoding="utf-8").read()
        e3, w3, _ = design_mirror.check(h, md)
        fail += ["mirror: " + x for x in e3]; warn += ["mirror: " + x for x in w3]
        if design_mirror.md_model(md)[0].get("version") != A.version:
            fail.append(f"--version {A.version} is not the version in the markdown front matter")
        if design_mirror.md_model(md)[0].get("status") != A.status:
            fail.append(f"--status {A.status} is not the status in the markdown front matter")
    else:
        warn.append("no --markdown: a design is a page and its markdown mirror, side by side (design_mirror.py draft, then check)")
    if not re.search(r'(?i)<section[^>]*id="exec"', h):
        warn.append("the page has no executive summary at the top (a section with id=exec inside Purpose)")
    if err or fail:
        print("BLOCKED\n" + "\n".join("- " + x for x in err + fail)); sys.exit(1)
    old = open(A.changelog, encoding="utf-8").read() if A.changelog and os.path.exists(A.changelog) else ""
    log = changelog(old, A.title, A.version, A.date, A.change, A.artifact_version, A.ticket, A.status)  # may stop here: nothing is written before this line
    dest = os.path.join(A.out, A.kind, A.slug); os.makedirs(dest, exist_ok=True)
    dname, xname = A.slug + "-design.html", A.slug + "-executive-view.html"
    raw = open(A.html, "rb").read(); open(os.path.join(dest, dname), "wb").write(raw)
    files = [{"path": dname, "role": "design", "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
              "artifact": {"slug": A.artifact_slug, "version": A.artifact_version, "url": A.artifact_url}}]
    if A.executive_html:
        b = open(A.executive_html, "rb").read(); open(os.path.join(dest, xname), "wb").write(b)
        files.insert(0, {"path": xname, "role": "executive-view", "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest(),
                         "artifact": {"slug": A.executive_artifact_slug, "version": A.executive_artifact_version, "url": A.executive_artifact_url}})
    if md:
        mname = A.slug + "-design.md"; mb = md.encode("utf-8"); open(os.path.join(dest, mname), "wb").write(mb)
        files.append({"path": mname, "role": "markdown-mirror", "bytes": len(mb), "sha256": hashlib.sha256(mb).hexdigest()})
    for f in A.file:
        b = open(f, "rb").read(); open(os.path.join(dest, os.path.basename(f)), "wb").write(b)
        files.append({"path": os.path.basename(f), "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()})
    open(os.path.join(dest, "CHANGELOG.md"), "w", encoding="utf-8").write(log)
    man = {"title": A.title, "slug": A.slug, "kind": A.kind, "version": A.version, "status": A.status, "date": A.date, "ticket": A.ticket, "author_role": A.author_role,
           "artifact": {"slug": A.artifact_slug, "version": A.artifact_version, "url": A.artifact_url}, "files": files}
    json.dump(man, open(os.path.join(dest, "design.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    open(os.path.join(dest, "README.md"), "w", encoding="utf-8").write(
        f"# {A.title}\n\nReference architecture ({A.kind}), version {A.version}, status **{A.status}**. Ticket: {A.ticket}. Data architect and author of this design: {A.author_role}.\n\n"
        + (f"- `{xname}`: the executive view. Two pages: the design in one sentence, one complete diagram, every numbered decision in one line, "
           "the Exceptions, the named inputs and the risks. Read this first.\n" if A.executive_html else "")
        + f"- `{dname}`: the design page. Opens with the executive summary, then every view, the inventories, the standards check and the decisions.\n"
        + (f"- `{A.slug}-design.md`: the same design in short text. Comment on it line by line; where the two differ, this file is the record.\n" if md else "")
        +
 "- `CHANGELOG.md`: every version taken into the repo, newest first.\n- `design.json`: where each page came from (artifact, version, checksum).\n\n"
        "Most repository hosts show HTML as source: download a page and open it in a browser, or open its live page.\n\n"
        + (f"Live executive view: {A.executive_artifact_url}\n\n" if A.executive_artifact_url else "")
        + (f"Live design: {A.artifact_url}\n\n" if A.artifact_url else "")
        + "To raise an exception or propose a change: comment on the pull request by decision number, or raise it on the build card and mention the data architect. "
        f"The decision is recorded here by pull request; the data architect gives the go or no-go at the {house.get('review.design', 'design review')}, "
        "and the enterprise architect rules on Exceptions and is mentioned when enterprise architecture or the platform is touched.\n")
    print(f"OK {dest}: " + ", ".join(f'{x["path"]} {x["bytes"] // 1024} KB' for x in files) + f" | version {A.version} ({A.status})")
    for w in warn:
        print("WARN " + w)


if __name__ == "__main__":
    main()
