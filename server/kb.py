# /// script
# requires-python = ">=3.11,<3.13"
# dependencies = [
#   "mcp>=2,<3",
#   "fastembed>=0.10,<0.11",
#   "numpy>=2,<3",
# ]
# ///
"""SOPA: Shape-validated Ontology with Provenance and As-of facts. A local memory server for one person's work.

Hybrid search (SQLite FTS5 BM25 + multilingual embeddings, fused with RRF), a typed knowledge graph (graph.py), and a truth
model: authority (charter > ADRs and platform standards > repo docs > decisions > analysis > raw sources), status (current,
superseded, disputed), as-of dates (front matter, git, file name), a ledger of current facts (FT-xxx), version history for
living files, and snapshots of living artifacts (ART-xx). Answers are token-dense English.
Visual engine (diagram*.py): 45 visual types, kb_visual_pick chooser, animated and interactive boards, reading keys,
browser QA (diagram_qa.js). Comms check (comms_lint.py): UK business English house style for team-facing text.
Every name comes from the house profile (house.py). First start: the fictional demo workspace is copied to ~/.sopa/workspace.

CLI:
  uv run --script kb.py init --empty [--path DIR]     # start your own memory (the demo stays untouched if it is elsewhere)
  uv run --script kb.py index [--full]
  uv run --script kb.py search|context|facts "question"
  uv run --script kb.py history|get "ref"
  uv run --script kb.py artifacts|recent|status
  uv run --script kb.py serve            # MCP over stdio
"""
from __future__ import annotations

import difflib
import fnmatch
import hashlib
import html
import json
import os
import re
import shutil
import sqlite3
import sys
import threading
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import house

HERE = Path(__file__).resolve().parent
DATA = house.data_dir()
WORKSPACE = Path(os.environ.get("SOPA_WORKSPACE") or house.get("workspace.path") or DATA / "workspace").expanduser()
DB_PATH = DATA / f"index-{hashlib.sha1(str(WORKSPACE).encode()).hexdigest()[:8]}.sqlite"      # one index per workspace: the demo never mixes with yours
CONFIG_PATH = DATA / "config.json"
ENTITIES_PATH = WORKSPACE / "entities.json"
NOTES_DIR = DATA / "notes"
MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
VERSION = "1.0.0"
SCHEMA_VERSION = 2
CONFIG_VERSION = 1
EMBED_BATCH = 64
CHUNK_MAX = 1400
RESCAN_SECONDS = 120
HUB_DOCS = ["_meta/index.md", "_meta/changelog.md", "analysis/decisions/index.md"]
TEXT_EXT = {".md", ".txt", ".vtt", ".html", ".htm", ".yaml", ".yml", ".py", ".json", ".sql", ".csv"}
FACTS_FILE = "analysis/current-facts.md"
NO_EMBED = bool(os.environ.get("SOPA_NO_EMBED"))

# authority tier -> ranking weight (1 = highest authority)
TIER_WEIGHT = {1: 1.30, 2: 1.25, 3: 1.10, 4: 1.10, 5: 1.00, 6: 0.85}
TIER_NAME = {1: "charter", 2: "adr", 3: "repo", 4: "decision", 5: "analysis", 6: "raw"}
STATUS_WEIGHT = {"current": 1.0, "source": 1.0, "disputed": 0.8, "on-hold": 0.7, "historical": 0.45, "superseded": 0.45}

# "{workspace}", "{data}" and "{charter}" in a root are resolved when it is read, so config.json survives a move
DEFAULT_CONFIG = {
    "version": CONFIG_VERSION,
    "sources": [
        {
            "name": "workspace",
            "root": "{workspace}",
            "include": ["**/*.md", "**/*.txt", "**/*.vtt"],
            "exclude": ["README.md", "**/README.md", "_templates/**", "inbox/**", "_graph/**", "artifacts/**", "platform-repo/**"],
            "tags": [
                [FACTS_FILE, "facts"],
                ["sources/meetings/**", "meetings"],
                ["sources/messages/**", "communications"],
                ["sources/tracker/**", "tracker"],
                ["sources/**", "reference-docs"],
                ["context/standards/**", "standards"],
                ["context/**", "current-state"],
                ["analysis/decisions/**", "decisions"],
                ["analysis/**", "analysis"],
                ["roadmap/**", "roadmap"],
                ["_meta/**", "roadmap"],
            ],
            "personal": ["context/personal/**", "sources/personal/**"],
        },
        {
            "name": "platform-repo",
            "root": "{workspace}/platform-repo",
            "include": ["README.md", "platform-standards/*.md", "docs/**/*.md", "docs/**/*.html", "infra/**/*.yaml", "apps/**/*.yaml"],
            "exclude": ["**/node_modules/**", "**/.venv/**"],
            "tags": [
                ["docs/adr/**", "adr"], ["platform-standards/**", "standards"], ["README.md", "standards"],
                ["docs/reference/**", "repo-reference"], ["docs/runbooks/**", "runbooks"],
                ["docs/designs/**", "designs"], ["infra/**", "repo-config"], ["apps/**", "repo-config"],
            ],
            "git": True,
        },
        {
            "name": "charter",
            "root": "{charter}",
            "include": ["**/*.md"],
            "exclude": ["**/node_modules/**", "**/.venv/**"],
            "tags": [["principles/**", "standards"], ["reference/**", "charter-docs"], ["*.md", "standards"]],
            "git": True,
        },
        {"name": "artifacts", "root": "{workspace}/artifacts", "include": ["*.md"],
         "tags": [["**", "artifacts"]], "registry": "_registry.json"},
        {"name": "skills", "root": "{data}/corpus/skills", "include": ["**/*.md"], "tags": [["**", "skills"]]},
        {"name": "notes", "root": "{data}/notes", "include": ["**/*.md"], "tags": [["**", "curated"]]},
    ]
}


def root_of(src: dict) -> Path:
    import charter
    r = src["root"].replace("{workspace}", str(WORKSPACE)).replace("{data}", str(DATA)).replace("{charter}", str(charter.root_dir()))
    return Path(os.path.expanduser(r))

# ----------------------------------------------------------------- helpers

def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def clock() -> datetime:
    """Now, on the workspace's own clock: a demo workspace is always read on its fixed day."""
    import graph as G
    return G._now()


def log(*a):
    print("[sopa]", *a, file=sys.stderr, flush=True)


def load_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return default


def seed_workspace(kind: str = "", target: Path | None = None) -> str:
    """Fill a workspace folder that does not exist yet: "demo" copies the fictional company, "empty" makes your own start.
    A file that exists is never written over; a folder of your own without a graph gets one only from `init`."""
    asked, target = bool(kind), target or WORKSPACE
    if (target / "_graph/facts.jsonl").exists() or (not asked and target.exists() and any(target.iterdir())):
        return "kept"
    kind = kind or house.get("workspace.seed", "demo")
    if kind == "demo" and (HERE.parent / "demo/workspace").is_dir():
        shutil.copytree(HERE.parent / "demo/workspace", target, dirs_exist_ok=True)
        return "demo"
    tpl = HERE.parent / "templates/workspace"
    for f in sorted(x for x in tpl.rglob("*") if x.is_file()):
        dst = target / f.relative_to(tpl)
        if not dst.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(f, dst)
    import graph as G
    (target / "_graph").mkdir(parents=True, exist_ok=True)
    onto = house.fill_json(load_json(HERE / "ontology.default.json", {}))
    # a question about "the first source" waits until the profile names one
    onto["competency_questions"] = [q for q in onto.get("competency_questions", []) if "[[" not in json.dumps(q)]
    (target / "_graph/ontology.json").write_text(json.dumps(onto, ensure_ascii=False, indent=1), encoding="utf-8")
    (target / "_graph/facts.jsonl").touch()
    g = G.Graph(target / "_graph", actor="init")
    for name, kind_, aliases, about in house_entities():
        g.entity_put(name, kind_, aliases, about)
    for p in house.people():                                   # the roles of the profile are the first relations
        if p.get("role"):
            g.link(p["name"], "has_role", p["role"], "house.json")
        g.link(p["name"], "works_for", house.get("company.name"), "house.json")
    return "empty"


def house_entities() -> list:
    """The entities every graph starts with: the names of the house profile, then the general ones of entities.default.json."""
    h = house.HOUSE
    out = [(h["company"]["name"], "company", [h["company"].get("short", "")], h["company"].get("about", "")),
           (h["platform"]["name"], "platform", [h["platform"].get("long", "")], h["platform"].get("about", "")),
           (h["initiative"]["name"], "initiative", [], h["initiative"].get("about", ""))]
    out += [(p["name"], "person", [p.get("first", "")], p.get("ask", "")) for p in house.people()]
    out += [(r, "role", [], "") for r in dict.fromkeys(p["role"] for p in house.people() if p.get("role"))]
    out += [(s["name"], "data-source", s.get("aliases", []), s.get("about", "")) for s in h.get("sources", [])]
    out += [(t, "team", [], "") for t in h.get("teams", {}).values()]
    out += [(e["name"], e["type"], e.get("aliases", []), e.get("about", "")) for e in house.fill_json(load_json(HERE / "entities.default.json", []))]
    seen, uniq = set(), []
    for name, kind, aliases, about in out:
        if name and name not in seen:
            seen.add(name)
            uniq.append((name, kind, [a for a in aliases if a and a != name], about))
    return uniq


def ensure_home():
    DATA.mkdir(parents=True, exist_ok=True)
    NOTES_DIR.mkdir(parents=True, exist_ok=True)
    (DATA / "corpus/skills").mkdir(parents=True, exist_ok=True)
    if not CONFIG_PATH.exists():
        CONFIG_PATH.write_text(json.dumps(DEFAULT_CONFIG, indent=1, ensure_ascii=False), encoding="utf-8")
    made = seed_workspace()
    if made != "kept":
        log(f"workspace created ({made}): {WORKSPACE}")
    for f in (HERE / "corpus").glob("*.md") if (HERE / "corpus").exists() else []:
        dst = DATA / "corpus/skills" / f.name
        if not dst.exists() or dst.read_bytes() != f.read_bytes():
            dst.write_text(f.read_text(encoding="utf-8"), encoding="utf-8")


def glob_match(rel: str, pattern: str) -> bool:
    if fnmatch.fnmatch(rel, pattern):
        return True
    if pattern.startswith("**/") and fnmatch.fnmatch(rel, pattern[3:]):
        return True
    if pattern.endswith("/**") and (rel == pattern[:-3] or rel.startswith(pattern[:-3] + "/")):
        return True
    if "/**/" in pattern and fnmatch.fnmatch(rel, pattern.replace("/**/", "/")):
        return True
    return False


def norm(s: str) -> str:
    import unicodedata
    s = unicodedata.normalize("NFKD", s)
    return "".join(c for c in s if not unicodedata.combining(c)).lower()

# ----------------------------------------------------------------- text extraction

VTT_TS = re.compile(r"^\d\d:\d\d(:\d\d)?\.\d+\s+-->")


def read_text(path: Path) -> str:
    raw = path.read_bytes()
    try:
        t = raw.decode("utf-8")
    except UnicodeDecodeError:
        t = raw.decode("latin-1")
    ext = path.suffix.lower()
    if ext == ".vtt":
        out = []
        for line in t.splitlines():
            s = line.strip()
            if not s or s == "WEBVTT" or VTT_TS.match(s) or re.fullmatch(r"[0-9a-f-]+/\d+-\d+", s):
                continue
            s = re.sub(r"<v ([^>]+)>", r"\1: ", s).replace("</v>", "")
            out.append(s)
        t = "\n".join(out)
    elif ext in (".html", ".htm"):
        t = re.sub(r"(?is)<(script|style|svg)[^>]*>.*?</\1>", " ", t)
        t = re.sub(r"(?i)<h([1-4])[^>]*>", lambda m: "\n\n" + "#" * int(m.group(1)) + " ", t)
        t = re.sub(r"(?i)</h[1-4]>", "\n", t)
        t = re.sub(r"(?i)<(p|li|tr|br|div)[^>]*>", "\n", t)
        t = re.sub(r"(?i)</t[dh]>", " | ", t)
        t = re.sub(r"<[^>]+>", " ", t)
        t = html.unescape(t)
        t = re.sub(r"[ \t]+", " ", t)
        t = re.sub(r"\n\s*\n+", "\n\n", t)
    return t


FRONT = re.compile(r"\A---\n(.*?)\n---\n", re.S)


def frontmatter(text: str) -> tuple[dict, str]:
    m = FRONT.match(text)
    if not m:
        return {}, text
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip().strip('"')
    return meta, text[m.end():]


DATE_IN_NAME = re.compile(r"(20\d\d-\d\d-\d\d)")


def doc_title(meta: dict, body: str, rel: str) -> str:
    for k in ("titulo", "title", "name"):
        if meta.get(k):
            return meta[k]
    m = re.search(r"^#\s+(.+)$", body, re.M)
    if m:
        return m.group(1).strip()
    return Path(rel).stem


def doc_date(meta: dict, rel: str) -> str:
    for k in ("data", "date", "atualizado", "updated"):
        if meta.get(k) and re.match(r"20\d\d-\d\d-\d\d", meta[k]):
            return meta[k][:10]
    m = DATE_IN_NAME.search(rel)
    return m.group(1) if m else ""


HEAD = re.compile(r"^(#{1,4})\s+(.+?)\s*$", re.M)


def chunk_markdown(body: str) -> list[tuple[str, str]]:
    """Split by headings; keep the heading path; cap size at paragraph breaks."""
    parts: list[tuple[str, str]] = []
    stack: list[str] = []
    pos = 0
    sections = []
    for m in HEAD.finditer(body):
        sections.append((pos, m.start(), list(stack)))
        level = len(m.group(1))
        stack = stack[: level - 1] + [m.group(2)]
        pos = m.start()
    sections.append((pos, len(body), list(stack)))
    for start, end, path in sections:
        text = body[start:end].strip()
        if not text:
            continue
        heading = " > ".join(path)
        parts.extend((heading, piece) for piece in split_size(text))
    return parts


def split_size(text: str, size: int = CHUNK_MAX) -> list[str]:
    if len(text) <= size:
        return [text]
    out, cur = [], ""
    for para in re.split(r"\n\s*\n", text):
        if len(para) > size:
            if cur:
                out.append(cur)
                cur = ""
            for i in range(0, len(para), size - 200):
                out.append(para[i:i + size])
            continue
        if len(cur) + len(para) + 2 > size and cur:
            out.append(cur)
            cur = para
        else:
            cur = f"{cur}\n\n{para}" if cur else para
    if cur:
        out.append(cur)
    return out


def chunk_plain(text: str, size: int = CHUNK_MAX, overlap: int = 200) -> list[tuple[str, str]]:
    lines, out, cur = text.splitlines(), [], ""
    for line in lines:
        if len(cur) + len(line) + 1 > size and cur:
            out.append(("", cur))
            cur = cur[-overlap:] + "\n" + line
        else:
            cur = f"{cur}\n{line}" if cur else line
    if cur.strip():
        out.append(("", cur))
    return out

# ----------------------------------------------------------------- entities and IDs

ID_PATTERNS = [
    ("source", re.compile(r"\bF\d{3}\b")),
    ("decision", re.compile(r"\bDEC-\d{3}\b")),
    ("risk", re.compile(r"\bR-\d{2}\b")),
    ("question", re.compile(r"\bQ-\d{3}\b")),
    ("conflict", re.compile(r"\bC-\d{3}\b")),
    ("jira", re.compile(r"\b(?:" + house.key_pattern() + r")-\d{2,6}\b")),
    ("adr", re.compile(r"\bADR[ -]?0*(\d{1,4})\b", re.I)),
    ("rule", re.compile(r"\b((?:principles/)?[a-z-]+(?:/[a-z-]+)?\.md) §(\d+(?:\.\d+)?)")),
]


def normalize_id(kind: str, m: re.Match) -> str:
    if kind == "adr":
        return f"ADR-{int(m.group(1)):04d}"
    if kind == "rule":
        return f"{m.group(1)} §{m.group(2)}"
    return m.group(0).upper()


def defined_id(source: str, rel: str) -> str | None:
    name = Path(rel).name
    m = re.match(r"(F\d{3})_", name)
    if m:
        return m.group(1)
    m = re.match(r"(DEC-\d{3})_", name)
    if m:
        return m.group(1)
    if source == "platform-repo":
        m = re.match(r"docs/adr/(\d{4})-", rel)
        if m:
            return f"ADR-{m.group(1)}"
    return None


class Aliases:
    """Canonical names. Short acronyms (<=5 chars with a capital) match case-sensitively on the raw text,
    so a short code never matches an ordinary word; everything else matches case- and accent-insensitively."""

    def __init__(self, entities: list[dict]):
        self.entities = entities
        self.by_name = {e["name"]: e for e in entities}
        loose, strict = [], []
        for e in entities:
            for a in {e["name"], *e.get("aliases", [])}:
                if len(a) < 2:
                    continue
                if len(a) <= 5 and any(ch.isupper() for ch in a):
                    strict.append((a, e["name"]))
                else:
                    loose.append((norm(a), e["name"]))
        self.loose = {}
        for a, n in sorted(loose, key=lambda p: -len(p[0])):
            self.loose.setdefault(a, n)
        self.strict = {}
        for a, n in sorted(strict, key=lambda p: -len(p[0])):
            self.strict.setdefault(a, n)
        la = "|".join(re.escape(a) for a in self.loose)
        sa = "|".join(re.escape(a) for a in self.strict)
        self.rx_loose = re.compile(rf"(?<![\w-])({la})(?![\w-])") if la else None
        self.rx_strict = re.compile(rf"(?<![\w-])({sa})(?![\w-])") if sa else None

    def find(self, text: str) -> Counter:
        c = Counter()
        if self.rx_loose:
            for m in self.rx_loose.finditer(norm(text)):
                c[self.loose[m.group(1)]] += 1
        if self.rx_strict:
            for m in self.rx_strict.finditer(text):
                c[self.strict[m.group(1)]] += 1
        return c

# ----------------------------------------------------------------- the index

ID_PATTERNS += [
    ("fact", re.compile(r"\bFT-\d{3,}\b")),
    ("artifact", re.compile(r"\bART-\d{2}\b")),
]

SCHEMA = """
PRAGMA journal_mode=WAL;
CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY, v TEXT);
CREATE TABLE IF NOT EXISTS docs(id INTEGER PRIMARY KEY, path TEXT UNIQUE, source TEXT, rel TEXT,
  title TEXT, date TEXT, tags TEXT, personal INT, sha TEXT, mtime REAL, size INT, defines TEXT, indexed_at TEXT,
  tier INT, status TEXT, as_of TEXT, lang TEXT);
CREATE TABLE IF NOT EXISTS chunks(id INTEGER PRIMARY KEY, doc_id INT, ord INT, heading TEXT, text TEXT, vec BLOB, h TEXT);
CREATE INDEX IF NOT EXISTS chunks_doc ON chunks(doc_id);
CREATE VIRTUAL TABLE IF NOT EXISTS fts USING fts5(title, heading, text, tokenize='porter unicode61 remove_diacritics 2');
CREATE TABLE IF NOT EXISTS mentions(name TEXT, kind TEXT, doc_id INT, chunk_id INT, n INT);
CREATE INDEX IF NOT EXISTS mentions_name ON mentions(name);
CREATE INDEX IF NOT EXISTS mentions_doc ON mentions(doc_id);
CREATE INDEX IF NOT EXISTS mentions_chunk ON mentions(chunk_id);
CREATE TABLE IF NOT EXISTS links(src INT, dst_path TEXT);
CREATE TABLE IF NOT EXISTS vec_cache(h TEXT PRIMARY KEY, vec BLOB);
CREATE TABLE IF NOT EXISTS facts(id TEXT PRIMARY KEY, topic TEXT, fact TEXT, since TEXT, src TEXT, was TEXT, vec BLOB);
CREATE VIRTUAL TABLE IF NOT EXISTS facts_fts USING fts5(id, topic, fact, was, tokenize='porter unicode61 remove_diacritics 2');
CREATE TABLE IF NOT EXISTS versions(path TEXT, rel TEXT, source TEXT, sha TEXT, as_of TEXT, seen_at TEXT,
  added INT, removed INT, diff TEXT);
CREATE INDEX IF NOT EXISTS versions_path ON versions(path);
CREATE TABLE IF NOT EXISTS history(id INTEGER PRIMARY KEY, path TEXT, rel TEXT, source TEXT, heading TEXT, text TEXT,
  as_of TEXT, superseded_at TEXT);
CREATE VIRTUAL TABLE IF NOT EXISTS history_fts USING fts5(heading, text, tokenize='porter unicode61 remove_diacritics 2');
"""

STATUS_RX = [
    (re.compile(r"in[- ]part|em parte|parcial", re.I), "partial"),
    (re.compile(r"supersed|substitu", re.I), "superseded"),
    (re.compile(r"suspen|histor|deprecat|obsolet|archiv", re.I), "historical"),
    (re.compile(r"on[- ]hold|em espera|pausad", re.I), "on-hold"),
    (re.compile(r"conflit|conflict|disput", re.I), "disputed"),
]
STATUS_WEIGHT["partial"] = 0.7
WANTS_HISTORY = re.compile(r"antes|hist[oó]r|history|previous|anterior|evolu|timeline|linha do tempo|\bwas\b|"
                           r"mudou|mudan|changed|what changed|o que mudou|vers[aã]o anterior|older")
WANTS_DECISIONS = re.compile(r"decid|decis|decided|decision|acordad|combinad|agreed")
WANTS_HUBS = re.compile(r"mudou|mudan|changed|recent|changelog|[íi]ndice|index|fontes catalog|migration")
FACT_LINE = re.compile(r"^- (FT-\d{3,}) \[([^\]]+)\] (.+?) @(\d{4}-\d{2}(?:-\d{2})?) <([^>]*)>(?: ~was: (.+?))?\s*$")
PT_WORDS = re.compile(r"\b(não|são|também|então|está|uma|para|com|que|dos|das|pelo|pela|isso|mas)\b", re.I)
EN_WORDS = re.compile(r"\b(the|and|with|that|this|from|which|is|are|for|of)\b", re.I)
SENT_SPLIT = re.compile(r"(?<=[.;!?])\s+(?=[A-Z0-9\[(*`\"-])|\n+")
NON_ASCII = re.compile(r"[^\x00-\x7f]")


def detect_lang(text: str) -> str:
    s = text[:8000]
    return "pt" if len(PT_WORDS.findall(s)) > 1.2 * len(EN_WORDS.findall(s)) else "en"


def est_tokens(text: str) -> int:
    """Conservative token estimate (English ~4.2 characters a token, Portuguese ~3.3)."""
    return int(len(text) / 3.6 + 0.5 * len(NON_ASCII.findall(text))) + 1


def doc_profile(source: str, rel: str, meta: dict) -> tuple[int, str]:
    status = "current"
    for rx, s in STATUS_RX:
        if rx.search(meta.get("status", "")):
            status = s
            break
    if source == "charter":
        tier = 1 if rel.startswith("principles/") else 5
    elif source == "platform-repo":
        tier = 2 if rel.startswith(("docs/adr/", "platform-standards/")) else 3
    elif source == "workspace":
        if rel == FACTS_FILE:
            tier = 2
        elif rel.startswith("sources/"):
            tier, status = 6, ("source" if status == "current" else status)
        elif rel.startswith("analysis/decisions/DEC-"):
            tier = 4
        elif rel.startswith(("roadmap/message-", "roadmap/recap-")):
            tier, status = 6, ("historical" if status == "current" else status)
        else:
            tier = 5
    elif source == "notes":
        tier = 4
    elif source == "artifacts":
        tier = 5
    else:
        tier = 6
    return tier, status


def doc_as_of(meta: dict, rel: str, git_date: str | None, mtime: float) -> str:
    for k in ("updated", "atualizado", "snapshot_at", "date", "data"):
        v = meta.get(k, "")
        if re.match(r"20\d\d-\d\d-\d\d", v):
            return v[:10]
    m = DATE_IN_NAME.search(rel)
    if m:
        return m.group(1)
    if git_date:
        return git_date
    return datetime.fromtimestamp(mtime).strftime("%Y-%m-%d")


def defines_for(source: str, rel: str, meta: dict) -> str:
    if re.fullmatch(r"ART-\d{2}", meta.get("id", "")):
        return meta["id"]
    return defined_id(source, rel) or ""


def git_dates(root: Path) -> dict:
    """rel path -> date of its last commit, one git call per repo."""
    import subprocess
    try:
        out = subprocess.run(["git", "-C", str(root), "log", "--format=@%cs", "--name-only", "-n", "600"],
                             capture_output=True, text=True, timeout=30).stdout
    except Exception:
        return {}
    dates, cur = {}, None
    for line in out.splitlines():
        if line.startswith("@"):
            cur = line[1:]
        elif line.strip() and cur:
            dates.setdefault(line.strip(), cur)
    return dates


def embed_text(title: str, heading: str, text: str) -> str:
    return f"{title} | {heading}\n{text}"[:2000]


def chunk_hash(s: str) -> str:
    return hashlib.sha1(s.encode("utf-8")).hexdigest()[:20]


def diff_summary(old: str, new: str, limit: int = 600) -> tuple[int, int, str]:
    added = removed = 0
    sample: list[str] = []
    size = 0
    for line in difflib.unified_diff(old.splitlines(), new.splitlines(), lineterm="", n=0):
        if line.startswith(("+++", "---", "@@")):
            continue
        if line.startswith("+"):
            added += 1
        elif line.startswith("-"):
            removed += 1
        body = line[1:].strip()
        if body and size < limit:
            sample.append(line[0] + " " + body[:160])
            size += len(sample[-1])
    return added, removed, "\n".join(sample)[:limit]


def query_terms(q: str) -> list[str]:
    stop = {"de", "da", "do", "das", "dos", "e", "o", "a", "os", "as", "que", "em", "no", "na", "para", "por",
            "com", "um", "uma", "the", "of", "to", "and", "in", "is", "what", "how", "qual", "quais", "como",
            "onde", "quem", "se", "ou", "on", "for", "it", "who", "which", "does", "do", "regra", "rule"}
    return [t[:6] for t in re.findall(r"[\w§.-]+", norm(q)) if len(t) > 2 and t not in stop]


def extract(text: str, terms: list[str], max_chars: int) -> str:
    """Keep the sentences that carry the query terms or IDs, in their original order."""
    text = re.sub(r"(?m)^#{1,6} .*$", "", text).replace("\\_", "_")
    sents = [re.sub(r"\s+", " ", s).strip(" -*") for s in SENT_SPLIT.split(text)]
    sents = [s for s in sents if len(s) > 3]
    if sum(len(s) + 1 for s in sents) <= max_chars:
        return " ".join(sents)
    def score(s: str) -> float:
        n = norm(s)
        hit = sum(1 for t in terms if t in n)
        ids = any(rx.search(s) for _, rx in ID_PATTERNS)
        return hit + (0.5 if ids else 0)
    order = sorted(range(len(sents)), key=lambda i: (-score(sents[i]), i))
    keep, size = [], 0
    for i in order:
        if score(sents[i]) <= 0 and keep:
            break
        if size + len(sents[i]) + 3 > max_chars:
            continue
        keep.append(i)
        size += len(sents[i]) + 3
    if not keep:
        return sents[0][:max_chars]
    return " … ".join(sents[i] for i in sorted(keep))


class KB:
    def __init__(self):
        ensure_home()
        self.lock = threading.RLock()
        self.need_full = False
        self.db = self._open_db()
        self.config = self._load_config()
        self.entities = load_json(ENTITIES_PATH, [])
        self.aliases = Aliases(self.entities)
        self.model = None
        self.model_state = "disabled" if NO_EMBED else "cold"
        self.mat = None
        self.mat_ids = None
        self.last_scan = 0.0
        self.scanning = False
        self.last_report: dict = {}

    # ---------- setup and migration
    def _open_db(self):
        old_vecs: list[tuple[str, bytes]] = []
        if DB_PATH.exists():
            db = sqlite3.connect(DB_PATH)
            try:
                ver = db.execute("SELECT v FROM meta WHERE k='schema_version'").fetchone()
            except sqlite3.Error:
                ver = None
            if not ver or int(ver[0]) < SCHEMA_VERSION:
                try:  # keep every embedding: an unchanged chunk is never embedded twice
                    for t, hd, tx, vec in db.execute(
                            "SELECT d.title, c.heading, c.text, c.vec FROM chunks c JOIN docs d ON d.id=c.doc_id "
                            "WHERE c.vec IS NOT NULL"):
                        old_vecs.append((chunk_hash(embed_text(t, hd, tx)), vec))
                except sqlite3.Error:
                    pass
                db.close()
                bak = DATA / "index.old.bak.sqlite"
                for suffix in ("", "-wal", "-shm"):
                    src = Path(str(DB_PATH) + suffix)
                    if src.exists():
                        src.replace(Path(str(bak) + suffix))
                self.need_full = True
                log(f"schema upgrade -> v{SCHEMA_VERSION}: kept {len(old_vecs)} embeddings, full rescan needed")
            else:
                db.close()
        else:
            self.need_full = True
        db = sqlite3.connect(DB_PATH, check_same_thread=False)
        db.executescript(SCHEMA)
        if old_vecs:
            db.executemany("INSERT OR IGNORE INTO vec_cache VALUES(?,?)", old_vecs)
        db.execute("INSERT OR REPLACE INTO meta VALUES('schema_version', ?)", (str(SCHEMA_VERSION),))
        db.commit()
        return db

    def _load_config(self) -> dict:
        cfg = load_json(CONFIG_PATH, DEFAULT_CONFIG)
        if cfg.get("version", 1) < CONFIG_VERSION:
            names = {s["name"] for s in DEFAULT_CONFIG["sources"]}
            extra = [s for s in cfg.get("sources", []) if s["name"] not in names]
            new = json.loads(json.dumps(DEFAULT_CONFIG))
            new["sources"] += extra
            for k in ("downweight",):
                if k in cfg:
                    new[k] = cfg[k]
            CONFIG_PATH.write_text(json.dumps(new, indent=1, ensure_ascii=False), encoding="utf-8")
            log(f"config upgraded to v{CONFIG_VERSION}")
            self.need_full = True
            cfg = new
        return cfg

    # ---------- embeddings
    def load_model(self):
        if NO_EMBED:
            return None
        if self.model is not None:
            return self.model
        self.model_state = "loading"
        from fastembed import TextEmbedding
        self.model = TextEmbedding(MODEL_NAME, cache_dir=str(DATA / "models"))
        self.model_state = "ready"
        return self.model

    def embed(self, texts: list[str]):
        import numpy as np
        vecs = np.array(list(self.load_model().embed(texts, batch_size=EMBED_BATCH)), dtype="float32")
        vecs /= np.linalg.norm(vecs, axis=1, keepdims=True) + 1e-9
        return vecs

    def load_matrix(self):
        import numpy as np
        with self.lock:
            rows = self.db.execute("SELECT id, vec FROM chunks WHERE vec IS NOT NULL").fetchall()
        if not rows:
            self.mat, self.mat_ids = None, None
            return
        self.mat_ids = np.array([r[0] for r in rows])
        self.mat = np.frombuffer(b"".join(r[1] for r in rows), dtype="float32").reshape(len(rows), -1)

    # ---------- scanning
    def source_cfg(self, name: str) -> dict | None:
        return next((s for s in self.config["sources"] if s["name"] == name), None)

    # ---------- the knowledge graph (JSONL, inside the workspace)
    def workspace_root(self):
        src = self.source_cfg("workspace")
        return root_of(src) if src else None

    def graph(self):
        """The graph in "<workspace>/_graph": held in memory, read again whenever a file there or the facts view changes.
        A view edited by hand is taken in as a write before it is rewritten, never overwritten. None until the workspace has one."""
        import graph as G
        root = self.workspace_root()
        folder = root / "_graph" if root else None
        if not folder or not (folder / "facts.jsonl").exists():
            return None
        view = root / FACTS_FILE

        def stamp():
            return (max((p.stat().st_mtime for p in folder.glob("*.json*")), default=0), view.stat().st_mtime if view.exists() else 0,
                    ENTITIES_PATH.stat().st_mtime if ENTITIES_PATH.exists() else 0)

        with self.lock:
            if getattr(self, "_graph", None) is None or self._graph_stamp != stamp():
                g = G.Graph(folder, actor="server")
                try:
                    took = g.sync_view(view)
                    if took.get("edited") or took.get("added"):
                        log("facts view: hand edits taken in:", {k: v for k, v in took.items() if v})
                    if took.get("view") == "rewritten":
                        self.last_scan = 0                     # the index reads the view: scan it again soon
                except Exception as e:
                    log("facts view sync failed:", type(e).__name__, str(e)[:200])
                try:
                    self.sync_entities(g)
                except Exception as e:
                    log("entities sync failed:", type(e).__name__, str(e)[:200])
                self._graph, self._graph_stamp = g, stamp()
            return self._graph

    def sync_entities(self, g):
        """entities.json (the alias list the document index uses) and the graph's nodes say the same thing: an entity or an
        alias typed into entities.json is taken into the graph, then the file is written from the nodes. Nothing is dropped."""
        ents = load_json(ENTITIES_PATH, [])
        types = g.onto.get("entity_types", {})
        for e in ents:
            n = g.nodes.get(e["name"])
            new_alias = set(e.get("aliases", [])) - set((n or {}).get("aliases", [])) - {e["name"]}
            if (not n or new_alias or (e.get("about") and not n.get("about"))) and (n or e.get("type", "concept") in types or not types):
                g.entity_put(e["name"], (n or {}).get("entityType") or e.get("type", "concept"), sorted(new_alias), "" if (n or {}).get("about") else e.get("about", ""))
        keep = [e for e in ents if e["name"] not in g.nodes]   # a type the ontology does not know: left as it is
        # a node made from a reference (a meeting, a ticket, a rule, a link) stays in the graph only: the document index
        # does not look for it, so saving a fact never forces every document to be read again
        out = [{"name": n["name"], "type": n.get("entityType", "concept"), "aliases": n.get("aliases", []), "about": n.get("about", "")} for n in g.nodes.values() if not n.get("auto")] + keep
        if out != ents:
            names = lambda xs: sorted((e["name"], tuple(sorted(e.get("aliases", [])))) for e in xs)
            ENTITIES_PATH.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
            self.entities, self.aliases = out, Aliases(out)
            if names(out) != names(ents):                      # new names or aliases: every document is read again for mentions
                self.last_scan, self.need_full = 0, True       # (a new definition or type changes no mention: no rescan)

    def graph_changed(self, result: dict, entity: str = "") -> dict:
        """After a governed write: bring the facts view in step (graph() does it), keep entities.json in step, rescan."""
        g = self.graph()
        if not g or "error" in result or "unchanged" in result:
            return result
        self.last_scan = 0
        self.safe_scan()
        return result

    def iter_files(self):
        for src in self.config["sources"]:
            root = root_of(src)
            if not root.exists():
                continue
            for dirpath, dirnames, files in os.walk(root):
                dirnames[:] = [d for d in dirnames if not d.startswith(".") and d != "_graph"]   # the graph is read by graph.py, never as documents
                for f in files:
                    p = Path(dirpath) / f
                    if p.suffix.lower() not in TEXT_EXT or f.startswith("."):
                        continue
                    rel = p.relative_to(root).as_posix()
                    if not any(glob_match(rel, g) for g in src.get("include", ["**"])):
                        continue
                    if any(glob_match(rel, g) for g in src.get("exclude", [])):
                        continue
                    tags = sorted({t for g, t in src.get("tags", []) if glob_match(rel, g)})[:2]
                    personal = int(any(glob_match(rel, g) for g in src.get("personal", [])))
                    if personal:
                        tags = sorted(set(tags) | {"personal"})
                    yield src, root, p, rel, tags, personal

    def scan(self, full: bool = False) -> dict:
        if self.scanning:
            return {"status": "already running"}
        self.scanning = True
        full = full or self.need_full
        t0 = time.time()
        added = changed = removed = 0
        pending: list[int] = []
        try:
            seen = set()
            todo = []
            gd: dict[str, dict] = {}
            with self.lock:
                known = {r[0]: (r[1], r[2], r[3]) for r in self.db.execute("SELECT path, mtime, size, sha FROM docs")}
            for src, root, p, rel, tags, personal in self.iter_files():
                key = str(p)
                seen.add(key)
                st = p.stat()
                old = known.get(key)
                if not full and old and old[0] == st.st_mtime and old[1] == st.st_size:
                    continue
                sha = hashlib.sha256(p.read_bytes()).hexdigest()
                if not full and old and old[2] == sha:
                    with self.lock:
                        self.db.execute("UPDATE docs SET mtime=?, size=? WHERE path=?", (st.st_mtime, st.st_size, key))
                    continue
                if src.get("git") and src["name"] not in gd:
                    gd[src["name"]] = git_dates(root)
                todo.append((src["name"], p, rel, tags, personal, st, sha, bool(old), gd.get(src["name"], {}).get(rel)))
            for key in set(known) - seen:
                self.delete_doc(key, keep_history=True)
                removed += 1
            for source, p, rel, tags, personal, st, sha, existed, gdate in todo:
                pending += self.index_doc(source, p, rel, tags, personal, st, sha, gdate)
                changed += existed
                added += not existed
            if pending:
                self.embed_chunks(pending)
            self.embed_facts()
            with self.lock:
                self.db.execute("INSERT OR REPLACE INTO meta VALUES('last_scan', ?)", (now_iso(),))
                self.db.commit()
            if todo or removed or self.mat is None:
                self.load_matrix()
            self.need_full = False
        finally:
            self.scanning = False
            self.last_scan = time.time()
        self.last_report = {"added": added, "changed": changed, "removed": removed, "embedded": len(pending),
                            "seconds": round(time.time() - t0, 2), "at": now_iso()}
        return self.last_report

    def delete_doc(self, path: str, keep_history: bool = False):
        with self.lock:
            row = self.db.execute("SELECT id, rel, source, as_of FROM docs WHERE path=?", (path,)).fetchone()
            if not row:
                return
            did = row[0]
            if keep_history:
                now = now_iso()
                for hd, tx in self.db.execute("SELECT heading, text FROM chunks WHERE doc_id=?", (did,)).fetchall():
                    cur = self.db.execute("INSERT INTO history(path, rel, source, heading, text, as_of, superseded_at)"
                                          " VALUES(?,?,?,?,?,?,?)", (path, row[1], row[2], hd, tx, row[3], now))
                    self.db.execute("INSERT INTO history_fts(rowid, heading, text) VALUES(?,?,?)", (cur.lastrowid, hd, tx))
                self.db.execute("INSERT INTO versions VALUES(?,?,?,?,?,?,?,?,?)",
                                (path, row[1], row[2], "deleted", row[3], now, 0, 0, "file removed"))
            ids = [r[0] for r in self.db.execute("SELECT id FROM chunks WHERE doc_id=?", (did,))]
            self.db.executemany("DELETE FROM fts WHERE rowid=?", [(i,) for i in ids])
            self.db.execute("DELETE FROM chunks WHERE doc_id=?", (did,))
            self.db.execute("DELETE FROM mentions WHERE doc_id=?", (did,))
            self.db.execute("DELETE FROM links WHERE src=?", (did,))
            self.db.execute("DELETE FROM docs WHERE id=?", (did,))

    def index_doc(self, source, p: Path, rel, tags, personal, st, sha, git_date=None) -> list[int]:
        text = read_text(p)
        meta, body = frontmatter(text) if p.suffix.lower() == ".md" else ({}, text)
        title = doc_title(meta, body, rel)
        date = doc_date(meta, rel)
        tier, status = doc_profile(source, rel, meta)
        as_of = doc_as_of(meta, rel, git_date, st.st_mtime)
        lang = detect_lang(body)
        defines = defines_for(source, rel, meta)
        pieces = chunk_markdown(body) if p.suffix.lower() in (".md", ".html", ".htm") else chunk_plain(body)
        key, now = str(p), now_iso()
        with self.lock:
            prev = self.db.execute("SELECT id, sha, as_of FROM docs WHERE path=?", (key,)).fetchone()
            old_chunks = self.db.execute("SELECT heading, text FROM chunks WHERE doc_id=? ORDER BY ord",
                                         (prev[0],)).fetchall() if prev else []
            has_version = self.db.execute("SELECT 1 FROM versions WHERE path=? LIMIT 1", (key,)).fetchone()
        self.delete_doc(key)
        ids_to_embed = []
        with self.lock:
            cur = self.db.execute(
                "INSERT INTO docs(path, source, rel, title, date, tags, personal, sha, mtime, size, defines, indexed_at,"
                " tier, status, as_of, lang) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (key, source, rel, title, date, ",".join(tags), personal, sha, st.st_mtime, st.st_size, defines, now,
                 tier, status, as_of, lang))
            did = cur.lastrowid
            for i, (heading, piece) in enumerate(pieces):
                h = chunk_hash(embed_text(title, heading, piece))
                hit = self.db.execute("SELECT vec FROM vec_cache WHERE h=?", (h,)).fetchone()
                c = self.db.execute("INSERT INTO chunks(doc_id, ord, heading, text, vec, h) VALUES(?,?,?,?,?,?)",
                                    (did, i, heading, piece, hit[0] if hit else None, h))
                cid = c.lastrowid
                if not hit:
                    ids_to_embed.append(cid)
                self.db.execute("INSERT INTO fts(rowid, title, heading, text) VALUES(?,?,?,?)", (cid, title, heading, piece))
                ments = Counter()
                for kind, rx in ID_PATTERNS:
                    for m in rx.finditer(piece):
                        ments[(normalize_id(kind, m), kind)] += 1
                for name, n in self.aliases.find(piece).items():
                    e = self.aliases.by_name[name]
                    ments[(name, e.get("type", "entity"))] += n
                self.db.executemany("INSERT INTO mentions VALUES(?,?,?,?,?)",
                                    [(nm, kd, did, cid, n) for (nm, kd), n in ments.items()])
            # living files: keep what a new version dropped, and a short diff
            if prev and prev[1] != sha and old_chunks:
                new_texts = {piece for _, piece in pieces}
                for hd, tx in old_chunks:
                    if tx not in new_texts:
                        hc = self.db.execute("INSERT INTO history(path, rel, source, heading, text, as_of, superseded_at)"
                                             " VALUES(?,?,?,?,?,?,?)", (key, rel, source, hd, tx, prev[2], now))
                        self.db.execute("INSERT INTO history_fts(rowid, heading, text) VALUES(?,?,?)", (hc.lastrowid, hd, tx))
                a, r, sample = diff_summary("\n\n".join(t for _, t in old_chunks), "\n\n".join(t for _, t in pieces))
                self.db.execute("INSERT INTO versions VALUES(?,?,?,?,?,?,?,?,?)", (key, rel, source, sha, as_of, now, a, r, sample))
            elif not has_version:
                self.db.execute("INSERT INTO versions VALUES(?,?,?,?,?,?,?,?,?)",
                                (key, rel, source, sha, as_of, now, 0, 0, "new file" if self.last_scan else "baseline"))
            if source == "workspace" and rel == FACTS_FILE:
                self.load_facts(body)
            for m in re.finditer(r"\]\(([^)#\s]+\.(?:md|txt|vtt|html))", body):
                target = (p.parent / m.group(1)).resolve()
                self.db.execute("INSERT INTO links VALUES(?,?)", (did, str(target)))
            self.db.commit()
        return ids_to_embed

    def embed_chunks(self, chunk_ids: list[int]):
        if NO_EMBED or not chunk_ids:
            return
        with self.lock:
            rows = self.db.execute(
                f"SELECT c.id, d.title, c.heading, c.text, c.h FROM chunks c JOIN docs d ON d.id=c.doc_id "
                f"WHERE c.id IN ({','.join('?' * len(chunk_ids))})", chunk_ids).fetchall()
        for i in range(0, len(rows), 512):
            part = rows[i:i + 512]
            vecs = self.embed([embed_text(t, h, x) for _, t, h, x, _ in part])
            with self.lock:
                self.db.executemany("UPDATE chunks SET vec=? WHERE id=?", [(v.tobytes(), r[0]) for v, r in zip(vecs, part)])
                self.db.executemany("INSERT OR REPLACE INTO vec_cache VALUES(?,?)", [(r[4], v.tobytes()) for v, r in zip(vecs, part)])
                self.db.commit()

    # ---------- facts ledger
    def load_facts(self, body: str):
        rows = [m.groups() for m in map(FACT_LINE.match, body.splitlines()) if m]
        self.db.execute("DELETE FROM facts")
        self.db.execute("DELETE FROM facts_fts")
        for fid, topic, fact, since, src, was in rows:
            self.db.execute("INSERT OR REPLACE INTO facts VALUES(?,?,?,?,?,?,NULL)", (fid, topic, fact, since, src, was or ""))
            self.db.execute("INSERT INTO facts_fts(id, topic, fact, was) VALUES(?,?,?,?)", (fid, topic, fact, was or ""))

    def embed_facts(self):
        if NO_EMBED:
            return
        with self.lock:
            rows = self.db.execute("SELECT id, topic, fact FROM facts WHERE vec IS NULL").fetchall()
        if not rows:
            return
        vecs = self.embed([f"{t}: {f}" for _, t, f in rows])
        with self.lock:
            self.db.executemany("UPDATE facts SET vec=? WHERE id=?", [(v.tobytes(), r[0]) for v, r in zip(vecs, rows)])
            self.db.commit()

    def facts(self, query: str = "", topic: str = "", k: int = 12, history: bool = False) -> list[str]:
        import numpy as np
        with self.lock:
            rows = self.db.execute("SELECT id, topic, fact, since, src, was, vec FROM facts ORDER BY id").fetchall()
        if topic:
            t = norm(topic)
            rows = [r for r in rows if t in norm(r[1])]
        if query:
            score: dict[str, float] = defaultdict(float)
            fq = self.fts_query(query)
            if fq:
                with self.lock:
                    for rank, (fid,) in enumerate(self.db.execute(
                            "SELECT id FROM facts_fts WHERE facts_fts MATCH ? ORDER BY rank LIMIT 30", (fq,))):
                        score[fid] += 1.0 / (20 + rank)
            vecs = [(r[0], r[6]) for r in rows if r[6] is not None]
            if vecs and self.model_state == "ready":
                qv = self.embed([query])[0]
                sims = [(fid, float(np.frombuffer(v, dtype="float32") @ qv)) for fid, v in vecs]
                for rank, (fid, s) in enumerate(sorted(sims, key=lambda x: -x[1])[:30]):
                    if s > 0.25:
                        score[fid] += 1.0 / (20 + rank)
            codes = {normalize_id(kind, m) for kind, rx in ID_PATTERNS for m in rx.finditer(query)} | set(self.aliases.find(query))
            for r in rows:
                blob = f"{r[1]} {r[2]} {r[4]}"
                if any(c in blob or c in self.aliases.find(blob) for c in codes):
                    score[r[0]] += 0.02
            best = max(score.values(), default=0)
            rows = sorted([r for r in rows if score.get(r[0], 0) >= 0.35 * best > 0], key=lambda r: -score[r[0]])
        out = []
        for r in rows[:k]:
            line = f"{r[0]} [{r[1]}] {r[2]} @{r[3]} <{r[4]}>"
            if history and r[5]:
                line += f" ~was: {r[5]}"
            out.append(line)
        return out

    def maybe_rescan(self):
        if not self.scanning and time.time() - self.last_scan > RESCAN_SECONDS:
            threading.Thread(target=self.safe_scan, daemon=True).start()

    def safe_scan(self):
        try:
            self.scan()
        except Exception as e:  # keep serving with the last good index
            log("scan failed:", type(e).__name__, str(e)[:200])

    # ---------- search
    def fts_query(self, q: str) -> str:
        toks = [t for t in re.findall(r"[\w§.-]+", norm(q)) if len(t) > 1]
        stop = {"de", "da", "do", "das", "dos", "e", "o", "a", "os", "as", "que", "em", "no", "na", "para",
                "por", "com", "um", "uma", "the", "of", "to", "and", "in", "is", "what", "how", "qual", "quais",
                "como", "onde", "quem", "se", "ou", "on", "for", "it"}
        toks = [t for t in toks if t not in stop]
        return " OR ".join(f'"{t}"' for t in toks[:24])

    def search(self, query: str, k: int = 8, tags: list[str] | None = None, sources: list[str] | None = None,
               include_personal: bool = True, history: bool = False) -> list[dict]:
        import numpy as np
        self.maybe_rescan()
        nq = norm(query)
        history = history or bool(WANTS_HISTORY.search(nq))
        cand: dict[int, float] = defaultdict(float)
        K = 60
        fq = self.fts_query(query)
        with self.lock:
            if fq:
                for rank, (cid,) in enumerate(self.db.execute(
                        "SELECT rowid FROM fts WHERE fts MATCH ? ORDER BY bm25(fts, 2.0, 1.5, 1.0) LIMIT 80", (fq,))):
                    cand[cid] += 1.0 / (K + rank)
        if self.mat is not None and self.model_state == "ready":
            qv = self.embed([query])[0]
            sims = self.mat @ qv
            n = min(80, len(sims))
            top = np.argpartition(-sims, n - 1)[:n]
            top = top[np.argsort(-sims[top])]
            for rank, idx in enumerate(top):
                cand[int(self.mat_ids[idx])] += 1.0 / (K + rank)
        codes = {normalize_id(kind, m) for kind, rx in ID_PATTERNS for m in rx.finditer(query)}
        codes |= set(self.aliases.find(query))
        if codes:
            with self.lock:
                for name in codes:
                    for (cid,) in self.db.execute("SELECT chunk_id FROM mentions WHERE name=? ORDER BY n DESC LIMIT 40", (name,)):
                        cand[cid] += 0.004
                    for (cid,) in self.db.execute(
                            "SELECT c.id FROM chunks c JOIN docs d ON d.id=c.doc_id WHERE d.defines=? AND c.ord<2", (name,)):
                        cand[cid] += 0.03
        hubs = [] if WANTS_HUBS.search(nq) else self.config.get("downweight", HUB_DOCS)
        wants_decisions = bool(WANTS_DECISIONS.search(nq))
        today = clock()
        rows = {}
        with self.lock:
            for cid in cand:
                r = self.db.execute(
                    "SELECT d.source, d.rel, d.title, d.date, d.tags, d.personal, c.heading, c.text, d.path, d.id,"
                    " d.tier, d.status, d.as_of, d.defines FROM chunks c JOIN docs d ON d.id=c.doc_id WHERE c.id=?",
                    (cid,)).fetchone()
                if not r:
                    continue
                rows[cid] = r
                w = TIER_WEIGHT.get(r[10] or 5, 1.0)
                if not history:
                    w *= STATUS_WEIGHT.get(r[11] or "current", 1.0)
                if any(glob_match(r[1], g) for g in hubs):
                    w *= 0.35
                if wants_decisions and "decisions" in (r[4] or "").split(","):
                    w *= 1.5
                if r[12]:  # newest context wins: up to +30% for today, fading over ~60 days
                    try:
                        age = (today - datetime.fromisoformat(r[12][:10])).days
                        w *= 1.0 + max(0.0, 0.3 - age / 200)
                    except ValueError:
                        pass
                cand[cid] *= w
        ranked = sorted(rows, key=lambda c: -cand[c])
        out, per_doc = [], Counter()
        for cid in ranked:
            r, score = rows[cid], cand[cid]
            if per_doc[r[9]] >= 2:
                continue
            if tags and not set(tags) & set((r[4] or "").split(",")):
                continue
            if sources and r[0] not in sources:
                continue
            if not include_personal and r[5]:
                continue
            per_doc[r[9]] += 1
            out.append({"source": r[0], "path": r[1], "title": r[2], "date": r[3], "tags": r[4],
                        "personal": bool(r[5]), "section": r[6], "score": round(score * 1000, 2),
                        "text": r[7], "abs_path": r[8], "tier": r[10] or 5, "status": r[11] or "current",
                        "as_of": r[12] or "", "id": r[13] or ""})
            if len(out) >= k:
                break
        if history and fq:
            with self.lock:
                for hid, path, rel, src, hd, tx, as_of, sup in self.db.execute(
                        "SELECT h.id, h.path, h.rel, h.source, h.heading, h.text, h.as_of, h.superseded_at FROM history_fts f "
                        "JOIN history h ON h.id=f.rowid WHERE history_fts MATCH ? ORDER BY rank LIMIT 4", (fq,)):
                    out.append({"source": src, "path": rel, "title": rel, "date": as_of, "tags": "history", "personal": False,
                                "section": hd, "score": 0, "text": tx, "abs_path": path, "tier": 6, "status": "historical",
                                "as_of": as_of, "id": "", "superseded_at": sup})
        return out

    # ---------- graph
    def entity(self, name: str) -> dict:
        found = self.aliases.find(name)
        key = None
        if found:
            key = found.most_common(1)[0][0]
        else:
            for kind, rx in ID_PATTERNS:
                m = rx.search(name)
                if m:
                    key = normalize_id(kind, m)
                    break
        if not key:
            return {"error": f"no entity or ID matches '{name}'. Try kb_search."}
        card = {"name": key}
        e = self.aliases.by_name.get(key)
        if e:
            card.update({k: v for k, v in e.items() if k != "name"})
        with self.lock:
            d = self.db.execute("SELECT rel, title, as_of, source, status FROM docs WHERE defines=?", (key,)).fetchone()
            if d:
                card["defined_in"] = f"{d[3]}:{d[0]} @{d[2]} {d[4]}"
            rows = self.db.execute(
                "SELECT d.rel, d.as_of, d.status, SUM(m.n) s FROM mentions m JOIN docs d ON d.id=m.doc_id "
                "WHERE m.name=? GROUP BY d.id ORDER BY d.as_of DESC, s DESC LIMIT 10", (key,)).fetchall()
            card["mentioned_in"] = [f"{r[0]} @{r[1]}{' ' + r[2] if r[2] not in ('current', 'source') else ''} x{r[3]}" for r in rows]
            rel = self.db.execute(
                "SELECT m2.name, COUNT(DISTINCT m2.chunk_id) c FROM mentions m1 JOIN mentions m2 "
                "ON m1.chunk_id=m2.chunk_id AND m2.name<>m1.name WHERE m1.name=? "
                "GROUP BY m2.name ORDER BY c DESC LIMIT 15", (key,)).fetchall()
        card["related"] = ", ".join(f"{r[0]}({r[1]})" for r in rel)
        facts = self.facts(key, k=5)
        if facts:
            card["facts"] = facts
        g = self.graph()
        if g and g.resolve(key):
            card["relations"] = g.rel_lines(g.resolve(key))
        return card

    def related(self, ref: str) -> dict:
        with self.lock:
            d = self.find_doc(ref)
            if not d:
                return self.entity(ref)
            did, rel, title = d
            out_ids = self.db.execute(
                "SELECT name, SUM(n) FROM mentions WHERE doc_id=? GROUP BY name ORDER BY SUM(n) DESC LIMIT 40", (did,)).fetchall()
            backlinks = self.db.execute(
                "SELECT d.rel FROM links l JOIN docs d ON d.id=l.src WHERE l.dst_path=(SELECT path FROM docs WHERE id=?)",
                (did,)).fetchall()
            defines = self.db.execute("SELECT defines FROM docs WHERE id=?", (did,)).fetchone()[0]
            cited_by = []
            if defines:
                cited_by = self.db.execute(
                    "SELECT d.rel, SUM(m.n) FROM mentions m JOIN docs d ON d.id=m.doc_id "
                    "WHERE m.name=? AND d.id<>? GROUP BY d.id ORDER BY SUM(m.n) DESC LIMIT 20", (defines, did)).fetchall()
        return {"doc": rel, "title": title, "defines": defines or None,
                "mentions": ", ".join(f"{r[0]}({r[1]})" for r in out_ids),
                "cited_by": [f"{r[0]} x{r[1]}" for r in cited_by], "linked_from": [r[0] for r in backlinks]}

    def find_doc(self, ref: str):
        ref = ref.strip()
        for kind, rx in ID_PATTERNS:
            m = rx.fullmatch(ref) or (rx.match(ref) if kind in ("source", "decision", "adr", "artifact") else None)
            if m:
                row = self.db.execute("SELECT id, rel, title FROM docs WHERE defines=?", (normalize_id(kind, m),)).fetchone()
                if row:
                    return row
        row = self.db.execute("SELECT id, rel, title FROM docs WHERE rel=? OR path=?", (ref, ref)).fetchone()
        if row:
            return row
        return self.db.execute("SELECT id, rel, title FROM docs WHERE rel LIKE ? ORDER BY length(rel) LIMIT 1",
                               (f"%{ref}%",)).fetchone()

    def get(self, ref: str, section: str | None = None, max_chars: int = 12000) -> dict:
        with self.lock:
            d = self.find_doc(ref)
            if not d:
                return {"error": f"no document matches '{ref}'"}
            did, rel, title = d
            meta = self.db.execute("SELECT source, as_of, tags, path, personal, status, tier FROM docs WHERE id=?",
                                   (did,)).fetchone()
            rows = self.db.execute("SELECT heading, text FROM chunks WHERE doc_id=? ORDER BY ord", (did,)).fetchall()
        if section:
            s = norm(section)
            rows = [r for r in rows if s in norm(r[0]) or s in norm(r[1][:200])] or rows
        text = "\n\n".join(r[1] for r in rows)
        return {"path": rel, "title": title, "source": meta[0], "as_of": meta[1], "tags": meta[2],
                "status": meta[5], "authority": TIER_NAME.get(meta[6] or 5), "personal": bool(meta[4]),
                "abs_path": meta[3], "truncated": len(text) > max_chars, "text": text[:max_chars]}

    # ---------- living files
    def history(self, ref: str, limit: int = 6) -> str:
        with self.lock:
            d = self.find_doc(ref)
            if not d:
                return f"no document matches '{ref}'"
            path = self.db.execute("SELECT path FROM docs WHERE id=?", (d[0],)).fetchone()[0]
            vers = self.db.execute("SELECT seen_at, sha, as_of, added, removed, diff FROM versions WHERE path=? "
                                   "ORDER BY seen_at DESC LIMIT ?", (path, limit)).fetchall()
            old = self.db.execute("SELECT heading, text, superseded_at FROM history WHERE path=? "
                                  "ORDER BY superseded_at DESC LIMIT 5", (path,)).fetchall()
        out = [f"# history {d[1]} ({len(vers)} versions shown, newest first)"]
        for seen, sha, as_of, a, r, diff in vers:
            out.append(f"- {seen[:16]} sha {sha[:8]} as_of {as_of} +{a}/-{r}")
            if diff and diff not in ("baseline", "new file"):
                out += ["    " + line for line in diff.splitlines()[:8]]
        if old:
            out.append("REPLACED PASSAGES (newest first):")
            out += [f"- {sup[:10]} {hd[-50:]}: {extract(tx, [], 240)}" for hd, tx, sup in old]
        return "\n".join(out)

    def graph_recent(self, days: int = 7) -> str:
        try:
            g = self.graph()
            ch = g.changes(days, 25) if g else []
        except Exception as e:
            log("graph changes failed:", e)
            ch = []
        return "\n".join(["# graph: governed writes (newest first)"] + ["- " + c for c in ch]) if ch else ""

    def recent(self, days: int = 7, limit: int = 20) -> str:
        cutoff = datetime.fromtimestamp(time.time() - days * 86400).strftime("%Y-%m-%dT%H:%M:%S")
        with self.lock:
            vers = self.db.execute(
                "SELECT seen_at, source, rel, added, removed, diff FROM versions WHERE seen_at>=? AND diff<>'baseline' "
                "ORDER BY seen_at DESC LIMIT ?", (cutoff, limit)).fetchall()
            mod = self.db.execute("SELECT rel, source, mtime FROM docs WHERE mtime>=? ORDER BY mtime DESC LIMIT ?",
                                  (time.time() - days * 86400, limit)).fetchall()
        out = [f"# changed in the last {days} days (newest first)"]
        shown = set()
        for seen, src, rel, a, r, diff in vers:
            first = next((l for l in (diff or "").splitlines() if l.strip()), "")
            out.append(f"- {seen[:16]} {src}:{rel} +{a}/-{r} {first[:140]}")
            shown.add(rel)
        for rel, src, mt in mod:
            if rel not in shown:
                out.append(f"- {datetime.fromtimestamp(mt).strftime('%Y-%m-%dT%H:%M')} {src}:{rel} (modified; no diff kept)")
        return "\n".join(out)

    def artifacts(self) -> str:
        src = self.source_cfg("artifacts")
        if not src:
            return "no artifacts source configured"
        reg = load_json(root_of(src) / src.get("registry", "_registry.json"), {"artifacts": []})
        out = [f"# living artifacts (registry updated {reg.get('updated', '?')[:16]})"]
        for a in reg["artifacts"]:
            snap = a.get("snapshot_at", "")[:10] or "no snapshot"
            out.append(f"- {a.get('id', '?')} {a.get('status', '?')} {a.get('kind', '?')} \"{a.get('title', '')}\" "
                       f"ver {a.get('version', '-')} snap {snap} {a.get('url', '')}")
        return "\n".join(out)

    def artifact_put(self, ref: str, markdown: str, version: str = "", title: str = "", status: str = "",
                     url: str = "", kind: str = "") -> str:
        src = self.source_cfg("artifacts")
        if not src:
            return "no artifacts source configured"
        if len(markdown) > 3_000_000:
            return "refused: snapshot over 3 MB"
        root = root_of(src)
        root.mkdir(parents=True, exist_ok=True)
        regp = root / src.get("registry", "_registry.json")
        reg = load_json(regp, {"artifacts": []})
        r = ref.strip()
        hit = next((a for a in reg["artifacts"] if r and (r == a.get("id") or r in (a.get("url") or "") or
                                                          r == a.get("slug") or r == a.get("title"))), None)
        if not hit:
            if not title:
                return f"unknown artifact '{ref}': pass title (and url) to register a new one"
            n = 1 + max([int(a["id"][4:]) for a in reg["artifacts"] if re.fullmatch(r"ART-\d{2}", a.get("id", ""))] or [0])
            hit = {"id": f"ART-{n:02d}", "title": title, "url": url, "kind": kind or "doc", "status": status or "current"}
            reg["artifacts"].append(hit)
        name = hit.get("snapshot") or (re.sub(r"[^a-z0-9]+", "-", norm(title or hit["title"])).strip("-")[:60] + ".md")
        stamp = now_iso()
        for k, v in (("title", title), ("url", url), ("kind", kind), ("status", status), ("version", version)):
            if v:
                hit[k] = v
        hit.update({"snapshot": name, "snapshot_at": stamp, "sha256": hashlib.sha256(markdown.encode()).hexdigest()[:16]})
        fm = (f"---\nid: {hit['id']}\ntitle: \"{hit['title']}\"\nartifact_url: {hit.get('url', '')}\nkind: {hit.get('kind', '')}\n"
              f"version: \"{hit.get('version', '')}\"\nsnapshot_at: {stamp}\nupdated: {stamp[:10]}\nstatus: {hit.get('status', 'current')}\n---\n")
        (root / name).write_text(fm + markdown.strip() + "\n", encoding="utf-8")
        reg["updated"] = stamp
        regp.write_text(json.dumps(reg, indent=1, ensure_ascii=False), encoding="utf-8")
        self.last_scan = 0
        self.safe_scan()
        with self.lock:
            v = self.db.execute("SELECT added, removed, diff FROM versions WHERE path=? ORDER BY seen_at DESC LIMIT 1",
                                (str(root / name),)).fetchone()
        delta = f"+{v[0]}/-{v[1]}" if v else "new"
        return f"saved {hit['id']} -> {name} ({delta}); history kept; registry updated"

    def status(self) -> dict:
        with self.lock:
            per = self.db.execute("SELECT source, COUNT(*), SUM(size) FROM docs GROUP BY source").fetchall()
            n_chunks, n_vec = self.db.execute("SELECT COUNT(*), COUNT(vec) FROM chunks").fetchone()
            n_ids = self.db.execute("SELECT COUNT(DISTINCT name) FROM mentions").fetchone()[0]
            n_facts = self.db.execute("SELECT COUNT(*) FROM facts").fetchone()[0]
            n_hist = self.db.execute("SELECT COUNT(*) FROM history").fetchone()[0]
            n_ver = self.db.execute("SELECT COUNT(*) FROM versions WHERE diff NOT IN ('baseline')").fetchone()[0]
            by_status = dict(self.db.execute("SELECT status, COUNT(*) FROM docs GROUP BY status").fetchall())
            last = self.db.execute("SELECT v FROM meta WHERE k='last_scan'").fetchone()
        repos = {}
        for src in self.config["sources"]:
            if src.get("git") and (root_of(src) / ".git").exists():
                try:
                    import subprocess
                    repos[src["name"]] = subprocess.run(["git", "-C", str(root_of(src)), "log", "-1", "--format=%h %cs %s"],
                                                        capture_output=True, text=True, timeout=5).stdout.strip()
                except Exception:
                    repos[src["name"]] = "unknown"
        return {"version": VERSION, "data_dir": str(DATA),
                "docs_by_source": {r[0]: {"docs": r[1], "kb": round((r[2] or 0) / 1024)} for r in per},
                "docs_by_status": by_status, "chunks": n_chunks, "embedded": n_vec, "facts": n_facts,
                "history_passages": n_hist, "versions_tracked": n_ver, "distinct_entities_and_ids": n_ids,
                "model": MODEL_NAME, "model_state": self.model_state,
                "last_scan": last[0] if last else None, "last_scan_report": self.last_report, "repo_heads": repos,
                "graph": (self.graph().stats() if self.graph() else "not created: run kb.py init --empty"),
                "workspace": str(WORKSPACE), "note": "Repositories are read as they are on disk; pull only when the owner asks (fast-forward only)."}

    # ---------- the brief
    def context(self, topic: str, budget: int = 1800, history: bool = False) -> str:
        history = history or bool(WANTS_HISTORY.search(norm(topic)))
        terms = query_terms(topic)
        head = (f"# kb_context \"{topic}\" @{clock().strftime('%Y-%m-%d')} · newest wins · "
                f"precedence charter>ADR>repo>decision>analysis>raw" + (" · history on" if history else ""))
        out, used = [head], est_tokens(head)

        def add(line: str) -> bool:
            nonlocal used
            t = est_tokens(line)
            if used + t > budget:
                return False
            out.append(line)
            used += t
            return True

        g = None
        try:
            g = self.graph()
            rel = list(dict.fromkeys(r for e in g.mentions(topic)[:3] for r in g.rel_lines(e)[:6])) if g else []
            if rel and add("GRAPH (typed relations, current)"):
                for r in rel:
                    if used > budget * 0.2 or not add("- " + r):
                        break
        except Exception as e:
            log("graph block failed:", e)
        facts = self.facts(topic, k=8, history=history)
        try:                                                   # fuse the semantic ranking with the graph ranking (reciprocal rank)
            if g:
                lines = {f.split()[0]: f for f in facts}
                ranked = [fid for _, fid in g.rank(topic, history)[0][:8]]
                for fid in ranked:
                    lines.setdefault(fid, g.line(g.facts[fid]))
                score: dict[str, float] = defaultdict(float)
                for lst in ([f.split()[0] for f in facts], ranked):
                    for r, fid in enumerate(lst):
                        score[fid] += 1 / (20 + r)
                facts = [lines[fid] for fid in sorted(score, key=score.get, reverse=True)][:8]
        except Exception as e:
            log("graph fusion failed:", e)
        if facts:
            add("FACTS (current)")
            fact_cap = used + int(budget * 0.45)
            for f in facts:
                f = brief_fact(f, terms)
                if used + est_tokens(f) > fact_cap:
                    break
                add(f)
        hits = self.search(topic, k=24, history=history)
        hits = [h for h in hits if not (h["source"] == "workspace" and h["path"] == FACTS_FILE)]
        top = max((h["score"] for h in hits), default=0)
        rules = [h for h in hits if h["tier"] <= 3 and h["score"] >= 0.25 * top][:3]
        rest = [h for h in hits if h["tier"] > 3 and (h["score"] >= 0.3 * top or h.get("superseded_at"))][:8]

        def label(h: dict) -> str:
            ref = h["id"] or h["path"]
            sec = (h["section"].split(" > ")[-1] if h["section"] else "")[:48]
            flag = "" if h["status"] in ("current", "source") else f" {h['status'].upper()}"
            if h.get("superseded_at"):
                flag = f" REPLACED {h['superseded_at'][:10]}"
            kind = "facts" if h["path"] == FACTS_FILE else TIER_NAME.get(h["tier"], "analysis")
            return f"[{ref} @{h['as_of'] or h['date']} {kind}{flag}{' personal' if h['personal'] else ''}]" + \
                   (f" {sec}:" if sec else "")

        if rules and add("RULES"):
            for h in rules:
                if not add(f"- {label(h)} {extract(h['text'], terms, 380)}"):
                    break
        if rest and add("PASSAGES"):
            for h in rest:
                if not add(f"- {label(h)} {extract(h['text'], terms, 360)}"):
                    break
        add("NEXT: kb_get(<ID|path>, section) · kb_facts(topic=...) · kb_history(ref) · kb_search(q, history=true)")
        return "\n".join(out)

    def note(self, text: str, topic: str = "general") -> dict:
        safe = re.sub(r"[^a-z0-9-]+", "-", norm(topic)).strip("-") or "general"
        path = NOTES_DIR / f"{safe}.md"
        if not path.exists():
            path.write_text(f"---\ntitle: Curated notes: {topic}\nlang: en\n---\n# Curated notes: {topic}\n", encoding="utf-8")
        with path.open("a", encoding="utf-8") as f:
            f.write(f"\n- {clock().strftime('%Y-%m-%d')}: {text.strip()}\n")
        self.last_scan = 0
        self.safe_scan()
        return {"saved_to": str(path)}


def brief_fact(line: str, terms: list[str], cap: int = 420) -> str:
    """A long fact cut to the sentences that match the question, keeping its id, key, date and sources."""
    if len(line) <= cap:
        return line
    m = re.match(r"^(FT-\d{3,} \[[^\]]+\]) (.+?)( @\d{4}-\d{2}(?:-\d{2})? <[^>]*>.*)?$", line)
    if not m:
        return line[:cap] + " …"
    return f"{m.group(1)} {extract(m.group(2), terms, cap - 80)} …{(m.group(3) or '')[:90]}"


def format_hits(hits: list[dict], terms: list[str]) -> str:
    out = []
    for h in hits:
        flag = "" if h["status"] in ("current", "source") else f" {h['status']}"
        if h.get("superseded_at"):
            flag = f" replaced {h['superseded_at'][:10]}"
        kind = "hist" if h.get("superseded_at") else ("facts" if h["path"] == FACTS_FILE else TIER_NAME.get(h["tier"], "analysis"))
        sec = h["section"].split(" > ")[-1][:60] if h["section"] else ""
        out.append(f"- {h['source']}:{h['path']}{(' § ' + sec) if sec else ''} [@{h['as_of'] or h['date']} "
                   f"{kind}{flag}{' personal' if h['personal'] else ''}] {h['score']}\n"
                   f"  {extract(h['text'], terms, 420)}")
    return "\n".join(out) or "no results"

# ----------------------------------------------------------------- MCP server

INSTRUCTIONS = house.fill("""SOPA: a local, always-current memory for [[owner.first]]'s work on [[platform.name]] ([[platform.long]]) at \
[[company.name]]: a workspace of sources (Fxxx), decisions (DEC-xxx), risks (R-xx), questions (Q-xxx), conflicts (C-xxx) and \
current facts (FT-xxx), the platform repository (ADRs, platform standards, reference, designs), the charter, snapshots of living \
artifacts (ART-xx) and curated notes. Names come from the house profile: kb_house.
Use FIRST whenever a request touches [[company.name]], [[platform.name]], the [[initiative.name]], its sources (@SOURCES@), charter or \
ADR rules, tracker keys (@KEYS@), project people (@PEOPLE@) or "our" plans, decisions and meetings.
Truth model: precedence charter > ADRs and platform standards > repo docs > decisions > analysis > raw sources; newest fact per \
topic wins; superseded items are history, shown only on request.
Tools: kb_context(topic) first (token-budgeted brief: facts, rules, passages); kb_facts; kb_search; kb_get(ref, section); \
kb_recent; kb_history(ref); kb_artifacts / kb_artifact_put (refresh a living artifact after reading or editing it); \
kb_note; kb_entity / kb_related; kb_status / kb_reindex.
Graph (JSONL, in memory, a few ms): kb_graph(query) = fastest path: the entities the question names with typed relations \
(who builds, designs, tracks, has which role; derived ones marked) + facts ranked by graph proximity x authority x recency x \
status x priority; at="YYYY-MM-DD" answers as of that day; kb_card(name); kb_path(a, b); kb_people(). Write a fact ONLY with \
kb_fact_put (newest wins, the old one stays as history), retire one with kb_fact_close, pin a standing rule with kb_fact_pin, \
relate entities with kb_link. current-facts.md is a view of the graph: do not edit it (a hand edit is taken in, never lost). \
kb_check validates against the ontology (kb_ontology: types, links, shapes, competency questions); kb_consolidate = upkeep.
Designs, architecture pages, pull request descriptions: kb_graph("design roles") first: the data architect is named as a role and \
gives the go or no-go; people-view cells in words (owns, does, owns and does, consulted, informed); named input chips.
Language: answer in the language the user writes in (house default: [[owner.language]]). Notes and facts: token-dense English (one-line \
cards, ASCII operators). Everything for anyone else (team messages, recaps, emails, tickets, artifacts, diagram labels): UK business \
English in the executive register, not simplified: answer first, owned and dated asks, UK spelling and dates; chat messages \
open with "[Topic] - Action required"; use the corporate-exec-comms skill and check with kb_comms_check(text, kind). Documents open \
with the executive or business view, then architecture, data, engineering and code, delivery or other views as needed.
Written for literal readers too: say what is meant, name what is ambiguous, give one next step, use absolute dates, mark an \
inference as an inference with its evidence and confidence. Same evidence, same reading.
Visuals (default: animated + interactive): kb_visual_pick(need) says which visual answers the need and why (45 types: \
architecture, PM/PO, business, charts); kb_diagram(template|spec, target) renders it as page (interactive: pan/zoom, \
minimap, semantic zoom, search, tour, lineage), board (many figures on one page), svg, docs, slides or mermaid. Every \
figure carries a reading key (type, how to read, what it represents: spec "represents"); every arrow moves the same way \
(a pulse from source to target); labels sit on plates so no line crosses text; diagram_qa.js checks overlaps, contrast, \
tiny text, static arrows and missing keys in a real browser. Types: flow|bands|tiles, er|sequence|timeline|matrix|tree, \
PM (kanban, gantt, roadmap, quadrant, chart, heatmap, sankey, progress, radial, state) and business (kpis, bullet, \
waterfall, decision, funnel, pyramid, cycle, chevrons, venn, fishbone, iceberg, staircase, compare, canvas, options, \
mindmap); kb_diagram(target="list") names the templates; kb_icons(query) = curated icons (logo/*, mono/*, ui/*, custom/*, and \
aws/* once fetched) with their licence notes.
Results tagged personal are for the owner only: never in team-facing text. This memory is the source of truth for this work.""") \
    .replace("@SOURCES@", ", ".join(house.source_names())).replace("@KEYS@", ", ".join(k + "-" for k in house.get("tracker.keys", []))) \
    .replace("@PEOPLE@", ", ".join(house.first_names()))


def serve():
    from mcp.server.mcpserver import MCPServer

    kb = KB()
    threading.Thread(target=_warm, args=(kb,), daemon=True).start()
    mcp = MCPServer("sopa", instructions=INSTRUCTIONS, version=VERSION)

    @mcp.tool()
    def kb_context(topic: str, budget: int = 1800, history: bool = False) -> str:
        """Start here. Token-budgeted brief on a topic: current facts (FT-xxx), then rules (charter, ADRs, repo),
        then the best passages cut to their relevant sentences, each tagged with as-of date, authority and status.
        Superseded material appears only with history=true or a history-type question."""
        return kb.context(topic, budget, history)

    @mcp.tool()
    def kb_facts(query: str = "", topic: str = "", k: int = 12, history: bool = False) -> str:
        """Current facts ledger (one line each, newest wins). query ranks by relevance; topic filters by prefix
        (e.g. design, pilot, env, role); history=true adds what each fact replaced."""
        return "\n".join(kb.facts(query, topic, k, history)) or "no matching facts"

    @mcp.tool()
    def kb_search(query: str, k: int = 8, tags: list[str] | None = None, sources: list[str] | None = None,
                  include_personal: bool = True, history: bool = False) -> str:
        """Hybrid search (BM25 + multilingual embeddings) ranked by relevance x authority x recency x status.
        tags: facts, meetings, communications, tracker, reference-docs, current-state, standards, decisions,
        analysis, roadmap, adr, repo-reference, runbooks, designs, repo-config, charter-docs, skills,
        artifacts, curated, personal. sources: workspace, platform-repo, charter, artifacts, skills, notes."""
        return format_hits(kb.search(query, k, tags, sources, include_personal, history), query_terms(query))

    @mcp.tool()
    def kb_get(ref: str, section: str | None = None, max_chars: int = 12000) -> dict:
        """Full text of one document by path, file name fragment or ID (F003, DEC-004, ADR-0004, ART-01).
        section narrows to matching headings: prefer it over the whole file."""
        return kb.get(ref, section, max_chars)

    @mcp.tool()
    def kb_recent(days: int = 7) -> str:
        """What changed in the last N days: files with +added/-removed lines and the first changed line, then the governed
        writes to the graph (facts put, replaced or closed, relations, hand edits of the view that were taken in)."""
        return "\n".join(x for x in (kb.recent(days), kb.graph_recent(days)) if x)

    @mcp.tool()
    def kb_history(ref: str) -> str:
        """Versions of a living file (doc, artifact snapshot, decision) with short diffs, plus passages a newer
        version replaced."""
        return kb.history(ref)

    @mcp.tool()
    def kb_artifacts() -> str:
        """Living artifacts (ART-xx): status, kind, title, version, snapshot date, link."""
        return kb.artifacts()

    @mcp.tool()
    def kb_artifact_put(ref: str, markdown: str, version: str = "", title: str = "", status: str = "",
                        url: str = "", kind: str = "") -> str:
        """Save a fresh snapshot of a living artifact (ref = ART-xx, url or title) as markdown, e.g. after reading or
        editing a Claude Doc, deck or page. Keeps the previous version in history and updates the registry.
        Never include secrets or personal data."""
        return kb.artifact_put(ref, markdown, version, title, status, url, kind)

    @mcp.tool()
    def kb_entity(name: str) -> dict:
        """Graph card for an entity, system, environment, person (by role) or ID: aliases, defining doc, newest
        mentions, co-occurring entities and matching current facts."""
        return kb.entity(name)

    @mcp.tool()
    def kb_related(ref: str) -> dict:
        """Neighbours of a document or ID: what it mentions, who cites it, what links to it."""
        return kb.related(ref)

    @mcp.tool()
    def kb_note(text: str, topic: str = "general") -> dict:
        """Save one durable, user-confirmed conclusion as a curated note, in token-dense English.
        Never save secrets or personal data."""
        return kb.note(text, topic)

    @mcp.tool()
    def kb_status() -> dict:
        """Index health: docs per source and status, chunks, embeddings, facts, history, repo heads, last refresh."""
        return kb.status()

    @mcp.tool()
    def kb_reindex(full: bool = False) -> dict:
        """Refresh the index now (incremental by default; full re-reads every file, reusing stored embeddings)."""
        return kb.scan(full=full)

    @mcp.tool()
    def kb_diagram(template: str = "", spec: str = "", target: str = "page") -> str:
        """Render a consistent diagram. template = one of kb_diagram(target="list"); spec = JSON (title, subtitle,
        represents (what the figure shows, for its reading key), layout flow|bands|tiles, nodes[id,label,sub,tech,kind,col,row,
        group,focus,was,icon,detail,refs], groups[id,label,parent], edges[from,to,label,kind data|control|access|deploy|was],
        notes, lang) merged over the template. Other types via spec "type": er, sequence, timeline, matrix, tree; PM kanban,
        gantt, roadmap, quadrant, chart (line|area|bar|donut), heatmap, sankey, progress, radial, state; business kpis, bullet,
        waterfall, decision, funnel, pyramid, cycle, chevrons, venn, fishbone, iceberg, staircase, compare, canvas, options,
        mindmap (kb_visual_pick names the fields). spec {"board": [specs]} renders many figures on one page.
        target: page (default: interactive + animated dark page), board, svg (figure), docs (Claude Docs widget; big specs ->
        overview + per-group widgets), slides (overview + per-group slides), mermaid, list. Every output carries the reading key."""
        import diagram
        if target == "list":
            return "\n".join(diagram.list_templates())
        try:
            return diagram.render(spec or None, template, target)
        except KeyError as e:
            hint = ""
            try:
                import diagram_catalog as CAT
                t = (json.loads(spec).get("type") if spec else "") or ""
                ent = next((x for x in CAT.CATALOG if t and (x.get("type") == t or x["id"] == t)), None)
                if ent:
                    hint = f"; spec type {t} takes {ent.get('data', '')} (see kb_visual_pick)"
            except Exception:
                pass
            return f"error: spec is missing field {e}{hint}"
        except Exception as e:
            return f"error: {e}"

    @mcp.tool()
    def kb_icons(query: str = "", limit: int = 40) -> list:
        """Search the curated icon kit (brand logos, mono glyphs, UI icons, custom brand files; official AWS icons
        once scripts/fetch_aws_icons.py has run). Use the id as node.icon in kb_diagram. Each hit carries its source + license note."""
        import diagram
        return diagram.find_icons(query, limit)

    @mcp.tool()
    def kb_visual_pick(need: str, k: int = 3) -> list:
        """Which visual answers this need, and why. need = plain words in English or Portuguese ("who approves what",
        "progresso do sprint", "where the data flows", "comparar opções"). Returns the top k catalogue entries with the job,
        when to use and avoid, the data needed, the engine spec and a template, so the figure is chosen for the question
        it answers (success KPI: visual and explanatory). Then render with kb_diagram and give the spec a "represents"."""
        import diagram_catalog as CAT
        return CAT.pick(need, k)

    @mcp.tool()
    def kb_view_set(kind: str = "architecture") -> list:
        """The views an artifact plans by default, so it uses the whole catalogue and not only boxes and arrows.
        kind: architecture | status | decision | panel. Returns [{question, visual}]; pick each visual with kb_visual_pick,
        render it with kb_diagram, and skip a view only when the facts for it do not exist."""
        import diagram_catalog as CAT
        return CAT.view_set(kind)

    @mcp.tool()
    def kb_title_check(title: str, kind: str = "card", labels: list | None = None) -> dict:
        """Check a tracker title against the naming standard of the house profile (epic: PLATFORM / Stream / Theme; card:
        [TAG] Subject — Step: detail). kind: card | epic | initiative. labels (optional) lets it check the tag against the label.
        Returns {ok, issues: [{rule, message}], suggestion}; the suggestion applies the mechanical fixes only."""
        import naming as NM
        v = NM.check(title, kind, labels or ())
        return {"ok": not v, "issues": [{"rule": r, "message": m} for r, m in v], "suggestion": NM.suggest(title)}

    @mcp.tool()
    def kb_comms_check(text: str, kind: str = "message") -> dict:
        """Check team-facing text against the UK business English house style (corporate-exec-comms skill) before it is
        sent or published. kind: message | email | recap | status | decision | escalation | deck | memo | article.
        Flags US spelling and date order, missing bottom line, actions without owner or date, ambiguous words, clichés,
        very long sentences, a weekday that does not match its date, and format rules (recap sections, decision purpose and
        deadline, escalation impact). Returns {score 0-100, findings[{level, rule, where, fix}]}: fix every error and warn."""
        import comms_lint
        return comms_lint.check(text, kind)

    def _g():
        g = kb.graph()
        if not g:
            raise ValueError("this workspace has no graph yet: run kb.py init --empty")
        return g

    @mcp.tool()
    def kb_graph(query: str = "", k: int = 8, budget: int = 700, history: bool = False, at: str = "", layer: str = "") -> str:
        """Fastest answer, from the knowledge graph held in memory (about 2 ms): the entities the question names with their
        typed relations (who builds, designs, tracks, has which role; derived ones are marked), then the best facts, ranked
        by graph proximity (personalised PageRank from what the question names) x authority x recency x status x priority.
        Works in English or Portuguese. Empty query = the most connected nodes, the pinned rules and the newest facts.
        A change question ("o que mudou", "antes", "what changed") or history=true opens with CHANGES: what was replaced or
        ended, newest first. at="YYYY-MM-DD" answers as of that day: the relations and facts that held then."""
        text = _g().search(query, k, budget, history, at, layer)
        if query.strip() and not at and kb.model_state == "ready":
            more = [f for f in kb.facts(query, k=5, history=history) if f.split()[0] not in text][:3]
            if more:
                text += "\nALSO (semantic match)\n" + "\n".join("- " + (f if len(f) < 320 else f[:320] + " …") for f in more)
        return text

    @mcp.tool()
    def kb_card(name: str, history: bool = False, at: str = "") -> str:
        """Everything the graph holds on one entity: type (for a person: role and company, read from relations), aliases,
        typed relations (history=true adds the ended ones with their dates; at="YYYY-MM-DD" shows that day) and its best facts."""
        return _g().card(name, history, at)

    @mcp.tool()
    def kb_path(a: str, b: str) -> str:
        """How two entities are connected through typed relations (shortest chain, up to 4 steps)."""
        return _g().path(a, b)

    @mcp.tool()
    def kb_people() -> str:
        """Who is who, read from the graph (never from prose): one line per person with role @ company and what they build,
        design, know, decide (directly, or through the role held today: decides_by_role), who they report to and the epics
        they work on. Use it for people tables and role contracts; team-facing text names the role, not the person, and a
        design always names the data architect as a role."""
        out = []
        for p in _g().people():
            bits = [f'{k} {", ".join(v)}' for k, v in p.items() if k not in ("name", "role", "company") and v]
            out.append(f'{p["name"]} | {p["role"] or "role not recorded"}{" @ " + p["company"] if p["company"] else ""}' + (" | " + " | ".join(bits) if bits else ""))
        return "\n".join(out)

    @mcp.tool()
    def kb_fact_put(key: str, text: str, refs: list, as_of: str = "", section: str = "", supersedes: str = "", priority: int = 0,
                    layer: str = "", derived_from: list = [], confidence: float = 0.0) -> dict:
        """Assert a fact the owner confirmed: key = topic (e.g. design.rfc), text = token-dense English, refs = where it comes
        from (DEC-xxx, Fxxx, Owner-chat, a repo path). The current fact with the same key (or the id in supersedes) is
        closed and kept as history: newest wins. priority 1 = standing rule (lifted when the question is on its topic, i.e.
        uses a word of its key; listed by an empty kb_graph), 3 = background.
        Refuses a fact without refs or one that looks like a credential. Never store secrets or health data. A fact flagged
        PERSONAL in an answer (keys listed in the ontology's personal_keys) is for the owner only: never in team-facing text.
        Every save builds the layers by itself: the fact's layer is read from its refs (Owner-chat = input, ADR / charter /
        working agreement / DEC = rules, a tracker key or PR-n = work, a URL = research, a meeting = source); a ref that names a
        meeting, rule, ticket or finding becomes a node (rests_on); a relation written in the text as "A -relation-> B"
        between known entities is stored (linked), and a relation the ontology lacks is learned. near = current facts on
        other keys that say something close: read them, then supersede or close what no longer holds.
        as_of = when it happened, as an absolute moment whenever it is known: "2025-10-16T14:05+01:00" (a message, a
        meeting, an approval), or a day when only the day is known. Order between two facts is decided by that moment. A
        fact that happened before the current one on its key is kept as history and does not replace it
        (older_than_current); pass supersedes to replace on purpose.
        An inference (a conclusion you draw, not something stated): pass derived_from = the fact ids it rests on and
        confidence (0-1]; it is stored in the inference layer and always shown as INFERRED."""
        return kb.graph_changed(_g().fact_put(key, text, refs, as_of, section, supersedes, False, priority, layer, derived_from, confidence))

    @mcp.tool()
    def kb_layers() -> dict:
        """The layers of the memory and how they connect: facts per layer (source, input, research, rules, work, inference,
        personal), the nodes they rest on (rules, episodes, tickets, findings), entities shared between layers, pairs of
        entities named together, communities (entities that hang together) and what the ontology learned from use."""
        return _g().layers()

    @mcp.tool()
    def kb_order(a: str, b: str) -> dict:
        """Which of two facts is newer, and by which clock: the moment each happened (as_of with its time), or, when that
        cannot be told (same day, no time of day), the moment each was written. Use it before trusting one of two facts
        that disagree."""
        return _g().order(a, b)

    @mcp.tool()
    def kb_bench() -> dict:
        """How fast the graph answers: milliseconds per ranked search (p50, p95, max) and per reload."""
        return _g().bench()

    @mcp.tool()
    def kb_fact_close(fact_id: str, why: str, replaced_by: str = "") -> dict:
        """Retire a fact that no longer holds and has no successor on its key (it stays in the graph as history, with the
        reason). To replace a fact, use kb_fact_put on the same key instead."""
        return kb.graph_changed(_g().fact_close(fact_id, why, replaced_by))

    @mcp.tool()
    def kb_fact_when(fact_id: str, as_of: str, source: str) -> dict:
        """Set when a fact happened, taken from its source: as_of = the absolute moment ("2025-10-16T14:05:20+01:00"),
        source = where that time comes from (a chat message, a meeting's end in the calendar, a merge commit, a ticket
        comment). Use it for a fact saved with a day only once the source gives the time. The text, the id and the time
        of writing stay; kb_order then says the time came from that source. A fact that happened on another day is a new
        fact: kb_fact_put with supersedes."""
        return kb.graph_changed(_g().fact_when(fact_id, as_of, source))

    @mcp.tool()
    def kb_fact_pin(fact_id: str, priority: int) -> dict:
        """Set how early a fact comes up: 1 = standing rule (lifted when the question uses a word of its key; listed by
        an empty kb_graph), 2 = normal, 3 = background. Changes no text."""
        return kb.graph_changed(_g().fact_pin(fact_id, priority))

    @mcp.tool()
    def kb_link(source: str, relation: str, target: str, ref: str = "", as_of: str = "", end: bool = False, note: str = "") -> dict:
        """Relate two entities with a link type of the ontology (has_role, builds, designs, knows, part_of, tracked_by,
        owner_test_by, validates, decides, reports_to, works_for, depends_on). A single-valued link (has_role, works_for,
        tracked_by) closes the previous value; a transitive one (part_of, depends_on, reports_to) refuses a loop.
        note = how or where it holds, in a few words (e.g. a role decides a design: "gives the go or no-go, at the design review").
        end=true ends the relation instead (kept as history, never deleted). Store only what was stated: what follows
        (within, works_on, decides_by_role) is derived on read."""
        g = _g()
        return kb.graph_changed(g.unlink(source, relation, target, as_of, ref) if end else g.link(source, relation, target, ref, as_of, note))

    @mcp.tool()
    def kb_entity_put(name: str, entity_type: str, aliases: list | None = None, about: str = "") -> dict:
        """Add an entity of a type the ontology knows, or add aliases or a definition to one. Keeps entities.json in step.
        A person's role is a has_role relation, not part of the definition."""
        return kb.graph_changed(_g().entity_put(name, entity_type, aliases or (), about), entity=name)

    @mcp.tool()
    def kb_check() -> str:
        """Validate the graph against the ontology: facts without date or source, two current facts on one key, relations of
        the wrong type, loops, a person with two roles, a source of the initiative without builder, data architect or epic, stale
        dated facts, retired or sensitive wording, credentials, aliases that name two entities, pitfalls of the ontology
        itself; then run its competency questions (questions the graph must always answer). Fix every error."""
        import graph as G
        return G.report(_g().check())

    @mcp.tool()
    def kb_ontology(section: str = "") -> dict:
        """The ontology: entity_types, supertypes, link_types, derived, action_types, shapes (constraints), bindings,
        key_sections, synonyms, fact_sections, competency_questions, layers, evolution, learned. section narrows to one of
        them. The ontology evolves by itself: a link type or an entity type a write needs is learned,
        dated and logged in learned and changes; what was defined by hand is not changed by the machine and nothing is
        removed. graph.py upgrade-ontology merges what a newer plugin default adds."""
        o = _g().onto
        if section:
            return {section: o.get(section, f"no section '{section}'")}
        out = {k: (v if k in ("version", "about", "changes") else sorted(v) if isinstance(v, dict) else len(v)) for k, v in o.items()}
        default = load_json(Path(__file__).resolve().parent / "ontology.default.json", {})
        if default.get("version") and default["version"] != o.get("version"):
            out["plugin_default_version"] = default["version"] + " (the plugin default differs from the live ontology: graph.py upgrade-ontology merges it)"
        return out

    @mcp.tool()
    def kb_consolidate() -> dict:
        """Quiet-time upkeep of the graph: one line per id in each file, earlier versions moved to history.jsonl, then a
        validation. Safe to run at the start of the morning routine; it changes no fact."""
        return kb.graph_changed(_g().consolidate())

    @mcp.tool()
    def kb_charter_sync() -> dict:
        """Bring a charter kept in its own git clone up to date and say which commit it is on: fast-forward only, on its main
        branch, with a clean tree. The charter shipped with the plugin is a plain folder: there is nothing to pull."""
        import charter as C
        return C.sync(force=True)

    @mcp.tool()
    def kb_charter_check(text: str = "", path: str = "") -> dict:
        """Run the charter's design check (check_design.py) on a design's markdown: pass its text, or a local path. Returns
        ran, ok, errors, warnings and which charter was used. ran=false means the check was not run: say so, never report
        it as passed. Use it on every design before it is shown as ready."""
        import charter as C
        return C.check(text=text, path=path)

    @mcp.tool()
    def kb_charter_rule(name: str, section: str = "", max_chars: int = 6000) -> dict:
        """The current text of a charter principle or reference page, by file name or id (P3, data-handling, design-page).
        section = heading words. Read the rule here before applying it; with found=false the answer lists what exists."""
        import charter as C
        return C.rule(name, section, max_chars=max_chars)

    @mcp.tool()
    def kb_house() -> dict:
        """The house profile: company, platform, initiative, owner, people, sources, tracker, naming lists and review names.
        Read names from here, never from memory. file = where to change them; demo = true while the fictional demo is loaded."""
        ws = load_json(WORKSPACE / "workspace.json", {})
        return {**house.HOUSE, "file": str(DATA / "house.json"), "workspace_path": str(WORKSPACE), "demo": bool(ws.get("demo"))}

    mcp.run(transport="stdio")


def init(args: list):
    """Start an own memory: a house profile to edit and an empty workspace. Nothing that exists is written over."""
    if "--empty" not in args:
        print("usage: kb.py init --empty [--path DIR]")
        return
    DATA.mkdir(parents=True, exist_ok=True)
    own = DATA / "house.json"
    given = args[args.index("--path") + 1] if "--path" in args and args.index("--path") + 1 < len(args) else ""
    ws = Path(given).expanduser().resolve() if given else DATA / "my-workspace"
    if not own.exists():
        prof = load_json(HERE.parent / "templates/house.json", {})
        prof["workspace"] = {"path": str(ws), "seed": "empty"}
        own.write_text(json.dumps(prof, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"1. Edit the names in {own}")
        print("2. Run this same command again: it builds the workspace from those names.")
        return
    prof = load_json(own, {})
    if given or not (prof.get("workspace") or {}).get("path"):
        prof["workspace"] = {"path": str(ws), "seed": "empty"}
        own.write_text(json.dumps(prof, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    house.reload()
    ws = Path(house.get("workspace.path")).expanduser()
    made = seed_workspace("empty", ws)
    print(f"workspace {'created' if made == 'empty' else 'kept as it is'}: {ws}\nRestart your client so the server reads it.")


def _warm(kb: KB):
    try:
        kb.load_matrix()
        kb.load_model()
        kb.safe_scan()
    except Exception as e:
        kb.model_state = f"error: {type(e).__name__}"
        log("warm-up failed:", e)


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "serve":
        serve()
        return
    if cmd == "init":
        init(args)
        return
    kb = KB()
    if cmd == "index":
        kb.load_model()
        print(json.dumps(kb.scan(full="--full" in args), indent=1))
        print(json.dumps(kb.status(), indent=1, ensure_ascii=False))
        return
    kb.load_matrix()
    kb.load_model()
    kb.last_scan = time.time()
    q = " ".join(a for a in args if not a.startswith("--"))
    t0 = time.time()
    if cmd == "search":
        res = format_hits(kb.search(q, history="--history" in args), query_terms(q))
    elif cmd == "context":
        res = kb.context(q, history="--history" in args)
    elif cmd == "facts":
        res = "\n".join(kb.facts(q, history="--history" in args))
    elif cmd == "history":
        res = kb.history(q)
    elif cmd == "recent":
        res = kb.recent(int(q or 7))
    elif cmd == "artifacts":
        res = kb.artifacts()
    elif cmd in ("entity", "related", "get"):
        res = json.dumps({"entity": kb.entity, "related": kb.related, "get": kb.get}[cmd](q), indent=1, ensure_ascii=False)[:6000]
    elif cmd == "status":
        res = json.dumps(kb.status(), indent=1, ensure_ascii=False)
    else:
        res = __doc__
    ms = round((time.time() - t0) * 1000)
    print(res)
    print(f"({ms} ms, ~{est_tokens(res)} tokens)")


if __name__ == "__main__":
    main()
