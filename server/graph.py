#!/usr/bin/env python3
"""sopa graph layer: an ontology, a JSONL knowledge graph, ranked retrieval and validation. Standard library only.

Store (one folder, "<workspace>/_graph"):
  ontology.json   entity types and supertypes, link types, derived relations, action types, shapes (constraints),
                  bindings, fact sections, competency questions, synonyms
  nodes.jsonl     {"type":"entity","name","entityType","aliases","about",...}
  edges.jsonl     {"type":"relation","from","to","relationType","valid_from","valid_to","source",...}
  facts.jsonl     {"type":"fact","id","key","text","as_of","refs","status","was","section","priority",...}
  log.jsonl       one line per governed write (action, arguments, when, by whom)
  history.jsonl   earlier versions of a line, moved there by consolidate()
  view.stamp      fingerprint of the markdown view as last written (a different file on disk = a hand edit)
  backup/         copies of the markdown view taken before a hand-edited one is rewritten (*.md.bak, the newest 20),
                  and unparsed-lines.md.bak: free text typed under a section of the view, kept instead of dropped

Layers: every fact sits in one layer, read from where it comes from: source, input, research, rules, work,
inference, personal. A reference that names a meeting, a rule, a ticket or a finding becomes a node on the first save
that cites it, so facts of different layers meet at the nodes they share. A relation written in a fact as
"A -relation-> B" is stored as a relation. The ontology learns a link type or an entity type the first time a write
needs it (marked as learned, dated, logged; nothing defined by hand is changed, nothing is removed).

Rules of the store:
  - Append only. A change is a new line with the same id and a later recorded_at; the last line per id is the state.
  - Two clocks: as_of / valid_from / valid_to say when something holds in the world; recorded_at says when it was written.
    Both are absolute. as_of is a day or a moment (day, time and offset, kept in "at"); recorded_at is always a moment.
    Which of two facts is newer is decided by when it happened, and by when it was written only if that cannot be told.
    A fact that happened before the current one on its key is kept as history and does not replace it.
  - Nothing is deleted. A replaced fact gets status "superseded", valid_to and superseded_by; a relation that ended gets valid_to.
  - Newest fact per key wins. Authority and status weights are the ones kb.py uses.
  - Writes go only through the actions below, each checked against the ontology, logged, and made under a lock.
  - Only what was stated is stored. What follows from it (transitive closure, chains, co-naming, the layer of a fact,
    what a fact rests on) is derived on read, never written. The one exception is an inference someone states: it is
    stored in its own layer with the facts it is drawn from and a confidence, and is always shown as INFERRED.
  - The markdown facts file is a view. A hand edit of it is taken in as a write on the next read, never overwritten.

Command line:  graph.py <folder> search "<query>" [--history] [--at YYYY-MM-DD] | card <name> [--at D] | path <a> <b>
               | people | check | stats | layers | backfill | bench | changes [days] | sync <facts.md> | render <facts.md>
               | fact <key> <text> <ref,ref> [as_of] | close <id> <why> [by] | pin <id> <1|2|3>
               | link <from> <relation> <to> [ref] [as_of] [note] | unlink <from> <relation> <to> [why]
               | entity <name> <type> [about] | export <file> | consolidate | upgrade-ontology <default.json>
               | migrate <facts.md> <entities.json> [seed.json]
"""
from __future__ import annotations

import hashlib
import heapq
import json
import math
import os
import re
import sys
import threading
import unicodedata
from collections import Counter, defaultdict
from contextlib import contextmanager
from datetime import date, datetime, timedelta
from pathlib import Path

try:
    import fcntl
except ImportError:                                            # not on this platform: writes go without the cross-process lock
    fcntl = None
try:
    from zoneinfo import ZoneInfo
except ImportError:
    ZoneInfo = None

ZONE = "UTC"                   # one clock for every writer (the ontology's timezone wins)
CLOCK = None                   # a fixed day for a demo workspace (workspace.json "today"): the demo reads the same on any date

TIER_WEIGHT = {1: 1.30, 2: 1.25, 3: 1.10, 4: 1.10, 5: 1.00, 6: 0.85}   # same as kb.py: charter, adr, repo, decision, analysis, raw
STATUS_WEIGHT = {"current": 1.0, "disputed": 0.8, "on-hold": 0.7, "historical": 0.45, "superseded": 0.45}
PRIORITY_WEIGHT = {1: 1.25, 2: 1.0, 3: 0.8}                    # 1 = standing rule (pinned: lifted when the question is on its topic), 2 = normal, 3 = background
PATH_COST = {"works_for": 3, "has_role": 3, "reports_to": 2}   # a path through the work says more than one through the employer
STOP = set("a an the of to in on for and or is are was be by with as at from that this it its not no than then so per vs via "
           "o os as um uma de da do das dos em no na nos nas para por com que se e ou é são foi ser ao aos "
           "who what which when where how why does do did can quem qual quais como quando onde".split())
SUFFIX = ("ations", "ation", "ings", "ing", "ers", "er", "ed", "es", "s", "al")
FACT_LINE = re.compile(r"^- (FT-\d{3,}) \[([^\]]+)\] (.+?) @(\d{4}-\d{2}(?:-\d{2})?) <([^>]*)>(?: ~was: (.+?))?\s*$")
LOOSE_LINE = re.compile(r"^- (FT-\d{3,}) \[([^\]]+)\] (.+?)\s*$")
DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
DAY = re.compile(r"^\d{4}-\d{2}(-\d{2})?$")
WHEN = re.compile(r"^(\d{4}-\d{2}-\d{2})[T ](\d{2}:\d{2}(?::\d{2})?)\s*(Z|[+-]\d{2}:?\d{2})?$")     # an absolute moment: a day, a time and an offset
SECRET = re.compile(r"AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----|(?i:\b(?:password|passcode|secret|token)\s*[:=]\s*\S{6,})")
WANTS_HISTORY = re.compile(r"\b(antes|historic\w*|history|previous\w*|anterior\w*|evolu\w*|timeline|mudou|mudanca\w*|mudaram|changed|used to|costumava)\b")
LAYERS = {"source": "what a document, repo file, ticket or meeting says", "input": "what the owner stated or decided",
          "research": "what was read outside the project", "rules": "charter, ADRs, working agreement, decisions of record and our own standing rules",
          "work": "tickets, pull requests, status and pace", "inference": "a conclusion drawn from other facts, with its premises and a confidence",
          "personal": "for the owner only"}
LAYER_ORDER = ("personal", "inference", "rules", "input", "research", "work", "source")     # which layer a fact with mixed refs belongs to
REF_KINDS = [                                                  # (pattern, entity type or None, layer): first match wins; the ontology's ref_kinds come before these
    (r"^(?:https?://\S+|arxiv[: ]\S+|doi[: ]\S+)", "finding", "research"),
    (r"(?i)^adr[- ]?\d{3,4}\b", "rule", "rules"),
    (r"(?i)charter|working[- ]agreement|platform[- ]standards|runbook|docs/reference|docs/adr|\.md\s*§", "rule", "rules"),
    (r"^DEC-\d+", "rule", "rules"),
    (r"^FT-\d+", None, ""),
    (r"^ART-\d+", None, "source"),
    (r"^F\d{3}\b", None, "source"),
    (r"(?i)^owner[- ]chat", "episode", "input"),
    (r"^(?:PR-\d+|[A-Z][A-Z0-9]{1,9}-\d+)$", "ticket", "work"),
    (r"(?i)^(meeting|chat|leadership|call|weekly|sync|standup|kickoff|review|workshop|design review)\b|\b(chat|meeting|thread|transcript|sync|workshop|review)\b", "episode", "source"),
]
ARROW = re.compile(r" -([a-z][a-z_]{2,30})-> ")          # a relation written in a fact: A -relation-> B
AUTO_NAME = re.compile(r"^[a-z][a-z_-]{2,30}$")
VIEW_EDIT = "view-edit"                                        # source of a fact typed straight into the markdown view


def norm(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", s.lower()) if not unicodedata.combining(c))


def stem(w: str) -> str:
    if len(w) > 5 and w.isalpha():
        for suf in SUFFIX:
            if w.endswith(suf) and len(w) - len(suf) >= 4:
                return w[: -len(suf)]
    return w


def toks(s: str) -> list:
    out = []
    for w in re.findall(r"[a-z0-9]+(?:[-+_./][a-z0-9]+)*", norm(s)):
        out.append(w)
        if re.search(r"[-+_./]", w):
            out += [p for p in re.split(r"[-+_./]", w) if p]
    return [stem(w) for w in out if w not in STOP and len(w) > 1]


def header_of(md: str) -> str:
    """The part of the facts file above its first fact section: front matter and title, kept when the view is rewritten."""
    cut = min([i for i in (md.find(m) for m in ("\nLine: `", "\nView of `", "\n## ")) if i >= 0], default=-1)
    return md[:cut].rstrip("\n") if cut >= 0 else ""


def _now() -> datetime:
    return _aware().replace(tzinfo=None)


def today() -> date:
    return _now().date()


def _aware() -> datetime:
    try:
        dt = datetime.now(ZoneInfo(ZONE)) if ZoneInfo and ZONE else datetime.now().astimezone()
    except Exception:                                          # no time-zone data on this machine: the local clock
        dt = datetime.now().astimezone()
    return dt.replace(year=CLOCK.year, month=CLOCK.month, day=CLOCK.day) if CLOCK else dt


def now() -> str:
    """The moment of a write, absolute: local time of the store's zone with its offset, to the millisecond."""
    return _aware().isoformat(timespec="milliseconds")


def written(rec: dict):
    """When a record was written, as an aware moment. A record without an offset is read in the store's zone."""
    try:
        dt = datetime.fromisoformat(rec.get("recorded_at") or "1970-01-01T00:00:00")
    except ValueError:
        dt = datetime(1970, 1, 1)
    if dt.tzinfo is None:
        try:
            dt = dt.replace(tzinfo=ZoneInfo(ZONE)) if ZoneInfo else dt.astimezone()
        except Exception:
            dt = dt.astimezone()
    return dt


def wday(rec: dict) -> str:
    """The day a record was written, in the store's zone."""
    dt = written(rec)
    try:
        dt = dt.astimezone(ZoneInfo(ZONE)) if ZoneInfo else dt
    except Exception:
        pass
    return dt.date().isoformat()


def when(s: str) -> tuple:
    """Read as_of: a day (YYYY-MM-DD) or an absolute moment (YYYY-MM-DDTHH:MM[:SS][+-HH:MM|Z]). A time without an offset
    is in the store's zone. Returns (day, moment as ISO 8601 with its offset, or "" for a day) or None when it is neither."""
    s = (s or "").strip()
    if not s or DAY.match(s):
        return s, ""
    m = WHEN.match(s)
    if not m:
        return None
    off = m.group(3)
    try:
        if off:
            off = "+00:00" if off == "Z" else off if ":" in off else off[:3] + ":" + off[3:]
            dt = datetime.fromisoformat(f"{m.group(1)}T{m.group(2)}{off}")
        else:
            dt = datetime.fromisoformat(f"{m.group(1)}T{m.group(2)}")
            dt = dt.replace(tzinfo=ZoneInfo(ZONE)) if ZoneInfo else dt.astimezone()
    except ValueError:
        return None
    return m.group(1), dt.isoformat(timespec="seconds")


def moment(rec: dict) -> tuple:
    """When something happened, as far as the record says: (day, the absolute moment in UTC or None). A record with only a
    day happened at some time that day."""
    at = rec.get("at")
    if at:
        try:
            return (rec.get("as_of") or rec.get("valid_from") or at)[:10], datetime.fromisoformat(at).astimezone(ZoneInfo("UTC") if ZoneInfo else None)
        except ValueError:
            pass
    return ((rec.get("as_of") or rec.get("valid_from") or "") + "-01")[:10], None


def older(a: dict, b: dict):
    """Is a older than b by what happened (not by when it was written)? True, False, or None when the two cannot be told
    apart: the same day and at least one of them without a time."""
    (da, ta), (db, tb) = moment(a), moment(b)
    if ta and tb:
        return None if ta == tb else ta < tb
    if da != db:
        return da < db
    return None


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def tier_of(refs: list) -> int:
    r = " ".join(refs).lower()
    if "charter" in r:
        return 1
    if "adr" in r or "platform-standards" in r:
        return 2
    if re.search(r"docs/|infra/|\.md\b|repo", r):
        return 3
    if "dec-" in r:
        return 4
    return 5


def parse_view(md: str) -> tuple:
    """The fact lines of the markdown ledger (strict format or loose), and any other line typed under its sections."""
    facts, other, section, started, day0 = [], [], "", False, today().isoformat()
    for line in md.splitlines():
        if line.startswith("## "):
            section, started = line[3:].strip(), True
            continue
        m = FACT_LINE.match(line)
        if m:
            fid, key, text, since, refs, was = m.groups()
            loose = False
        else:
            m = LOOSE_LINE.match(line)
            if not m:
                if started and line.strip():
                    other.append(line)
                continue
            fid, key, text = m.groups()
            text, _, was = text.partition(" ~was: ")
            past = [d for d in DATE.findall(text) if d <= day0]
            since, refs, loose = (max(past) if past else day0), "", True
        facts.append({"id": fid, "key": key.strip(), "text": text.strip(), "as_of": since, "refs": [r.strip() for r in refs.split(",") if r.strip()],
                      "was": (was or "").strip(), "section": section, "loose": loose, "raw": line.rstrip()})
    return facts, other


class Graph:
    def __init__(self, folder, actor: str = "cli"):
        self.dir, self.actor, self._depth, self._mutex = Path(folder), actor, 0, threading.RLock()
        self.load()

    # ------------------------------------------------------------------ load
    def _read(self, name: str) -> dict:
        p, out = self.dir / name, {}
        if p.exists():
            for line in p.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    try:
                        r = json.loads(line)
                        out[self._id(r)] = r          # the last line per id is the state
                    except (ValueError, KeyError):    # a torn line never takes the whole graph down; check() reports it
                        self.bad_lines.append(name)
        return out

    @staticmethod
    def _id(r: dict) -> str:
        t = r.get("type")
        return r["id"] if t == "fact" else r["name"] if t == "entity" else f'{r["from"]}|{r["relationType"]}|{r["to"]}|{r.get("valid_from", "")}'

    def load(self):
        global ZONE, CLOCK
        op = self.dir / "ontology.json"
        self.onto = json.loads(op.read_text(encoding="utf-8")) if op.exists() else {}
        ZONE = self.onto.get("timezone", ZONE)
        CLOCK = self._fixed_day()
        self.bad_lines, self._derived = [], None
        self.nodes, self.edges, self.facts = self._read("nodes.jsonl"), self._read("edges.jsonl"), self._read("facts.jsonl")
        sup = self.onto.get("supertypes", {})
        self._kinds = {t: {t} | {s for s, members in sup.items() if t in members} for t in self.onto.get("entity_types", {})}
        self.alias, self.alias_clash, short, longs = {}, defaultdict(set), [], []
        for n in self.nodes.values():
            for a in {n["name"], *n.get("aliases", [])}:
                first = self.alias.setdefault(norm(a), n["name"])
                if first != n["name"]:
                    self.alias_clash[a] |= {first, n["name"]}
                (short if len(a) <= 3 else longs).append(a)
        alt = lambda xs, f: "|".join(sorted({re.escape(f(x)) for x in xs}, key=len, reverse=True)) or "(?!x)x"
        self._short = re.compile(r"(?<![A-Za-z0-9])(" + alt(short, str) + r")(?![A-Za-z0-9])")        # case kept: SP, PII, CRM
        self._long = re.compile(r"(?<![a-z0-9])(" + alt(longs, norm) + r")(?![a-z0-9])")
        self.about = {fid: self.mentions(f'{f["key"]} {f["text"]}') for fid, f in self.facts.items()}
        self.adj = defaultdict(dict)
        for fid, f in self.facts.items():
            if f.get("status", "current") == "current":
                for e in self.about[fid]:
                    self.adj[fid][e] = self.adj[e][fid] = 1.0
        for e in self.live_edges():
            if e["from"] in self.nodes and e["to"] in self.nodes:
                self.adj[e["from"]][e["to"]] = self.adj[e["to"]][e["from"]] = 1.5
        self.cooc, self.evidence = Counter(), defaultdict(list)
        for fid, f in self.facts.items():                      # derived on read, never stored: what a fact rests on, and who is named together
            if f.get("status", "current") != "current":
                continue
            for r in f.get("refs", []):
                n = self.resolve(self.ref_kind(r)[2])
                if n and n not in self.evidence[fid]:
                    self.evidence[fid].append(n)
                    self.adj[fid][n] = self.adj[n][fid] = max(self.adj[fid].get(n, 0), 1.2)
            for d in f.get("derived_from", []):
                if d in self.facts:
                    self.adj[fid][d] = self.adj[d][fid] = 1.0
            ents = sorted(set(self.about[fid]))
            for i, a in enumerate(ents):
                for b in ents[i + 1:]:
                    self.cooc[(a, b)] += 1
        for (a, b), c in self.cooc.items():                    # two entities named together in two or more current facts are related, weakly
            if c >= 2 and b not in self.adj[a]:
                self.adj[a][b] = self.adj[b][a] = round(min(0.3 * math.log(1 + c), 1.0), 3)
        docs = {fid: toks(f'{f["key"]} {f["key"]} {f["text"]} {" ".join(f.get("refs", []))}') for fid, f in self.facts.items()}
        df = Counter(t for d in docs.values() for t in set(d))
        n = max(len(docs), 1)
        self._idf = {t: math.log(1 + (n - c + 0.5) / (c + 0.5)) for t, c in df.items()}
        self._tf = {fid: Counter(d) for fid, d in docs.items()}
        self._avg = sum(len(d) for d in docs.values()) / n
        self._keytok = {fid: set(toks(f["key"])) for fid, f in self.facts.items()}
        self._deftok = {n["name"]: set(toks(f'{n["name"]} {n.get("entityType", "")} {" ".join(n.get("aliases", []))} {n.get("about", "")}')) for n in self.nodes.values()}

    def _fixed_day(self):
        """The day a demo workspace is read on, from the workspace.json beside the graph folder; None for a real one."""
        try:
            day = json.loads((self.dir.parent / "workspace.json").read_text(encoding="utf-8")).get("today") or ""
            return date.fromisoformat(day) if day else None
        except (OSError, ValueError):
            return None

    def is_personal(self, f: dict) -> bool:
        """For the owner only (role, positioning, staffing, readings): never in team-facing text, never exported."""
        return bool(f.get("personal")) or any(f["key"] == k or f["key"].startswith(k + ".") for k in self.onto.get("personal_keys", []))

    def kinds(self, entity_type) -> set:
        """A type and the supertypes it belongs to (person -> {person, agent})."""
        return self._kinds.get(entity_type, {entity_type})

    def live_edges(self, at: str = "") -> list:
        if not at:
            return [e for e in self.edges.values() if not e.get("valid_to")]
        return [e for e in self.edges.values() if (e.get("valid_from") or "")[:10] <= at and (not e.get("valid_to") or e["valid_to"][:10] > at)]

    def facts_at(self, at: str) -> set:
        """Ids of the facts that held on a day: the second clock (valid time) read backwards."""
        return {fid for fid, f in self.facts.items()
                if (f.get("valid_from") or f.get("as_of") or "")[:10] <= at and (not f.get("valid_to") or f["valid_to"][:10] > at)}

    def resolve(self, name: str):
        return self.alias.get(norm(name.strip()))

    def mentions(self, text: str) -> list:
        tn = norm(text)
        hits = [norm(m) for m in self._short.findall(text)] + self._long.findall(tn)
        keep = []
        for m in dict.fromkeys(hits):
            inside = sum(tn.count(o) * o.count(m) for o in set(hits) if o != m and m in o)
            if tn.count(m) > inside:
                keep.append(self.alias[m])
        return list(dict.fromkeys(keep))

    # ---------------------------------------------------------------- layers
    def ref_kind(self, ref: str) -> tuple:
        """What a reference is: (entity type or None, layer, node name). A meeting is an episode, an ADR a rule, a Jira key
        a ticket, a URL a finding. The node name drops a parenthetical remark, so one meeting is one node."""
        name = re.sub(r"\s+", " ", re.sub(r"\([^)]*\)", " ", ref)).strip()[:80]
        m = re.match(r"(?i)^adr[- ]?(\d{3,4})\b", name)
        if m:
            name = "ADR-%04d" % int(m.group(1))
        for rx, etype, layer in [(k["re"], k.get("type"), k.get("layer", "")) for k in self.onto.get("ref_kinds", [])] + REF_KINDS:
            try:
                if re.search(rx, name):
                    return etype, layer, name
            except re.error:
                continue
        return None, "source", name

    def layer_of(self, f: dict) -> str:
        """The layer a fact sits in. Stored only when it was stated (an inference, an override); otherwise read from where the
        fact comes from: a pinned standing rule and a rule of record are rules, what the owner said is input, and so on."""
        if self.is_personal(f):
            return "personal"
        if f.get("layer") in LAYERS:
            return f["layer"]
        if f.get("derived_from"):
            return "inference"
        got = {self.ref_kind(r)[1] for r in f.get("refs", [])}
        if f.get("priority") == 1:
            got.add("rules")
        return next((x for x in LAYER_ORDER if x in got), "source")

    def layers(self) -> dict:
        """Facts per layer, the nodes each layer rests on and how the layers connect (shared entities across layers)."""
        cur = [f for f in self.facts.values() if f.get("status", "current") == "current"]
        by, cross, ents = defaultdict(list), Counter(), defaultdict(set)
        for f in cur:
            lay = self.layer_of(f)
            by[lay].append(f["id"])
            for e in set(self.about[f["id"]]) | set(self.evidence.get(f["id"], [])):
                ents[e].add(lay)
        for e, ls in ents.items():
            for a in ls:
                for b in ls:
                    if a < b:
                        cross[f"{a}<->{b}"] += 1
        types = Counter(n.get("entityType") for n in self.nodes.values())
        return {"facts": {k: len(by[k]) for k in LAYERS if by.get(k)}, "nodes": {t: types[t] for t in ("rule", "episode", "ticket", "finding", "epic", "document") if types.get(t)},
                "shared_entities_between_layers": dict(cross.most_common(12)), "co_named_pairs": sum(1 for c in self.cooc.values() if c >= 2),
                "communities": [c[:8] for c in self.communities()[:8]], "ontology_version": self.onto.get("version", "none"),
                "learned_from_use": [f'{x["section"]}: {x["name"]}' for x in self.onto.get("learned", [])]}

    def communities(self) -> list:
        """Groups of entities that hang together (label propagation over stored relations and co-naming), largest first."""
        ents = sorted(self.nodes)
        nb = {e: {x: w for x, w in self.adj.get(e, {}).items() if x in self.nodes and w >= 0.5} for e in ents}
        deg = {e: sum(nb[e].values()) or 1 for e in ents}
        hubs = set(sorted(ents, key=lambda e: -deg[e])[:max(len(ents) // 25, 2)])     # what everything touches (the platform, the initiative) says nothing about a group
        nb = {e: {x: w / math.sqrt(deg[x]) for x, w in v.items() if x not in hubs} for e, v in nb.items()}
        label = {e: e for e in ents}
        for _ in range(12):
            moved = False
            for e in ents:
                votes = Counter()
                for x, w in nb[e].items():
                    votes[label[x]] += w
                if votes:
                    best = min((-v, l) for l, v in votes.items())[1]
                    if best != label[e]:
                        label[e], moved = best, True
            if not moved:
                break
        groups = defaultdict(list)
        for e, l in label.items():
            if e not in hubs:
                groups[l].append(e)
        pri = self.priority()
        return sorted((sorted(g, key=lambda x: -pri.get(x, 0)) for g in groups.values() if len(g) >= 3), key=len, reverse=True)

    def near(self, fid: str, k: int = 3) -> list:
        """Current facts on other keys that say something close to this one: read them before trusting either. Same
        entities and the same words is where a contradiction or a duplicate hides."""
        f = self.facts.get(fid)
        if not f:
            return []
        mine, tf, out = set(self.about.get(fid, [])), self._tf.get(fid, {}), []
        for oid, o in self.facts.items():
            if oid == fid or o.get("status", "current") != "current" or o["key"] == f["key"]:
                continue
            share = mine & set(self.about.get(oid, []))
            if not share:
                continue
            ot = self._tf.get(oid, {})
            num = sum(self._idf.get(t, 0) ** 2 * min(c, ot[t]) for t, c in tf.items() if t in ot)
            den = math.sqrt(sum((self._idf.get(t, 0) * c) ** 2 for t, c in tf.items()) * sum((self._idf.get(t, 0) * c) ** 2 for t, c in ot.items())) or 1
            if num / den >= 0.35:
                out.append((round(num / den, 2), oid))
        return [oid for _, oid in sorted(out, reverse=True)[:k]]

    # --------------------------------------------------------------- derived
    def derived(self) -> list:
        """Relations that follow from the stored ones and are never stored: the transitive closure of a link type and
        two-step chains, as named in the ontology. Returns (from, name, to) triples."""
        if self._derived is None:
            out, by = set(), defaultdict(list)
            for e in self.live_edges():
                by[e["relationType"]].append((e["from"], e["to"]))
            for d in self.onto.get("derived", []):
                if d.get("transitive_of"):
                    nxt = defaultdict(set)
                    for a, b in by[d["transitive_of"]]:
                        nxt[a].add(b)
                    for a in list(nxt):
                        seen, todo = set(), list(nxt[a])
                        while todo:
                            b = todo.pop()
                            if b not in seen and b != a:
                                seen.add(b)
                                todo += nxt.get(b, ())
                        out |= {(a, d["name"], b) for b in seen - nxt[a]}      # the direct ones are already stored
                elif d.get("chain"):
                    r1, r2 = d["chain"]
                    idx = defaultdict(list)
                    for a, b in by[r2]:
                        idx[a].append(b)
                    out |= {(a, d["name"], c) for a, b in by[r1] for c in idx.get(b, ())}
            self._derived = sorted(out)
        return self._derived

    def triples(self, rel: str) -> list:
        """(from, to) pairs of a stored link type or of a derived relation."""
        if rel in self.onto.get("link_types", {}):
            return [(e["from"], e["to"]) for e in self.live_edges() if e["relationType"] == rel]
        return [(a, b) for a, n, b in self.derived() if n == rel]

    # --------------------------------------------------------------- ranking
    def _recency(self, as_of: str) -> float:
        try:
            age = (today() - date.fromisoformat((as_of + "-01")[:10])).days
        except ValueError:
            age = 365
        return 0.6 + 0.4 * 0.5 ** (max(age, 0) / 60)          # a rule keeps at least 0.6 of its weight however old

    def weight(self, f: dict, on_topic: bool = True) -> float:
        """Authority x status x recency x priority. A pinned rule gets its lift only when the question is on its topic."""
        pri = f.get("priority", 2)
        return (TIER_WEIGHT[tier_of(f.get("refs", []))] * STATUS_WEIGHT.get(f.get("status", "current"), 1.0)
                * self._recency(f.get("as_of", "")) * (1.0 if pri == 1 and not on_topic else PRIORITY_WEIGHT.get(pri, 1.0)))

    def priority(self) -> dict:
        """Static importance of each entity: how connected it is and how fresh and authoritative its current facts are."""
        pri = {}
        for name in self.nodes:
            fs = [self.facts[x] for x in self.adj[name] if x in self.facts]
            pri[name] = round(math.log(1 + len(self.adj[name])) * (1 + sum(self.weight(f) for f in fs) / (1 + len(fs))), 3)
        return pri

    def rank(self, query: str, history: bool = False, at: str = "") -> tuple:
        q = {t: 1.0 for t in toks(query)}
        for t in list(q):                                      # the ontology's vocabulary widens the question (synonyms, pt -> en)
            for key, more in self.onto.get("synonyms", {}).items():
                if t.startswith(key):
                    for m in toks(" ".join(more)):
                        q.setdefault(m, 0.6)
        lex = {}
        for fid, tf in self._tf.items():
            s, dl = 0.0, sum(tf.values())
            for t, w in q.items():
                if t in tf:
                    s += w * self._idf.get(t, 0) * tf[t] * 2.2 / (tf[t] + 1.2 * (0.75 + 0.25 * dl / (self._avg or 1)))
                    if t in self._keytok[fid]:                 # the question names the fact's own topic: it is THE fact on it
                        s += w * 1.5 * self._idf.get(t, 0)
            if s:
                lex[fid] = s
        top = max(lex.values(), default=0) or 1
        seeds = self.mentions(query)
        restart = {e: 1.0 for e in seeds}
        if not seeds:                                          # no name in the question: an entity whose definition fits it
            fit = sorted(((sum(w for t, w in q.items() if t in dt), e) for e, dt in self._deftok.items() if e not in seeds), reverse=True)[:2]
            for sc, e in fit:
                if sc >= 2.0:
                    seeds.append(e)
                    restart[e] = 0.5
        restart.update({fid: s / top for fid, s in lex.items() if s / top >= 0.5})
        ppr = {}
        if restart:                                            # personalised PageRank: short walks from what the question names
            z = sum(restart.values())
            p = {k: v / z for k, v in restart.items()}
            ppr = dict(p)
            for _ in range(12):
                nxt = defaultdict(float)
                for node, mass in ppr.items():
                    out = self.adj.get(node)
                    if out:
                        tot = sum(out.values())
                        for nb, w in out.items():
                            nxt[nb] += 0.5 * mass * w / tot
                for k, v in p.items():
                    nxt[k] += 0.5 * v
                ppr = nxt
        ptop = max((v for k, v in ppr.items() if k in self.facts), default=0) or 1
        held = self.facts_at(at) if at else None
        if ppr and (held is not None or history):              # a fact that is not current has no edge in the walk:
            for fid in (held if held is not None else self.facts):          # it gets what one step from its entities would bring
                if fid not in self.adj and fid in self.facts:
                    ppr[fid] = sum(0.5 * ppr.get(e, 0) / (sum(self.adj[e].values()) + 1) for e in self.about.get(fid, ()) if e in self.adj)
        scored = []
        for fid, f in self.facts.items():
            if held is not None:
                if fid not in held:
                    continue
            elif f.get("status", "current") != "current" and not history:
                continue
            base = 0.55 * lex.get(fid, 0) / top + 0.45 * ppr.get(fid, 0) / ptop
            if base > 0.02:
                named = any(w == 1.0 and t in self._keytok[fid] for t, w in q.items())      # the question uses a word of the fact's key
                scored.append((base * self.weight({**f, "status": "current"} if held is not None else f, named), fid))
        return sorted(scored, reverse=True), seeds

    # ----------------------------------------------------------------- reads
    def view_line(self, f: dict) -> str:
        """A fact exactly as the markdown view shows it (the line format kb.py parses)."""
        return f'- {f["id"]} [{f["key"]}] {f["text"]} @{f.get("as_of", "")} <{",".join(f.get("refs", []))}>' + (f' ~was: {f["was"]}' if f.get("was") else "")

    def line(self, f: dict, cut: int = 0, at: str = "") -> str:
        t = f["text"] if not cut or len(f["text"]) <= cut else f["text"][:cut].rsplit(" ", 1)[0] + " …"
        flag = "" if f.get("status", "current") == "current" else f' {f["status"].upper()}' + (f' by {f["superseded_by"]}' if f.get("superseded_by") else "")
        if at and flag:                                        # it held on that day; say when it stopped
            flag = f' (held then; replaced {f.get("valid_to", "")}' + (f' by {f["superseded_by"]})' if f.get("superseded_by") else ")")
        pin = (" PINNED" if f.get("priority") == 1 else "") + (" PERSONAL" if self.is_personal(f) else "")
        if f.get("derived_from"):                              # never read as stated: an inference shows its premises and its confidence
            pin += f' INFERRED p={f.get("confidence", 0)} <-{",".join(f["derived_from"])}'
        return f'{f["id"]} [{f["key"]}] {t} @{self.stamp(f)} <{",".join(f.get("refs", []))}>{flag}{pin}'

    def rel_lines(self, name: str, history: bool = False, at: str = "") -> list:
        out = []
        for e in (self.edges.values() if history else self.live_edges(at)):
            if name in (e["from"], e["to"]):
                end = f' (until {e["valid_to"]})' if e.get("valid_to") else ""
                out.append(f'{e["from"]} -{e["relationType"]}-> {e["to"]} @{e.get("valid_from", "")}{end}' + (f' [{e["note"]}]' if e.get("note") else ""))
        out.sort()
        if not history and not at:
            out += [f"{a} -{n}-> {b} (derived)" for a, n, b in self.derived() if name in (a, b)]
        return out

    def title(self, name: str, at: str = "") -> str:
        """Name, type and, for a person, the current role and company, both read from relations (one source for a role)."""
        n = self.nodes[name]
        kind = n.get("entityType", "entity")
        if kind == "person":
            rel = {e["relationType"]: e["to"] for e in self.live_edges(at) if e["from"] == name and e["relationType"] in ("has_role", "works_for")}
            kind += "".join(f", {v}" if k == "has_role" else f" @ {v}" for k, v in sorted(rel.items()))
        return f"{name} ({kind})"

    @staticmethod
    def stamp(f: dict) -> str:
        """When a fact happened, as precisely as it is known: the day, or the day and time with its offset."""
        return f["at"][:16] + f["at"][19:] if f.get("at") else f.get("as_of", "")

    def order(self, a: str, b: str) -> dict:
        """Which of two facts is newer, and by which clock. Event time decides when both carry it, or when the days differ;
        otherwise the time each was written decides, and the answer says so."""
        fa, fb = self.facts.get(a), self.facts.get(b)
        if not fa or not fb:
            return {"error": f"unknown fact: {a if not fa else b}"}
        o = older(fa, fb)
        by = "event time"
        if o is None:
            num = lambda f: int(re.sub(r"\D", "", f["id"]) or 0)
            o, by = (written(fa), num(fa)) < (written(fb), num(fb)), "time of writing (same day, no time of day on at least one)"
        new, old = (fb, fa) if o else (fa, fb)
        side = lambda f: {"happened": self.stamp(f), "written": f.get("recorded_at", ""), **({"time_from": f["at_src"]} if f.get("at_src") else {})}
        return {"newer": new["id"], "older": old["id"], "by": by, a: side(fa), b: side(fb),
                "current": [x["id"] for x in (fa, fb) if x.get("status", "current") == "current"]}

    def search(self, query: str, k: int = 8, budget: int = 700, history: bool = False, at: str = "", layer: str = "") -> str:
        """Ranked, token-budgeted answer: the entities the question names (with their relations), then the best facts.
        layer keeps only the facts of one layer (source, input, research, rules, work, inference, personal)."""
        if at and not DAY.match(at):
            return "at must be a date: YYYY-MM-DD"
        if layer and layer not in LAYERS:
            return "layer is one of " + ", ".join(LAYERS)
        if not query.strip():
            pri = sorted(self.priority().items(), key=lambda x: -x[1])[:12]
            cur = [f for f in self.facts.values() if f.get("status", "current") == "current"]
            pins = sorted((f for f in cur if f.get("priority") == 1), key=lambda f: f["id"])
            new = sorted(cur, key=lambda f: f.get("as_of", ""), reverse=True)[:k]
            return "\n".join(["TOP NODES " + " · ".join(f"{n} {p}" for n, p in pri)]
                             + (["PINNED (standing rules)"] + ["- " + self.line(f, 220) for f in pins] if pins else [])
                             + ["NEWEST FACTS"] + ["- " + self.line(f, 220) for f in new])
        history = history or bool(WANTS_HISTORY.search(norm(query)))       # "o que mudou", "antes", "what changed"
        scored, seeds = self.rank(query, history, at)
        if layer:
            scored = [(sc, fid) for sc, fid in scored if self.layer_of(self.facts[fid]) == layer]
        out, used = [], 0

        def add(s: str) -> bool:
            nonlocal used
            if used + len(s) // 4 + 1 > budget:
                return False
            out.append(s)
            used += len(s) // 4 + 1
            return True

        if at:
            add(f"AS OF {at} (relations and facts that held on that day)")
        for e in seeds[:4]:
            n = self.nodes[e]
            add("ENT " + self.title(e, at) + (f': {n["about"]}' if n.get("about") else ""))
            for r in self.rel_lines(e, at=at)[:9]:
                add("  " + r)
        if history and not at:                                 # a change question is answered by what was replaced or ended
            was = [f for f in self.facts.values() if f.get("status", "current") != "current" and f.get("valid_to")
                   and (not seeds or set(self.about.get(f["id"], ())) & set(seeds))]
            gone = [e for e in self.edges.values() if e.get("valid_to") and (not seeds or {e["from"], e["to"]} & set(seeds))]
            rows = [(f["valid_to"], f'{f["valid_to"]} {f["id"]} -> {f.get("superseded_by") or "closed"} [{f["key"]}] was: {f["text"][:170]}'
                     + (" …" if len(f["text"]) > 170 else "") + (f' ({f["closed_why"]})' if f.get("closed_why") else "")) for f in was]
            rows += [(e["valid_to"], f'{e["valid_to"]} {e["from"]} -{e["relationType"]}-> {e["to"]} ended (held from {e.get("valid_from", "?")})') for e in gone]
            if rows and add("CHANGES (replaced or ended, newest first)"):
                cap = used + int(budget * 0.4)
                for _, r in sorted(rows, reverse=True)[:8]:
                    if used > cap or not add("- " + r):
                        break
        add("FACTS (best first; newest wins; authority x recency x status" + ("; PERSONAL = for the owner only, never in team-facing text)" if any(self.is_personal(self.facts[f]) for _, f in scored[:k]) else ")"))
        room = max((budget - used) * 4 // max(min(k, len(scored)), 1) - 40, 160)
        for _, fid in scored[:k]:
            if not add("- " + self.line(self.facts[fid], room, at)):
                break
        if not scored:
            add("- no matching fact; try kb_search for passages")
        return "\n".join(out)

    def card(self, name: str, history: bool = False, at: str = "") -> str:
        e = self.resolve(name)
        if not e:
            return f"no entity named '{name}'. Known types: " + ", ".join(sorted({n.get('entityType', '?') for n in self.nodes.values()}))
        if at and not DAY.match(at):
            return "at must be a date: YYYY-MM-DD"
        n = self.nodes[e]
        held = self.facts_at(at) if at else None
        fs = sorted((self.facts[x] for x in (held if held is not None else self.adj[e]) if x in self.facts and (held is None or e in self.about.get(x, ()))),
                    key=self.weight, reverse=True)
        out = [self.title(e, at) + f" · priority {self.priority()[e]}" + (f' · {n["about"]}' if n.get("about") else "") + (f" · AS OF {at}" if at else ""),
               "aliases: " + ", ".join(n.get("aliases", [])), "RELATIONS"] + ["- " + r for r in self.rel_lines(e, history, at)] + ["FACTS"]
        return "\n".join(out + ["- " + self.line(f, 260, at) for f in fs[:8]])

    def path(self, a: str, b: str, depth: int = 5) -> str:
        """The most telling chain between two entities: fewest steps, with work relations preferred over who employs whom."""
        s, t = self.resolve(a), self.resolve(b)
        if not s or not t:
            return f"unknown entity: {a if not s else b}"
        nb = defaultdict(list)
        for e in self.live_edges():
            c = PATH_COST.get(e["relationType"], 1)
            nb[e["from"]].append((e["to"], f'-{e["relationType"]}->', c))
            nb[e["to"]].append((e["from"], f'<-{e["relationType"]}-', c))
        best, prev, heap = {s: 0}, {s: None}, [(0, 0, s)]
        while heap:
            cost, steps, u = heapq.heappop(heap)
            if u == t:
                break
            if steps >= depth or cost > best.get(u, 1e9):
                continue
            for v, lab, c in nb[u]:
                if cost + c < best.get(v, 1e9):
                    best[v], prev[v] = cost + c, (u, lab)
                    heapq.heappush(heap, (cost + c, steps + 1, v))
        if t not in prev:
            return f"no path between {s} and {t} within {depth} steps"
        chain, cur = [t], t
        while prev[cur]:
            u, lab = prev[cur]
            chain += [lab, u]
            cur = u
        return " ".join(reversed(chain))

    def changes(self, days: int = 7, limit: int = 40) -> list:
        """What the governed writes changed in the last days, newest first (from log.jsonl)."""
        p, out = self.dir / "log.jsonl", []
        if not p.exists():
            return out
        cut = (_now() - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%S")
        for line in reversed(p.read_text(encoding="utf-8").splitlines()):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if r.get("at", "") < cut or len(out) >= limit:
                break
            a, at = r.get("action"), r.get("at", "")[:16]
            if a == "fact_put":
                out.append(f'{at} fact {r["id"]} [{r["key"]}]' + (f' replaces {", ".join(r["superseded"])}' if r.get("superseded") else " (new)"))
            elif a == "fact_close":
                out.append(f'{at} fact {r["id"]} closed: {r.get("why", "")[:80]}')
            elif a == "fact_pin":
                out.append(f'{at} fact {r["id"]} priority -> {r.get("priority")}')
            elif a in ("link", "unlink"):
                out.append(f'{at} {a} {r.get("relation", "").replace("|", " ")}' + (f' (ended {len(r["ended"])} earlier)' if r.get("ended") else ""))
            elif a == "entity_put":
                out.append(f'{at} entity {r.get("name")} ({r.get("entityType")})')
            elif a == "absorb_view" and (r.get("edited") or r.get("added")):
                out.append(f'{at} hand edits of the view taken in: {r.get("edited", 0)} changed, {r.get("added", 0)} new')
            elif a in ("migrate", "ontology_upgrade", "ontology_edit") or (a == "consolidate" and r.get("moved")):
                out.append(f'{at} {a} ' + " ".join(f"{k}={v}" for k, v in r.items() if k not in ("at", "action", "by", "loose"))[:90])
        return out

    # ---------------------------------------------------------------- checks
    def ask(self, c: dict) -> list:
        """Answer one competency question from the graph: typed edges (stored or derived) or the best facts."""
        if c["op"] == "edges":
            src, dst = (self.resolve(c[k]) if c.get(k) else None for k in ("from", "to"))
            if (c.get("from") and not src) or (c.get("to") and not dst):
                return []
            want = 0 if c.get("want") == "from" else 1
            got = {t[want] for t in self.triples(c["relation"]) if (not dst or t[1] == dst) and (not src or t[0] == src)}
            if c.get("types"):
                got = {x for x in got if self.kinds(self.nodes.get(x, {}).get("entityType")) & set(c["types"])}
            if any(self.resolve(x) not in got for x in c.get("expect", [])):
                return []                                      # the expected entity is not in the answer: the question fails
            return sorted(got)
        if c["op"] == "layer":                                 # the current facts of one layer
            return sorted(f["id"] for f in self.facts.values() if f.get("status", "current") == "current" and self.layer_of(f) == c["layer"])
        if c["op"] == "rests_on":                              # the nodes (meetings, rules, tickets) the best fact for a question rests on
            best = [fid for _, fid in self.rank(c["query"])[0][:1]]
            return sorted(n for fid in best for n in self.evidence.get(fid, []) if not c.get("types") or self.nodes[n].get("entityType") in c["types"])
        top = [fid for _, fid in self.rank(c["query"])[0][: c.get("k", 3)]]
        return [fid for fid in top if self.facts[fid]["key"] in c["expect"]] if c.get("expect") else top

    def lint(self) -> tuple:
        """Pitfalls of the ontology itself: names that point nowhere (errors) and definitions nothing uses (notes)."""
        err, notes, o = [], [], self.onto
        types, sup, links = o.get("entity_types", {}), o.get("supertypes", {}), o.get("link_types", {})
        known, names = set(types) | set(sup), {d["name"] for d in o.get("derived", [])}
        for s, members in sup.items():
            err += [f'ontology: supertype "{s}" lists an unknown type "{m}"' for m in members if m not in types]
            if s in types:
                err.append(f'ontology: "{s}" is both an entity type and a supertype')
        for name, lt in links.items():
            err += [f'ontology: link type "{name}" names an unknown type "{t}"' for side in ("from", "to") for t in lt.get(side, []) if t not in known]
        for d in o.get("derived", []):
            for r in ([d["transitive_of"]] if d.get("transitive_of") else d.get("chain", [])):
                if r not in links:
                    err.append(f'ontology: derived relation "{d["name"]}" uses an unknown link type "{r}"')
            if d["name"] in links:
                err.append(f'ontology: derived relation "{d["name"]}" has the name of a stored link type')
        for s in o.get("shapes", []):
            for r in [s.get("relation"), (s.get("for_each") or {}).get("relation")]:
                if r and r not in links:
                    err.append(f'ontology: a {s["kind"]} shape uses an unknown link type "{r}"')
        for c in o.get("competency_questions", []):
            if c["op"] == "edges" and c["relation"] not in links and c["relation"] not in names:
                err.append(f'ontology: question "{c["q"]}" uses an unknown relation "{c["relation"]}"')
        used_t = {n.get("entityType") for n in self.nodes.values()}
        used_l = {e["relationType"] for e in self.edges.values()}
        if set(types) - used_t:
            notes.append("entity types with no entity yet: " + ", ".join(sorted(set(types) - used_t)))
        if set(links) - used_l:
            notes.append("link types with no relation yet: " + ", ".join(sorted(set(links) - used_l)))
        return err, notes

    def check(self) -> dict:
        """Validate the graph against the ontology's shapes, scan the ontology for pitfalls and run its competency questions."""
        err, warn = [], []
        lint_err, notes = self.lint()
        err += lint_err
        types, links = self.onto.get("entity_types", {}), self.onto.get("link_types", {})
        cur = [f for f in self.facts.values() if f.get("status", "current") == "current"]
        level = lambda s: err if s.get("severity") == "error" else warn
        for name in sorted(set(self.bad_lines)):
            err.append(f"{name}: {self.bad_lines.count(name)} unreadable line(s), skipped: open the file and repair or remove them")
        for n in self.nodes.values():
            if types and n.get("entityType") not in types:
                warn.append(f'entity {n["name"]}: type "{n.get("entityType")}" is not in the ontology')
        for a, owners in sorted(self.alias_clash.items()):
            warn.append(f'alias "{a}" names two entities ({", ".join(sorted(owners))}): a question that uses it reaches only the first')
        for kind, b in self.onto.get("bindings", {}).items():
            rx = re.compile(b["name_pattern"])
            for n in self.nodes.values():
                if n.get("entityType") == kind and not rx.search(n["name"]) and not any(rx.search(a) for a in n.get("aliases", [])):
                    warn.append(f'entity {n["name"]}: a {kind} is bound to {b.get("system", "its system")} and needs a name or alias like {b["name_pattern"]}')
        for e in self.live_edges():
            lt = links.get(e["relationType"])
            if not lt:
                err.append(f'relation {self._id(e)}: link type is not in the ontology')
                continue
            for side in ("from", "to"):
                n = self.nodes.get(e[side])
                if not n:
                    err.append(f'relation {self._id(e)}: {e[side]} is not an entity')
                elif lt.get(side) and not self.kinds(n.get("entityType")) & set(lt[side]):
                    err.append(f'relation {self._id(e)}: {e[side]} is a {n.get("entityType")}, {e["relationType"]} expects {"/".join(lt[side])} on the {side} side')
        for rel, lt in links.items():                          # a transitive link type must not loop (A part_of B part_of A)
            if lt.get("transitive"):
                nxt = defaultdict(set)
                for a, b in self.triples(rel):
                    nxt[a].add(b)
                for a in sorted(nxt):
                    seen, todo = set(), list(nxt[a])
                    while todo:
                        b = todo.pop()
                        if b not in seen:
                            seen.add(b)
                            todo += nxt.get(b, ())
                    if a in seen:
                        err.append(f'{a}: "{rel}" loops back to itself; a transitive relation cannot contain a cycle')
        for s in self.onto.get("shapes", []):
            kind = s["kind"]
            if kind == "required":
                for f in cur:
                    miss = [k for k in s["fields"] if not f.get(k)]
                    if miss:
                        level(s).append(f'{f["id"]} [{f["key"]}]: missing {", ".join(miss)}')
            elif kind == "unique_current_key":
                for key, c in Counter(f["key"] for f in cur).items():
                    if c > 1:
                        err.append(f'key [{key}] has {c} current facts: {", ".join(f["id"] for f in cur if f["key"] == key)} (newest should supersede the others)')
            elif kind == "max_current":
                side = s.get("per", "from")
                for who, c in Counter(e[side] for e in self.live_edges() if e["relationType"] == s["relation"]).items():
                    if c > s["max"]:
                        level(s).append(f'{who}: {c} current "{s["relation"]}" relations, at most {s["max"]} expected')
            elif kind == "min_current":                        # completeness: every member of a set has the relation
                fe, side = s["for_each"], s.get("per", "from")
                members = [a for a, b in self.triples(fe["relation"]) if b == self.resolve(fe["to"])
                           and (not fe.get("types") or self.kinds(self.nodes.get(a, {}).get("entityType")) & set(fe["types"]))]
                have = Counter(t[0 if side == "from" else 1] for t in self.triples(s["relation"]))
                for m in sorted(set(members)):
                    if have[m] < s.get("min", 1):
                        level(s).append(f'{m}: no current "{s["relation"]}" relation ({s.get("about", "required")})')
            elif kind == "stale":
                for f in cur:
                    if any(f["key"].startswith(p) for p in s["key_prefixes"]):
                        try:
                            age = (today() - date.fromisoformat((f.get("as_of", "") + "-01")[:10])).days
                        except ValueError:
                            continue
                        if age > s["max_age_days"]:
                            warn.append(f'{f["id"]} [{f["key"]}]: dated {f.get("as_of")}, older than {s["max_age_days"]} days for a "{f["key"].split(".")[0]}" fact: confirm or supersede')
            elif kind == "forbid_pattern":
                rx = re.compile(s["pattern"])
                if s.get("scope") == "entity":
                    for n in self.nodes.values():
                        if (not s.get("entity") or n["name"] == s["entity"]) and rx.search(n.get("about", "")):
                            level(s).append(f'entity {n["name"]}: {s["why"]}')
                    continue
                for f in cur:
                    if rx.search(f["text"]) and f["id"] not in s.get("except", []) and f["key"] not in s.get("except_keys", []):
                        level(s).append(f'{f["id"]} [{f["key"]}]: {s["why"]}')
        for f in self.facts.values():
            if SECRET.search(f["text"]):
                err.append(f'{f["id"]}: looks like a credential; never store one')
        for f in cur:
            if f.get("refs") == [VIEW_EDIT]:
                warn.append(f'{f["id"]} [{f["key"]}]: typed straight into the view, so its source is unknown: put it again with kb_fact_put and its refs')
        keys = defaultdict(set)                                # one id carrying two keys = a write that hid another fact
        for name in ("history.jsonl", "facts.jsonl"):
            p = self.dir / name
            for line in (p.read_text(encoding="utf-8").splitlines() if p.exists() else []):
                try:
                    r = json.loads(line)
                    if r.get("type") == "fact":
                        keys[r["id"]].add(r["key"])
                except (ValueError, KeyError):
                    pass
        for fid, ks in sorted(keys.items()):
            if len(ks) > 1:
                warn.append(f'{fid} has carried {len(ks)} keys ({", ".join(sorted(ks))}): check that no fact was hidden by a concurrent write')
        nodef = sorted(n["name"] for n in self.nodes.values() if not n.get("about"))
        if nodef:
            notes.append(f"{len(nodef)} entities without a definition: " + ", ".join(nodef[:10]) + (" …" if len(nodef) > 10 else ""))
        alone = sorted(n for n in self.nodes if not self.adj.get(n))
        if alone:
            notes.append(f"{len(alone)} entities with no relation and no current fact: " + ", ".join(alone[:10]) + (" …" if len(alone) > 10 else ""))
        nosrc = [self._id(e) for e in self.live_edges() if not e.get("source")]
        if nosrc:
            notes.append(f"{len(nosrc)} relations without a source: " + ", ".join(nosrc[:5]))
        for f in cur:
            if (f.get("layer") == "inference" or f.get("confidence")) and not f.get("derived_from"):
                err.append(f'{f["id"]}: an inference without the facts it is drawn from')
            for d in f.get("derived_from", []):
                if self.facts.get(d, {}).get("status", "current") != "current":
                    warn.append(f'{f["id"]}: drawn from {d}, which is no longer current: read it again or close it')
        untimed = [f["id"] for f in cur if not f.get("recorded_at")]
        if untimed:
            err.append(f"{len(untimed)} fact(s) without the time they were written: " + ", ".join(untimed[:8]))
        same, loose = defaultdict(list), []
        for f in cur:
            day = f.get("as_of", "")
            if f.get("at") or len(day) != 10 or wday(f) == day:  # timed, a standing fact dated by month, or written that same day
                continue
            loose.append(f["id"])
            for e in self.about.get(f["id"], [])[:6]:
                same[(e, day)].append(f["id"])
        clash = sum(1 for v in same.values() if len(v) >= 4)
        if loose:
            notes.append(f"{len(loose)} fact(s) carry a day, no time of day, and were written on a later day: within that day their order is the ledger order"
                         + (f" ({clash} entity-days hold four or more of them)" if clash else "") + "; where the source gives the time, set it with fact_when")
        learned = self.onto.get("learned", [])
        if learned:
            notes.append(f"the ontology learned {len(learned)} item(s) from use: " + ", ".join(f'{x["name"]} ({x["at"]})' for x in learned[-8:]))
        cq = []
        for c in self.onto.get("competency_questions", []):
            got = self.ask(c)
            ok = len(got) >= c.get("min", 1)
            cq.append({"q": c["q"], "ok": ok, "answer": got[:8]})
            if not ok and c.get("optional"):                   # a question a young graph cannot answer yet: a note, not an error
                notes.append(f'not answered yet: {c["q"]}')
            elif not ok:
                err.append(f'competency question not answered: {c["q"]}')
        return {"errors": err, "warnings": warn, "notes": notes, "competency": cq, "stats": self.stats()}

    def stats(self) -> dict:
        cur = [f for f in self.facts.values() if f.get("status", "current") == "current"]
        return {"entities": len(self.nodes), "relations": len(self.live_edges()), "relations_ended": len(self.edges) - len(self.live_edges()),
                "relations_derived": len(self.derived()), "facts_current": len(cur), "facts_superseded": len(self.facts) - len(cur),
                "facts_pinned": sum(1 for f in cur if f.get("priority") == 1), "ontology_version": self.onto.get("version", "none")}

    # ------------------------------------------------- governed writes (actions)
    @contextmanager
    def _tx(self):
        """One writer at a time, across processes. The state is read again inside the lock, so two writers never give the
        same id to two facts. Re-entrant within one Graph object."""
        with self._mutex:                                      # one thread of this process at a time
            if self._depth:                                    # an action inside an action (migrate, absorb): same lock
                self._depth += 1
                try:
                    yield
                finally:
                    self._depth -= 1
                    self.load()
                return
            self.dir.mkdir(parents=True, exist_ok=True)
            lk = None
            try:
                lk = open(self.dir / "_lock", "w")
                if fcntl:
                    fcntl.flock(lk, fcntl.LOCK_EX)
            except OSError:                                    # a folder that cannot lock still takes the write
                pass
            self._depth = 1
            try:
                self.load()
                yield
            finally:
                self._depth = 0
                self.load()
                if lk:
                    try:
                        if fcntl:
                            fcntl.flock(lk, fcntl.LOCK_UN)
                    except OSError:
                        pass
                    finally:
                        lk.close()

    def _append(self, name: str, rec: dict):
        self.dir.mkdir(parents=True, exist_ok=True)
        with (self.dir / name).open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    def _replace(self, path: Path, text: str):
        tmp = path.with_name(path.name + ".tmp")
        tmp.write_text(text, encoding="utf-8")
        os.replace(tmp, path)                                  # a reader sees the old file or the new one, never half of it

    def _log(self, action: str, **args):
        self._append("log.jsonl", {"at": now(), "action": action, "by": self.actor, **args})

    def _evolve(self, section: str, name: str, entry, first: str) -> bool:
        """The ontology learns from use: a link type or an entity type that a write needs and the ontology lacks is added,
        marked as learned, dated and logged. What was defined by hand is never changed here, and nothing is ever removed."""
        ev = self.onto.get("evolution", {})
        if not ev.get("auto") or not AUTO_NAME.match(name) or name in self.onto.get("supertypes", {}):
            return False
        if sum(1 for x in self.onto.get("learned", []) if x["section"] == section) >= ev.get("max_learned_per_section", 60):
            return False
        with self._tx():
            o = json.loads(json.dumps(self.onto))
            if name in o.setdefault(section, {}):
                return True
            o[section][name] = entry
            day = today().isoformat()
            o.setdefault("learned", []).append({"section": section, "name": name, "at": day, "first": first[:120]})
            v = [int(x) for x in re.findall(r"\d+", str(o.get("version", "1.0.0")))[:3]] + [0, 0, 0]
            o["version"] = f"{v[0]}.{v[1]}.{v[2] + 1}"
            o.setdefault("changes", []).append(f'{o["version"]} @{day}: learned from use: {section[:-1].replace("_", " ")} "{name}" ({first[:80]})')
            self._replace(self.dir / "ontology.json", json.dumps(o, ensure_ascii=False, indent=1))
            self._log("ontology_edit", learned=f"{section}:{name}", version=o["version"], first=first[:120])
            self.onto = o
        return True

    def _auto_nodes(self, refs) -> list:
        """A reference that names a meeting, a rule, a ticket or a finding becomes a node the first time it is used, so the
        fact that cites it is tied to it. Called inside a write."""
        made, types = [], self.onto.get("entity_types", {})
        for r in refs:
            etype, _, name = self.ref_kind(r)
            if not etype or etype not in types or self.resolve(name) or len(name) < 3:
                continue
            self._append("nodes.jsonl", {"type": "entity", "name": name, "entityType": etype, "aliases": [], "about": "", "auto": True, "recorded_at": now()})
            self.nodes[name] = {"name": name, "entityType": etype}
            self.alias[norm(name)] = name
            made.append(name)
        if made:
            self._log("auto_nodes", names=made)
        return made

    def _triples(self, text: str, source: str, day: str) -> tuple:
        """Relations written in the text in the store's own notation, A -relation-> B, are stored as relations. Both ends
        must be entities the graph knows; a relation the ontology lacks is learned."""
        linked, skipped = [], []
        for m in ARROW.finditer(text):                         # the entity is the longest known name that ends at the arrow, and the longest that starts after it
            rel = m.group(1)
            left = re.split(r"[;,(\[]\s*|\.\s+| -[a-z_]+-> ", text[:m.start()])[-1].split()
            right = re.split(r"[;,)\]]|\.(?:\s|$)| @| -[a-z_]+-> ", text[m.end():])[0].split()
            a = next((x for x in (self.resolve(" ".join(left[i:])) for i in range(max(len(left) - 6, 0), len(left))) if x), None)
            b = next((x for x in (self.resolve(" ".join(right[:j])) for j in range(min(len(right), 6), 0, -1)) if x), None)
            if not a or not b:
                skipped.append(f'{" ".join(left[-4:])} -{rel}-> {" ".join(right[:4])}: unknown entity')
                continue
            r = self.link(a, rel, b, source, day)
            (linked if "relation" in r or "unchanged" in r else skipped).append(r.get("relation") or r.get("unchanged") or f'{a} -{rel}-> {b}: {r.get("error", "")[:90]}')
        return linked, skipped

    def backfill(self) -> dict:
        """Give every current fact the nodes its references name (meetings, rules, tickets, findings). Run by consolidate; it changes no fact."""
        with self._tx():
            made = self._auto_nodes([r for f in self.facts.values() if f.get("status", "current") == "current" for r in f.get("refs", [])])
        return {"nodes_added": len(made), "names": made[:40]}

    def bench(self, rounds: int = 5) -> dict:
        """How fast the graph answers: milliseconds per ranked search over the competency questions and a reload."""
        import time
        qs = [c.get("q", "") for c in self.onto.get("competency_questions", [])] or ["who builds what", "design rules"]
        ts = []
        for _ in range(rounds):
            for q in qs:
                t = time.perf_counter()
                self.search(q)
                ts.append((time.perf_counter() - t) * 1000)
        ts.sort()
        t = time.perf_counter()
        self.load()
        return {"searches": len(ts), "p50_ms": round(ts[len(ts) // 2], 2), "p95_ms": round(ts[int(len(ts) * 0.95) - 1], 2), "max_ms": round(ts[-1], 2),
                "reload_ms": round((time.perf_counter() - t) * 1000, 2), "facts": len(self.facts), "nodes": len(self.nodes), "edges": len(self.edges)}

    def entity_put(self, name: str, entity_type: str, aliases=(), about: str = "") -> dict:
        types = self.onto.get("entity_types", {})
        if types and entity_type not in types and self._evolve("entity_types", entity_type, f"learned from use: first entity {name}", name):
            types = self.onto.get("entity_types", {})
        if types and entity_type not in types:
            abstract = " (a supertype groups types; an entity takes one of its members)" if entity_type in self.onto.get("supertypes", {}) else ""
            return {"error": f'type "{entity_type}" is not in the ontology{abstract}: ' + ", ".join(sorted(types))}
        with self._tx():
            old = self.nodes.get(name, {})
            rec = {"type": "entity", "name": name, "entityType": entity_type, "aliases": sorted({*old.get("aliases", []), *aliases} - {name}),
                   "about": about or old.get("about", ""), **({"auto": True} if old.get("auto") else {}), "recorded_at": now()}
            self._append("nodes.jsonl", rec)
            self._log("entity_put", name=name, entityType=entity_type)
        clash = sorted(a for a, owners in self.alias_clash.items() if name in owners)
        return {"entity": name, "new": not old, **({"alias_also_names_another_entity": clash} if clash else {})}

    def link(self, src: str, rel: str, dst: str, source: str = "", as_of: str = "", note: str = "") -> dict:
        """Relate two entities. note = how or where the relation holds, in a few words (an attribute of the relation)."""
        w = when(as_of)
        if w is None:
            return {"error": "as_of is a day (YYYY-MM-DD) or an absolute moment (YYYY-MM-DDTHH:MM with an offset)"}
        as_of, at = w
        note = re.sub(r"\s+", " ", note).strip()
        if SECRET.search(note):
            return {"error": "this looks like a credential: never stored"}
        with self._tx():
            a, b, lt = self.resolve(src), self.resolve(dst), self.onto.get("link_types", {}).get(rel)
            if not a or not b:
                return {"error": f"unknown entity: {src if not a else dst}. Add it with entity_put first."}
            if not lt and self._evolve("link_types", rel, {"from": [], "to": [], "about": f"learned from use: first seen {a} -> {b}", "origin": "learned"}, f"{a} -{rel}-> {b}"):
                lt = self.onto.get("link_types", {}).get(rel)
            if not lt:
                return {"error": f'link type "{rel}" is not in the ontology: ' + ", ".join(sorted(self.onto.get("link_types", {})))}
            for side, n in (("from", a), ("to", b)):
                if lt.get(side) and not self.kinds(self.nodes[n].get("entityType")) & set(lt[side]):
                    return {"error": f'{n} is a {self.nodes[n].get("entityType")}; "{rel}" expects {"/".join(lt[side])} on the {side} side'}
            day, ended = as_of or today().isoformat(), []
            if any((e["from"], e["relationType"], e["to"]) == (a, rel, b) for e in self.live_edges()):
                return {"unchanged": f"{a} -{rel}-> {b}"}
            if lt.get("transitive"):                           # A part_of B part_of A cannot hold
                nxt, seen, todo = defaultdict(set), set(), [b]
                for x, y in self.triples(rel):
                    nxt[x].add(y)
                while todo:
                    x = todo.pop()
                    if x not in seen:
                        seen.add(x)
                        todo += nxt.get(x, ())
                if a in seen:
                    return {"error": f'{a} -{rel}-> {b} would close a loop: {b} already reaches {a} through "{rel}"'}
            if lt.get("single"):                               # one current value: the newest wins, the old one is closed, not deleted
                side = lt["single"]
                for e in self.live_edges():
                    if e["relationType"] == rel and e[side] == (a if side == "from" else b) and (e["from"], e["to"]) != (a, b):
                        self._append("edges.jsonl", {**e, "valid_to": day, "recorded_at": now()})
                        ended.append(self._id(e))
            self._append("edges.jsonl", {"type": "relation", "from": a, "to": b, "relationType": rel, "valid_from": day, "valid_to": None, "source": source,
                                         **({"note": note} if note else {}), **({"at": at} if at else {}), "recorded_at": now()})
            self._log("link", relation=f"{a}|{rel}|{b}", ended=ended, source=source)
        return {"relation": f"{a} -{rel}-> {b}", "ended": ended}

    def unlink(self, src: str, rel: str, dst: str, as_of: str = "", why: str = "") -> dict:
        if as_of and not DAY.match(as_of):
            return {"error": "as_of must be a date: YYYY-MM-DD"}
        with self._tx():
            key = f"{self.resolve(src)}|{rel}|{self.resolve(dst)}"
            e = next((x for x in self.live_edges() if f'{x["from"]}|{x["relationType"]}|{x["to"]}' == key), None)
            if not e:
                return {"error": f"no current relation {key}"}
            self._append("edges.jsonl", {**e, "valid_to": as_of or today().isoformat(), "recorded_at": now()})
            self._log("unlink", relation=key, why=why)
        return {"ended": key}

    def _section(self, key: str) -> str:
        best = max((p for p in self.onto.get("key_sections", {}) if key.startswith(p)), key=len, default="")
        return self.onto.get("key_sections", {}).get(best) or self.onto.get("default_section", "Working agreements")

    def _next_id(self) -> str:
        return "FT-%03d" % (max((int(i[3:]) for i in self.facts), default=0) + 1)

    def fact_put(self, key: str, text: str, refs=(), as_of: str = "", section: str = "", supersedes: str = "", personal: bool = False, priority: int = 0,
                 layer: str = "", derived_from=(), confidence: float = 0.0) -> dict:
        """Assert a fact. A current fact with the same key (or the id in supersedes) is closed, never deleted: newest wins."""
        key, text = key.strip(), re.sub(r"\s+", " ", text).strip()
        refs = [re.sub(r"[<>,]", " ", r).strip() for r in refs if r and r.strip()]
        if SECRET.search(text):
            return {"error": "this looks like a credential: never stored"}
        if not key or not text or not refs:
            return {"error": "a fact needs a key, a text and at least one ref (where it comes from)"}
        if "]" in key or " ~was: " in text:
            return {"error": 'a key cannot hold "]" and a text cannot hold " ~was: " (the view could not show them)'}
        w = when(as_of)
        if w is None:
            return {"error": "as_of is a day (YYYY-MM-DD) or an absolute moment (YYYY-MM-DDTHH:MM with an offset such as +01:00)"}
        as_of, at = w
        if priority not in (0, 1, 2, 3):
            return {"error": "priority is 1 (standing rule, always first), 2 (normal) or 3 (background)"}
        derived_from = [d.strip() for d in derived_from if d and d.strip()]
        if layer and layer not in LAYERS:
            return {"error": "layer is one of " + ", ".join(LAYERS)}
        if layer == "inference" or derived_from or confidence:
            if not derived_from or any(d not in self.facts for d in derived_from):
                return {"error": "an inference names the facts it is drawn from (derived_from: existing fact ids)"}
            if not 0 < confidence <= 1:
                return {"error": "an inference carries a confidence above 0 and up to 1"}
            layer = "inference"
        made, linked, skipped = [], [], []
        if not as_of:                                          # no date given: it is being stated now, to the second
            at = _aware().isoformat(timespec="seconds")
        with self._tx():
            day = as_of or today().isoformat()
            olds = [f for f in self.facts.values() if f.get("status", "current") == "current" and (f["key"] == key or f["id"] == supersedes)]
            if any(o["text"] == text for o in olds):
                return {"unchanged": olds[0]["id"]}
            fid = self._next_id()
            probe = {"as_of": day, **({"at": at} if at else {})}
            newer = [o for o in olds if not supersedes and older(probe, o)]      # what is being saved happened before what is current
            if newer:                                          # a late arrival: kept as history, it does not replace the newer fact
                rec = {"type": "fact", "id": fid, "key": key, "text": text, "as_of": day, "refs": refs, "status": "superseded", "was": "",
                       "section": section or newer[0].get("section") or self._section(key), "valid_from": day, "valid_to": newer[0].get("as_of", day),
                       "superseded_by": newer[0]["id"], "late": True, "recorded_at": now(), **({"at": at} if at else {})}
                self._append("facts.jsonl", rec)
                self._log("fact_put", id=fid, key=key, late=True, kept_current=newer[0]["id"])
                return {"id": fid, "older_than_current": newer[0]["id"], "kept_current": newer[0]["id"],
                        "note": f'{newer[0]["id"]} happened later ({self.stamp(newer[0])}) and stays current; this one is kept as history. To replace it on purpose, pass supersedes.'}
            for o in olds:
                self._append("facts.jsonl", {**o, "status": "superseded", "valid_to": day, "superseded_by": fid, "recorded_at": now()})
            was = (olds[0]["text"][:220] + f' (to {day})') if olds else ""
            rec = {"type": "fact", "id": fid, "key": key, "text": text, "as_of": day, "refs": refs, "status": "current", "was": was,
                   "section": section or (olds[0].get("section") if olds else "") or self._section(key),
                   "valid_from": day, "valid_to": None, "recorded_at": now()}
            if at:
                rec["at"] = at
            pri = priority or (olds[0].get("priority", 0) if olds else 0)       # a pinned rule stays pinned when reworded
            if pri and pri != 2:
                rec["priority"] = pri
            if personal or any(o.get("personal") for o in olds):
                rec["personal"] = True
            if layer:
                rec["layer"] = layer
            if derived_from:
                rec.update(derived_from=derived_from, confidence=round(float(confidence), 2))
            self._append("facts.jsonl", rec)
            self._log("fact_put", id=fid, key=key, superseded=[o["id"] for o in olds])
            made = self._auto_nodes(refs)                      # the layers build themselves on every save
            linked, skipped = self._triples(text, fid, day)
        out = {"id": fid, "superseded": [o["id"] for o in olds], "about": self.about.get(fid, []), "layer": self.layer_of(self.facts[fid])}
        for k, v in (("rests_on", self.evidence.get(fid, [])), ("nodes_added", made), ("linked", linked), ("not_linked", skipped), ("near", self.near(fid))):
            if v:
                out[k] = v
        return out

    def fact_close(self, fid: str, why: str, by: str = "") -> dict:
        with self._tx():
            f = self.facts.get(fid)
            if not f or f.get("status", "current") != "current":
                return {"error": f"{fid} is not a current fact"}
            self._append("facts.jsonl", {**f, "status": "superseded", "valid_to": today().isoformat(), "superseded_by": by, "closed_why": why, "recorded_at": now()})
            self._log("fact_close", id=fid, why=why, by_fact=by)
        return {"closed": fid}

    def fact_pin(self, fid: str, priority: int) -> dict:
        """Set how early a fact comes up: 1 = standing rule (lifted when the question uses a word of its key), 2 = normal,
        3 = background."""
        if priority not in (1, 2, 3):
            return {"error": "priority is 1, 2 or 3"}
        with self._tx():
            f = self.facts.get(fid)
            if not f or f.get("status", "current") != "current":
                return {"error": f"{fid} is not a current fact"}
            rec = {**f, "recorded_at": now()}
            rec.pop("priority", None)
            if priority != 2:
                rec["priority"] = priority
            self._append("facts.jsonl", rec)
            self._log("fact_pin", id=fid, priority=priority)
        return {"id": fid, "priority": priority}

    def fact_when(self, fid: str, as_of: str, source: str) -> dict:
        """Set when a fact happened, taken from its source: as_of = an absolute moment (day, time and offset), source = where
        that time comes from (a message, a meeting's end in the calendar, a merge commit). The text, the id and the time of
        writing stay as they are. A fact that happened on another day is a new fact: fact_put with supersedes."""
        w = when(as_of)
        if not w or not w[1]:
            return {"error": "as_of is an absolute moment: YYYY-MM-DDTHH:MM[:SS][+-HH:MM] (no offset = the store's zone)"}
        source = " ".join((source or "").split())[:140]
        if not source:
            return {"error": "source = where the time comes from: a message, a meeting in the calendar, a commit, a ticket comment"}
        day, at = w
        with self._tx():
            f = self.facts.get(fid)
            if not f:
                return {"error": f"unknown fact: {fid}"}
            old = f.get("as_of", "")
            if old and not day.startswith(old):
                return {"error": f"{fid} is dated {old}, the source says {day}: a fact that happened on another day is a new fact (fact_put with supersedes)"}
            was = self.stamp(f)
            rec = {**f, "as_of": day, "at": at, "at_src": source}
            self._append("facts.jsonl", rec)
            self._log("fact_when", id=fid, at=at, was=was, source=source)
        return {"id": fid, "happened": self.stamp(rec), "was": was, "time_from": source}

    # ------------------------------------------------------ the markdown view
    def render_facts_md(self, header: str = "") -> str:
        """The facts ledger as markdown, in the exact line format kb.py parses: a view of facts.jsonl."""
        secs = list(self.onto.get("fact_sections", []))
        by = defaultdict(list)
        for f in sorted(self.facts.values(), key=lambda f: f["id"]):
            if f.get("status", "current") == "current":
                by[f.get("section") or self.onto.get("default_section", "Working agreements")].append(f)
        secs += [s for s in by if s not in secs]
        head = header.rstrip("\n") or ("---\ntitle: Current facts (machine layer)\nlang: en\nkind: facts-ledger\n---\n# Current facts")
        head = re.sub(r"(?m)^updated: .*$", f"updated: {today().isoformat()}", head)
        out = [head, "", "Line: `- FT-### [topic] fact @since <sources> ~was: replaced fact (to date)`.",
               "View of `_graph/facts.jsonl`, written by the graph layer. Change a fact with `kb_fact_put` and retire one with `kb_fact_close`.",
               "A hand edit here is not lost: on the next read a changed line becomes a new version of its fact and a new line a new fact; a deleted line comes back.",
               "Newest fact per key wins; the replaced one stays in the graph as history. Precedence: charter > ADRs and platform standards > repo docs > decisions > analysis > raw sources."]
        for s in secs:
            if by.get(s):
                out += ["", f"## {s}"] + [self.view_line(f) for f in by[s]]
        return "\n".join(out) + "\n"

    def absorb_view(self, md: str) -> dict:
        """Take in what was typed into the markdown view. A changed line becomes a new version of its fact, a new line a new
        fact (closing the current fact of the same key: newest wins). A line older than the graph's fact is left alone, and a
        line missing from the view is only reported: nothing is closed or deleted from a view."""
        lines, other = parse_view(md)
        rep = {"edited": [], "added": [], "renumbered": [], "stale_skipped": [], "missing_in_view": [], "other_lines": len(other)}
        with self._tx():
            for p in lines:
                cur = self.facts.get(p["id"])
                if cur and p["raw"] == self.view_line(cur):
                    continue                                   # untouched (also the case of a view older than the graph)
                if cur and (cur["key"], cur["text"], cur.get("was", "")) == (p["key"], p["text"], p["was"]) and (not p["section"] or p["section"] == cur.get("section")) \
                        and (p["loose"] or (cur.get("as_of"), cur.get("refs")) == (p["as_of"], p["refs"])):
                    continue                                   # same content, written another way (spacing, an older line format)
                refs = p["refs"] or (cur or {}).get("refs") or [VIEW_EDIT]
                day = (cur or {}).get("as_of", p["as_of"]) if p["loose"] and cur else p["as_of"]
                if cur and cur["key"] != p["key"]:
                    a, b = set(toks(cur["text"])), set(toks(p["text"]))
                    if len(a & b) < 0.3 * len(a | b):          # same number, unrelated fact: two writers took one id
                        rep["renumbered"].append(p["id"])
                        cur = None
                        p = {**p, "id": ""}
                if cur:
                    if cur.get("status", "current") != "current" or day < cur.get("as_of", ""):
                        rep["stale_skipped"].append(p["id"])
                        continue
                    self._append("facts.jsonl", {**cur, "key": p["key"], "text": p["text"], "as_of": day, "refs": refs, "was": p["was"] or cur.get("was", ""),
                                                 "section": p["section"] or cur.get("section", ""), "recorded_at": now(), "by": "view"})
                    rep["edited"].append(p["id"])
                else:
                    self.load()                                # facts and ids written earlier in this pass
                    same = [f for f in self.facts.values() if f.get("status", "current") == "current" and f["key"] == p["key"]]
                    if any(f.get("as_of", "") > day for f in same):
                        rep["stale_skipped"].append(p["id"] or p["key"])
                        continue
                    fid = p["id"] if p["id"] and p["id"] not in self.facts else self._next_id()
                    for o in same:
                        self._append("facts.jsonl", {**o, "status": "superseded", "valid_to": day, "superseded_by": fid, "recorded_at": now()})
                    self._append("facts.jsonl", {"type": "fact", "id": fid, "key": p["key"], "text": p["text"], "as_of": day, "refs": refs, "status": "current",
                                                 "was": p["was"], "section": p["section"] or self._section(p["key"]), "valid_from": day, "valid_to": None,
                                                 "recorded_at": now(), "by": "view"})
                    rep["added"].append(fid)
            self.load()
            shown = {p["id"] for p in lines}
            rep["missing_in_view"] = sorted(fid for fid in self._stamp().get("ids", []) if fid not in shown
                                            and self.facts.get(fid, {}).get("status", "current") == "current" and fid in self.facts)
            if other:                                          # free text typed under a section: kept beside the graph, never dropped
                (self.dir / "backup").mkdir(parents=True, exist_ok=True)
                with (self.dir / "backup" / "unparsed-lines.md.bak").open("a", encoding="utf-8") as f:
                    f.write(f"\n<!-- lines that are not fact lines, taken from the view at {now()} -->\n" + "\n".join(other) + "\n")
            if rep["edited"] or rep["added"] or rep["stale_skipped"] or other:
                self._log("absorb_view", edited=len(rep["edited"]), added=len(rep["added"]), stale=len(rep["stale_skipped"]), other=len(other))
        return rep

    def _stamp(self) -> dict:
        try:
            return json.loads((self.dir / "view.stamp").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}

    def sync_view(self, path) -> dict:
        """Bring the markdown view and the graph in step: take in hand edits first (after a backup copy), then rewrite it."""
        path, stamp = Path(path), self.dir / "view.stamp"
        old = path.read_text(encoding="utf-8") if path.exists() else ""
        rep = {}
        if old and sha(old) != self._stamp().get("sha"):
            bk = self.dir / "backup"
            bk.mkdir(parents=True, exist_ok=True)
            (bk / f"current-facts.{_now().strftime('%Y%m%d-%H%M%S')}.md.bak").write_text(old, encoding="utf-8")   # .bak: no indexer or vault reads it
            for stale in sorted(bk.glob("current-facts.2*.md.bak"))[:-20]:
                stale.unlink()
            rep = self.absorb_view(old)
        new = self.render_facts_md(header_of(old))
        if new != old:
            path.parent.mkdir(parents=True, exist_ok=True)
            self._replace(path, new)
        self.dir.mkdir(parents=True, exist_ok=True)
        ids = [f["id"] for f in self.facts.values() if f.get("status", "current") == "current"]
        if self._stamp() != {"sha": sha(new), "ids": ids}:
            stamp.write_text(json.dumps({"sha": sha(new), "ids": ids}), encoding="utf-8")
        return {**rep, "view": "rewritten" if new != old else "unchanged"}

    # ---------------------------------------------------------------- interop
    def people(self) -> list:
        """Who is who, from the graph: one record per person with the current role and what they build, design and know."""
        out, works, by_role = [], defaultdict(list), defaultdict(list)
        for a, n, b in self.derived():
            if n == "works_on":
                works[a].append(b)
            elif n == "decides_by_role":
                by_role[a].append(b)
        for n in self.nodes.values():
            if n.get("entityType") == "person":
                rel = defaultdict(list)
                for e in self.live_edges():
                    if e["from"] == n["name"]:
                        rel[e["relationType"]].append(e["to"])
                out.append({"name": n["name"], "role": (rel.get("has_role") or [""])[0], "company": (rel.get("works_for") or [""])[0],
                            "builds": rel.get("builds", []), "designs": rel.get("designs", []), "knows": rel.get("knows", []), "decides": rel.get("decides", []),
                            "decides_by_role": by_role.get(n["name"], []), "reports_to": rel.get("reports_to", []), "works_on": works.get(n["name"], [])})
        return sorted(out, key=lambda p: p["name"])

    def export_mcp_memory(self, path) -> dict:
        """Write the current, non-personal graph in the line format of the reference MCP memory server (entities, relations)."""
        lines = []
        for n in self.nodes.values():
            obs = [self.facts[x]["text"][:300] for x in self.adj[n["name"]] if x in self.facts and not self.is_personal(self.facts[x])]
            lines.append({"type": "entity", "name": n["name"], "entityType": n.get("entityType", "entity"), "observations": ([n["about"]] if n.get("about") else []) + obs[:12]})
        lines += [{"type": "relation", "from": e["from"], "to": e["to"], "relationType": e["relationType"]} for e in self.live_edges()]
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in lines) + "\n", encoding="utf-8")
        return {"written": str(path), "entities": len(self.nodes), "relations": len(self.live_edges())}

    def consolidate(self) -> dict:
        """Quiet-time upkeep: keep one line per id in each file, move earlier versions to history.jsonl, then validate."""
        moved = 0
        with self._tx():
            for name in ("nodes.jsonl", "edges.jsonl", "facts.jsonl"):
                p = self.dir / name
                if not p.exists():
                    continue
                recs, bad = [], 0
                for x in p.read_text(encoding="utf-8").splitlines():
                    if not x.strip():
                        continue
                    try:
                        r = json.loads(x)
                        self._id(r)
                        recs.append(r)
                    except (ValueError, KeyError):             # a torn line is kept in history, out of the live file
                        self._append("history.jsonl", {"type": "unreadable", "file": name, "line": x[:2000], "recorded_at": now()})
                        bad += 1
                last = {}
                for r in recs:
                    last[self._id(r)] = r
                old = [r for r in recs if last[self._id(r)] is not r]
                if not old and not bad:
                    continue
                for r in old:
                    self._append("history.jsonl", r)
                moved += len(old)
                self._replace(p, "\n".join(json.dumps(r, ensure_ascii=False) for r in last.values()) + "\n")
            self._log("consolidate", moved=moved)
        added = self.backfill()["nodes_added"]
        rep = self.check()
        return {"moved_to_history": moved, "nodes_added": added, "errors": len(rep["errors"]), "warnings": len(rep["warnings"]), **self.stats()}

    def ontology_upgrade(self, default: dict) -> dict:
        """Take what a newer default ontology adds (types, links, shapes, questions, synonyms) and leave every definition the
        live ontology already has as it is. What the live ontology learned from use is kept."""
        o, added = dict(self.onto), defaultdict(list)
        for sec, val in default.items():
            if isinstance(val, dict):
                o.setdefault(sec, {})
                for k, v in val.items():
                    if k not in o[sec]:
                        o[sec][k] = v
                        added[sec].append(k)
            elif isinstance(val, list) and sec != "changes":
                o.setdefault(sec, [])
                sig = lambda x: json.dumps({k: v for k, v in x.items() if k != "about"}, sort_keys=True) if isinstance(x, dict) else x
                have = {x.get("name") or x.get("q") or sig(x) if isinstance(x, dict) else x for x in o[sec]}
                for x in val:
                    key = (x.get("name") or x.get("q") or sig(x)) if isinstance(x, dict) else x
                    if key not in have:
                        o[sec].append(x)
                        added[sec].append(str(key)[:60])
            elif sec not in o:
                o[sec] = val
                added[sec].append(str(val)[:40])
        ver = lambda v: tuple(int(x) for x in re.findall(r"\d+", str(v))[:3])
        if not added and ver(default.get("version", "0")) <= ver(o.get("version", "0")):
            return {"unchanged": o.get("version")}
        if ver(default.get("version", "0")) > ver(o.get("version", "0")):
            o["version"] = default["version"]
        o.setdefault("changes", []).append(f'{o.get("version")} @{today().isoformat()}: merged from the plugin default: ' + "; ".join(f"{s} +{len(v)}" for s, v in added.items()))
        with self._tx():
            self._replace(self.dir / "ontology.json", json.dumps(o, ensure_ascii=False, indent=1))
            self._log("ontology_upgrade", version=o.get("version"), added={s: len(v) for s, v in added.items()})
        return {"version": o.get("version"), "added": dict(added)}

    # ------------------------------------------------------------- migration
    def migrate(self, facts_md: str, entities: list, seed: dict | None = None) -> dict:
        """One-off: entities.json -> nodes, current-facts.md -> facts (tolerant of lines the strict parser rejects), seed ->
        new entities, descriptions and relations."""
        seed = seed or {}
        with self._tx():
            for e in entities:
                if e["name"] not in self.nodes:
                    self._append("nodes.jsonl", {"type": "entity", "name": e["name"], "entityType": e.get("type", "concept"), "aliases": e.get("aliases", []),
                                                  "about": e.get("about", ""), "recorded_at": now()})
            n, loose = 0, []
            for p in parse_view(facts_md)[0]:
                if p["id"] in self.facts:
                    continue
                if p["loose"]:
                    loose.append(p["id"])
                self._append("facts.jsonl", {"type": "fact", "id": p["id"], "key": p["key"], "text": p["text"], "as_of": p["as_of"],
                                              "refs": p["refs"] or [seed.get("loose_ref", "Owner-chat")], "status": "current", "was": p["was"], "section": p["section"],
                                              "valid_from": p["as_of"], "valid_to": None, "recorded_at": now()})
                self.facts[p["id"]] = {}
                n += 1
            self.load()
            made = {"entities": 0, "described": 0, "relations": 0, "problems": []}
            for e in seed.get("entities", []):
                if not self.resolve(e["name"]):
                    r = self.entity_put(e["name"], e["entityType"], e.get("aliases", []), e.get("about", ""))
                    made["entities"] += 1 if "entity" in r else 0
                    made["problems"] += [r["error"]] if "error" in r else []
            for name, more in seed.get("aliases", []):
                e = self.resolve(name)
                if e and set(more) - set(self.nodes[e].get("aliases", [])):
                    self.entity_put(e, self.nodes[e]["entityType"], more)
            for name, about in seed.get("describe", []):
                e = self.resolve(name)
                if not e:
                    made["problems"].append(f"describe: unknown entity {name}")
                elif self.nodes[e].get("about") != about:
                    self.entity_put(e, self.nodes[e]["entityType"], (), about)
                    made["described"] += 1
            for a, rel, b, src, day, *more in seed.get("relations", []):
                r = self.link(a, rel, b, src, day, more[0] if more else "")
                made["relations"] += 1 if "relation" in r else 0
                made["problems"] += [r["error"]] if "error" in r else []
            self._log("migrate", facts=n, loose=loose, **{k: v for k, v in made.items() if k != "problems"})
        return {"facts_migrated": n, "lines_the_old_parser_rejected": loose, **made}


def report(rep: dict) -> str:
    out = [f'GRAPH CHECK · {rep["stats"]} · {len(rep["errors"])} error(s), {len(rep["warnings"])} warning(s), {len(rep.get("notes", []))} note(s)']
    out += ["ERRORS"] + ["- " + e for e in rep["errors"]] if rep["errors"] else []
    out += ["WARNINGS"] + ["- " + w for w in rep["warnings"]] if rep["warnings"] else []
    out += ["NOTES (minor)"] + ["- " + w for w in rep["notes"]] if rep.get("notes") else []
    out += ["COMPETENCY QUESTIONS"] + [f'- {"ok " if c["ok"] else "FAIL"} {c["q"]} -> {", ".join(map(str, c["answer"])) or "nothing"}' for c in rep["competency"]]
    return "\n".join(out)


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return
    g, cmd, a = Graph(sys.argv[1]), sys.argv[2], sys.argv[3:]
    at = a[a.index("--at") + 1] if "--at" in a and a.index("--at") + 1 < len(a) else ""
    a = [x for i, x in enumerate(a) if x != "--at" and (i == 0 or a[i - 1] != "--at")]
    show = lambda x: print(json.dumps(x, ensure_ascii=False))
    if cmd == "search":
        print(g.search(" ".join(x for x in a if not x.startswith("--")), history="--history" in a, at=at))
    elif cmd == "card":
        print(g.card(" ".join(x for x in a if not x.startswith("--")), "--history" in a, at))
    elif cmd == "path":
        print(g.path(a[0], a[1]))
    elif cmd == "check":
        print(report(g.check()))
    elif cmd == "people":
        print(json.dumps(g.people(), ensure_ascii=False, indent=1))
    elif cmd == "changes":
        print("\n".join(g.changes(int(a[0]) if a else 7)) or "no governed write in that period")
    elif cmd == "fact":                                        # fact <key> <text> <ref,ref> [as_of]
        show(g.fact_put(a[0], a[1], a[2].split(","), a[3] if len(a) > 3 else ""))
    elif cmd == "close":                                       # close <id> <why> [by]
        show(g.fact_close(a[0], a[1], a[2] if len(a) > 2 else ""))
    elif cmd == "pin":                                         # pin <id> <1|2|3>
        show(g.fact_pin(a[0], int(a[1])))
    elif cmd == "link":                                        # link <from> <relation> <to> [ref] [as_of] [note]
        show(g.link(a[0], a[1], a[2], a[3] if len(a) > 3 else "", a[4] if len(a) > 4 else "", a[5] if len(a) > 5 else ""))
    elif cmd == "unlink":                                      # unlink <from> <relation> <to> [why]
        show(g.unlink(a[0], a[1], a[2], "", a[3] if len(a) > 3 else ""))
    elif cmd == "entity":                                      # entity <name> <type> [about]
        show(g.entity_put(a[0], a[1], (), a[2] if len(a) > 2 else ""))
    elif cmd == "stats":
        show(g.stats())
    elif cmd == "order":                                       # order <FT-a> <FT-b>
        show(g.order(a[0], a[1]))
    elif cmd == "when":                                        # when <FT-id> <moment> <where the time comes from>
        show(g.fact_when(a[0], a[1], a[2] if len(a) > 2 else ""))
    elif cmd == "layers":
        print(json.dumps(g.layers(), ensure_ascii=False, indent=1))
    elif cmd == "backfill":
        show(g.backfill())
    elif cmd == "bench":
        show(g.bench())
    elif cmd == "infer":                                       # infer <key> <text> <FT-1,FT-2> <confidence> [ref]
        show(g.fact_put(a[0], a[1], [a[4] if len(a) > 4 else "inference"], derived_from=a[2].split(","), confidence=float(a[3])))
    elif cmd in ("sync", "render"):                            # both take in hand edits first; a view is never blindly overwritten
        show(g.sync_view(a[0]))
    elif cmd == "export":
        show(g.export_mcp_memory(a[0]))
    elif cmd == "consolidate":
        show(g.consolidate())
    elif cmd == "upgrade-ontology":
        import house
        show(g.ontology_upgrade(house.fill_json(json.loads(Path(a[0]).read_text(encoding="utf-8")))))
    elif cmd == "migrate":
        seed = json.loads(Path(a[2]).read_text(encoding="utf-8")) if len(a) > 2 else None
        print(json.dumps(g.migrate(Path(a[0]).read_text(encoding="utf-8"), json.loads(Path(a[1]).read_text(encoding="utf-8")), seed), ensure_ascii=False, indent=1))
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
