"""comms_lint.py - checks team-facing text against the UK business English house style (corporate-exec-comms).

It does not simplify language. It flags what weakens an executive message written in UK business English:
US spellings and date order, a weekday that does not match its date, missing bottom line, actions without owner or date, ambiguous words ("table"),
clichés that cost credibility, very long sentences, and format rules for recaps, decision papers and escalations.

    python3 comms_lint.py [--kind recap|decision|escalation|status|email|message|deck|article] < text.txt
    kb_comms_check(text, kind) -> {"score": 0-100, "findings": [{level, rule, where, fix}]}
"""
from __future__ import annotations

import datetime as _dt
import json
import re
import sys

import house

# --- US -> UK spellings that appear in business and data writing (words, not code identifiers)
US_UK = {
    "behavior": "behaviour", "behaviors": "behaviours", "color": "colour", "colors": "colours", "favor": "favour",
    "favorable": "favourable", "favorite": "favourite", "honor": "honour", "labor": "labour", "neighbor": "neighbour",
    "rumor": "rumour", "humor": "humour", "endeavor": "endeavour", "center": "centre", "centers": "centres",
    "centered": "centred", "meter": "metre", "liter": "litre", "fiber": "fibre", "theater": "theatre",
    "catalog": "catalogue", "catalogs": "catalogues", "analog": "analogue", "defense": "defence", "offense": "offence",
    "license fee": "licence fee", "gray": "grey", "aluminum": "aluminium", "modeling": "modelling", "modeled": "modelled",
    "labeling": "labelling", "labeled": "labelled", "traveled": "travelled", "traveling": "travelling",
    "canceled": "cancelled", "canceling": "cancelling", "fueled": "fuelled", "signaled": "signalled",
    "enrollment": "enrolment", "fulfill": "fulfil", "fulfillment": "fulfilment", "skillful": "skilful",
    "installment": "instalment", "judgment": "judgement", "acknowledgment": "acknowledgement", "aging": "ageing",
    "toward": "towards", "afterward": "afterwards", "gotten": "got", "check (payment)": "cheque",
    "program management": "programme management", "programs of work": "programmes of work", "work program": "work programme",
    "analyze": "analyse", "analyzed": "analysed", "analyzing": "analysing", "paralyze": "paralyse", "catalyze": "catalyse",
    "practicing": "practising", "skeptical": "sceptical", "jewelry": "jewellery", "tire": "tyre", "plow": "plough",
}
# -ize -> -ise, except words where -ize is not a suffix
IZE = re.compile(r"\b([A-Za-z]{3,}?)iz(e|es|ed|ing|ation|ations|er|ers)\b")
IZE_KEEP = {"size", "sizes", "sized", "sizing", "seize", "seized", "seizes", "seizing", "prize", "prizes", "capsize",
            "citizen", "citizens", "maize", "baize", "downsize", "downsized", "resize", "resized", "resizing", "oversize",
            "oversized", "upsize", "rightsize", "rightsized", "rightsizing", "bizarre", "wizard", "wizards", "blizzard"}

CLICHES = {
    "leverage": "use, build on, draw on", "leveraging": "using, building on", "synergy": "say what is gained",
    "synergies": "say what is gained", "going forward": "from now on, in future (or drop it)", "circle back": "come back to, revisit",
    "touch base": "speak, catch up", "reach out": "contact, get in touch with, write to", "reached out": "contacted, wrote to",
    "low-hanging fruit": "quick wins (name them)", "move the needle": "make a measurable difference",
    "boil the ocean": "try to do everything at once", "best-in-class": "say what the benchmark is", "paradigm shift": "say what changes",
    "at the end of the day": "drop it", "asap": "by <day and date>", "kudos": "thanks, well done", "awesome": "excellent, very good",
    "deep dive": "detailed review (fine in moderation)", "bandwidth": "time, capacity", "ping me": "let me know, message me",
    "per our conversation": "further to our conversation", "as per": "as set out in, in line with", "please advise": "please let me know",
    "do the needful": "please action this", "revert back": "reply, come back to you", "kindly do the needful": "please action this",
}
AMBIGUOUS = {"table": "UK readers hear 'table' as 'discuss now', US readers as 'postpone': write 'discuss' or 'postpone'",
             "biweekly": "say 'fortnightly' or 'twice a week'", "bi-weekly": "say 'fortnightly' or 'twice a week'",
             "bimonthly": "say 'every two months' or 'twice a month'", "quite good": "British understatement reads as 'disappointing': say what you mean"}
# "table" is ambiguous only as a verb; a database table or a table of figures is fine
AMBIG_RE = {"table": r"\b(?:to table|table (?:it|this|that|these|those|the (?:item|issue|motion|proposal|discussion|decision|point))|tabled|tabling)\b"}
MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"
MON3 = "Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec"
NEG_CONTRACTIONS = re.compile(r"\b(can't|won't|don't|doesn't|didn't|isn't|aren't|wasn't|weren't|shouldn't|wouldn't|couldn't|haven't|hasn't|hadn't|mustn't)\b", re.I)
BLUF_WORDS = re.compile(r"\b(recommend|recommendation|propose|proposal|decisions?|decide|agreed|landed|outcome|we will|we'll|i will|i'll|please|could you|would you|can you|"
                        r"need|ask|request|approve|approval|sign off|confirm|by (mon|tue|wed|thu|fri|sat|sun)|by \d{1,2} |"
                        r"red|amber|green|on track|at risk|off track|blocked|landed|summary|bottom line)\b", re.I)
FORMAL_KINDS = {"decision", "escalation", "status", "deck", "article", "paper", "memo"}
WEEKDAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")


def _snip(t: str, i: int, j: int) -> str:
    a, b = max(0, i - 30), min(len(t), j + 30)
    return ("…" if a else "") + t[a:b].replace("\n", " ") + ("…" if b < len(t) else "")


def check(text: str, kind: str = "message", today: _dt.date | None = None) -> dict:
    kind = (kind or "message").lower()
    today = today or _dt.date.today()
    out: list[dict] = []
    add = lambda level, rule, where, fix: out.append({"level": level, "rule": rule, "where": where, "fix": fix})
    low = text.lower()
    prose = re.sub(r"`[^`]*`|https?://\S+|\b[A-Z]{2,}-\d+\b", " ", text)            # leave code, links and ticket keys alone
    # spelling
    for m in re.finditer(r"\b(?:decides?:\s*(?:the\s+)?(?:engineering\s+)?team|(?:the|engineering)\s+team\s+(?:decides|will decide)|proposed to the (?:engineering )?team|we (?:will )?decide\b|asked of the (?:engineering )?team)", text, re.I):
        add("warn", "decider", _snip(text, m.start(), m.end()), f"the {house.get('owner.role')} gives the go or no-go on a design: say so; the team comments, then builds")
    def proper(m) -> bool:      # part of a product or proper name: "AWS Organizations", "Unity Catalog", "Organization Science"
        w = m.group(0)
        prev = re.search(r"([A-Za-z]+)\W*$", prose[:m.start()])
        nxt = re.match(r"\W*([A-Za-z]+)", prose[m.end():])
        return w[:1].isupper() and ((prev and prev.group(1)[:1].isupper() and not re.search(r"[.!?:]\s*$", prose[:m.start()]))
                                    or (nxt and nxt.group(1)[:1].isupper()))
    # a Databricks / Unity Catalog object keeps the product's spelling: "the bronze catalog", "catalog bronze_live"
    tech = lambda m: m.group(0).lower().startswith("catalog") and re.search(
        r"(bronze|silver|gold|tier|unity|metastore|schema|databricks)", prose[max(0, m.start() - 30): m.end() + 30], re.I)
    for us, uk in US_UK.items():
        for m in re.finditer(r"\b" + re.escape(us) + r"\b", prose, re.I):
            if not proper(m) and not tech(m):
                add("warn", "uk-spelling", _snip(prose, m.start(), m.end()), f"{m.group(0)} -> {uk}")
    for m in IZE.finditer(prose):
        w = m.group(0)
        if w.lower() in IZE_KEEP or w.isupper() or proper(m):
            continue
        add("warn", "uk-spelling", _snip(prose, m.start(), m.end()), f"{w} -> {m.group(1)}is{m.group(2)}")
    # dates and times
    for m in re.finditer(rf"\b({MONTHS}|{MON3})\.? (\d{{1,2}})(st|nd|rd|th)?\b(,? \d{{4}})?", prose):
        add("warn", "uk-date", _snip(prose, m.start(), m.end()), f"write day before month: {m.group(2)} {m.group(1)}{m.group(4) or ''}")
    for m in re.finditer(rf"\b(\d{{1,2}})(st|nd|rd|th) ({MONTHS}|{MON3})\b", prose):
        add("info", "uk-date", _snip(prose, m.start(), m.end()), f"no ordinals: {m.group(1)} {m.group(3)}")
    for m in re.finditer(r"(?<![\d/])(\d{1,2})/(\d{1,2})/(\d{2,4})\b", prose):
        add("warn", "uk-date", _snip(prose, m.start(), m.end()), "numeric dates are read differently in the UK and US: write 17 October 2025")
    # a weekday must match its date, full or short ("Friday 18 December", "Fri 18 Dec"); no year -> the occurrence nearest to today
    wd_re = "|".join(WEEKDAYS) + r"|Mon|Tues?|Wed|Thu(?:rs?)?|Fri|Sat|Sun"
    for m in re.finditer(rf"\b({wd_re})\.?,? (\d{{1,2}}) ({MONTHS}|{MON3})\.?(?:,? (\d{{4}}))?\b", prose):
        wd, day, mon, yr = m.group(1), int(m.group(2)), m.group(3), m.group(4)
        want = next(i for i, w in enumerate(WEEKDAYS) if w.lower().startswith(wd.lower()[:3]))
        mi = next(i for i, x in enumerate(MONTHS.split("|"), 1) if x.lower().startswith(mon.lower()[:3]))
        cands = []
        for y in ([int(yr)] if yr else [today.year - 1, today.year, today.year + 1]):
            try:
                cands.append(_dt.date(y, mi, day))
            except ValueError:
                pass
        if not cands:
            add("error", "date", _snip(prose, m.start(), m.end()), f"{day} {mon} does not exist")
            continue
        d = min(cands, key=lambda c: abs((c - today).days))
        if d.weekday() != want:
            add("error", "weekday", _snip(prose, m.start(), m.end()), f"{day} {mon} {d.year} is a {WEEKDAYS[d.weekday()]}: fix the weekday or the date")
    for m in re.finditer(r"\b(\d{1,2})(:\d{2})?\s?(AM|PM|a\.m\.|p\.m\.)", prose):
        add("info", "uk-time", _snip(prose, m.start(), m.end()), f"{m.group(1)}{m.group(2) or ''}{'am' if m.group(3)[0] in 'Aa' else 'pm'} (and name the time zone for mixed audiences)")
    for m in re.finditer(r"(?<![A-Za-z&])ET(?![A-Za-z])", prose):        # "ET" does not say whether summer time applies
        add("warn", "time-zone", _snip(prose, m.start(), m.end()), 'write "EST" or "EDT", never "ET"')
    if re.search(r"\b(EST|EDT|PST|PDT|CST|CDT)\b", prose) and not re.search(r"\b(UK time|GMT|BST|CET|UTC)\b", prose):
        add("info", "time-zone", "US time zone only", "add UK time (GMT) or UTC next to US time zones for a mixed audience")
    # words
    for w, fix in CLICHES.items():
        for m in re.finditer(r"\b" + re.escape(w) + r"\b", low):
            add("warn" if kind in FORMAL_KINDS else "info", "cliche", _snip(text, m.start(), m.end()), fix)
    for w, fix in AMBIGUOUS.items():
        for m in re.finditer(AMBIG_RE.get(w, r"\b" + re.escape(w) + r"\b"), low):
            add("warn", "ambiguous", _snip(text, m.start(), m.end()), fix)
    for m in re.finditer(r"\s&\s", prose):
        add("info", "ampersand", _snip(prose, m.start(), m.end()), "write 'and' in prose")
    if kind in FORMAL_KINDS:
        for m in NEG_CONTRACTIONS.finditer(prose):
            add("info", "contraction", _snip(prose, m.start(), m.end()), "spell out negatives in formal papers (cannot, will not)")
    if text.count("!") > 1:
        add("info", "exclamation", f"{text.count('!')} exclamation marks", "one at most, and only in warm thanks")
    # sentences
    body = re.sub(r"^\s*[-*•]\s+", "", prose, flags=re.M)
    for s in re.split(r"(?<=[.!?])\s+|\n", body):
        n = len(re.findall(r"[A-Za-zÀ-ÿ0-9'’-]+", s))
        if n > 38:
            add("warn", "long-sentence", s.strip()[:90] + "…", f"{n} words: split it, or move detail into a list")
    # bottom line first
    head = re.sub(r"^(hi|hello|dear|good (morning|afternoon))[^\n]*\n", "", text.strip(), flags=re.I)[:320]
    if kind in {"email", "message", "decision", "escalation", "status", "recap", "memo", "paper"} and not BLUF_WORDS.search(head):
        add("warn", "bottom-line", head[:80] + "…", "open with the answer, decision or ask (BLUF), then the reasons")
    # actions need owner + date
    for m in re.finditer(r"(?m)^\s*[-*•]?\s*([A-Z][a-zA-Z]+(?: [A-Z][a-zA-Z]+)?):\s+(.+)$", text):
        who, what = m.group(1), m.group(2)
        if who.upper() == who or who.lower() in {"note", "notes", "source", "sources", "subject", "re", "cc", "to", "from", "date", "why", "ask", "issue", "impact"}:
            continue
        if not re.search(rf"\bby\b|\b\d{{1,2}} ({MONTHS}|{MON3})\b|\b(today|tomorrow|eod|end of (day|week)|this week|next week|monday|tuesday|wednesday|thursday|friday)\b|\d{{1,2}}/\d{{1,2}}", what, re.I):
            add("info", "action-date", f"{who}: {what[:60]}", "give every action a date: 'by <Weekday> <day> <Month>'")
    # format rules per kind
    if kind == "message":
        first = text.strip().split("\n", 1)[0].strip()
        if not re.match(r"^\[[^\]]+\]\s+[-\u2013\u2014]\s+Action required\b", first, re.I):
            add("warn", "teams-header", first[:60], "open with the house header: [Topic] - Action required")
    if kind == "recap":
        if not re.match(r"\s*\[[^\]]+\]", text):
            add("warn", "recap-title", text.strip()[:60], "start with a bracketed title: [Design Review Recap, 16 October]")
        for sec in ("DECISIONS", "ACTIONS"):
            if sec not in text and not (sec == "DECISIONS" and "WHERE WE LANDED" in text) and not (sec == "ACTIONS" and "NEXT STEPS" in text):
                add("warn", "recap-sections", sec, f"add a {sec} section (decisions apart from actions)")
    if kind in {"decision", "paper"}:
        if not re.search(r"\bfor (decision|approval|discussion|noting|information)\b", low):
            add("warn", "paper-purpose", "purpose line", "state the purpose up top: For decision / For discussion / For noting")
        if "recommend" not in low:
            add("warn", "paper-recommendation", "recommendation", "give a recommendation the reader can accept or reject")
        if not re.search(r"(decision|approval|reply) (needed|required) by|by (mon|tue|wed|thu|fri)", low):
            add("warn", "paper-deadline", "deadline", "say by when the decision is needed and what happens if it slips")
    if kind == "escalation":
        for need, fix in (("impact", "say the impact (cost, date, risk)"), ("tried", "say what has been tried"),
                          ("by ", "give the date by which help is needed")):
            if need not in low:
                add("warn", "escalation", need, fix)
    if kind == "status" and not re.search(r"\b(red|amber|green)\b", low):
        add("warn", "status-rag", "RAG", "rate each area Red / Amber / Green against written criteria, then overall")
    lv = {"error": 12, "warn": 5, "info": 1}
    score = max(0, 100 - sum(lv[f["level"]] for f in out))
    return {"kind": kind, "score": score, "findings": out}


if __name__ == "__main__":
    k = "message"
    if "--kind" in sys.argv:
        k = sys.argv[sys.argv.index("--kind") + 1]
    print(json.dumps(check(sys.stdin.read(), k), indent=1, ensure_ascii=False))
