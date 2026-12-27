#!/usr/bin/env python3
"""Merge the day's facts into data.json for build_panel.py.

    python3 make_data.py --as-of YYYY-MM-DD --updated "17 Oct 08:00" --jira mine.json [--jira-all all.json] [--calendar cal.json]
                         [--prev prev_data.json] [--board board_dump.json] [--notes notes.json] --out data.json

--jira      : a tracker search saved to a file: the owner's open issues (summary, status, duedate, issuetype)
--jira-all  : same, for every open card of the initiative, with assignee (optional: refreshes owners and progress). Epics may be
              in the file: they name the source each card belongs to.
--jira-done : same, for the cards of the initiative the tracker shows as done, resolved in the last days: a card named there
              leaves the open cards and counts as done for its source. A card is closed only when the tracker says so, never
              because it is missing from another result.
--jira-mine-done : same (with resolutiondate), for the owner's own closed issues: what is already completed. Each closed card is
              one of: delivered (the default for a key not named), before (closed before the plan) or reorg (closed without a
              deliverable: merged, replaced, out of scope). The kinds and a short note per key are carried in
              data["completed"] ("kind", "note") and set through the notes.
--calendar  : a calendar search saved to a file (links and passcodes are never copied)
--prev      : yesterday's data.json (carries hours, people, milestones, pending lines; gives "what changed")
--board     : a card dump (first run only: seeds hours, planned windows and epics)
--notes     : hand-written facts of the day: waiting_on_me, waiting_on_others, changes, stale, people, milestones, me, epics,
              cards_new, sections (long texts, the shape build_panel.long_html reads), meetings_new (recaps), readings_new
              (dated evidence per person), stances (today's stance per person, only where the evidence moved it), completed,
              log, mirror, artifacts_reg

The full schema is in README.md, beside this file."""
import argparse
import json
from datetime import datetime, timezone

from common import NOBODY, dm, epics_in, house, is_epic, is_prog, issues_of, person_key, person_name, step_of, steps

CARRIED = "notes of the day"


def local_day(iso):
    """The day of a tracker timestamp in the time zone of the house profile (a tracker answers in its own zone)."""
    iso = (iso or "").strip()
    if len(iso) > 5 and iso[-5] in "+-" and iso[-3] != ":":   # -0500 -> -05:00
        iso = iso[:-2] + ":" + iso[-2:]
    try:
        t = datetime.fromisoformat(iso.replace("Z", "+00:00"))
        try:
            from zoneinfo import ZoneInfo
            zone = ZoneInfo(house.get("clock.timezone", "UTC"))
        except Exception:                                      # no time zone database on this machine
            zone = timezone.utc
        return t.astimezone(zone).date().isoformat() if t.tzinfo else t.date().isoformat()
    except ValueError:
        return iso[:10]


def design_of(card):
    """Which design a card belongs to: "a" (source to conformed), "b" (published products) or "" (a build card).
    A card may say it ("design"); if not, a card in the first step belongs to Design A unless its title names Design B."""
    if card.get("design"):
        return str(card["design"]).lower()
    if step_of(card.get("st")) != 0:
        return ""
    return "b" if "design b" in (card.get("t") or "").lower() else "a"


def read(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def main():
    ap = argparse.ArgumentParser()
    for a in ("as-of", "updated", "jira", "jira-all", "jira-done", "jira-mine-done", "calendar", "prev", "board", "notes", "out"):
        ap.add_argument("--" + a)
    A = ap.parse_args()
    tracker = house.get("tracker.system", "tracker")
    prev = read(A.prev) if A.prev else {}
    notes = read(A.notes) if A.notes else {}
    all_open = issues_of(A.jira_all) if A.jira_all else []
    # epic -> source, in the order of the house profile
    found = {**prev.get("epics", {}), **epics_in(all_open), **notes.get("epics", {})}
    rank = {n: i for i, n in enumerate(house.source_names())}
    epics = dict(sorted(found.items(), key=lambda kv: rank.get(kv[1], 99)))

    cards = dict(prev.get("cards", {}))
    if A.board:
        for c in read(A.board)["cards"]:
            cards[c["k"]] = {"hours": c.get("h"), "start": c.get("start"), "end": c.get("end"), "ep": c.get("ep"), "st": c.get("st"), "owner": c.get("owner") or "", "t": c.get("t", "")}
    stale = list(notes.get("stale", []))
    for k, c in (notes.get("cards_new") or {}).items():       # a card opened since the last run (the tracker first, then here):
        cards.setdefault(k, c)                                 # {key: {hours, start, end, ep, st, owner, t}}
    closed = []                                                # cards the tracker shows as done since the last run
    if A.jira_done:
        sd = dict(notes.get("source_done") or prev.get("source_done") or {})
        for i in issues_of(A.jira_done):
            c = cards.pop(i["key"], None)
            if c is None:
                continue
            closed.append((i["key"], c.get("t") or i["fields"].get("summary", "")))
            if epics.get(c.get("ep")):
                sd[epics[c["ep"]]] = sd.get(epics[c["ep"]], 0) + 1
        if closed:
            notes["source_done"] = sd
    issues = []
    if A.jira:
        for i in issues_of(A.jira):
            f = i["fields"]
            c = cards.get(i["key"], {})
            issues.append({"key": i["key"], "summary": f["summary"], "status": "prog" if is_prog(i) else "todo", "due": f.get("duedate"),
                           "type": "epic" if is_epic(i) else "task", "hours": c.get("hours"), "start": c.get("start"), "end": c.get("end"), "board": i["key"] in cards})
    else:
        issues, stale = prev.get("issues", []), stale + [tracker]
    status_all = {i["key"]: i["status"] for i in issues}
    for i in all_open:
        status_all[i["key"]] = "prog" if is_prog(i) else "todo"
        if i["key"] in cards:
            cards[i["key"]]["owner"] = person_key((i["fields"].get("assignee") or {}).get("displayName"))
    by = {}
    for c in cards.values():
        n = person_name(c.get("owner") or "")
        by.setdefault(n, [0, 0])
        by[n][0] += 1
        by[n][1] += c.get("hours") or 0
    by = {k: [v[0], round(v[1])] for k, v in sorted(by.items(), key=lambda kv: (kv[0] == NOBODY, -kv[1][0]))}
    initiative = {"cards": len(cards), "hours": round(sum(c.get("hours") or 0 for c in cards.values())), "by_owner": by,
                  "in_progress": sum(1 for k in cards if status_all.get(k) == "prog"), "done": prev.get("initiative", {}).get("done", 0) + len(closed)} if cards else prev.get("initiative", {})
    source_done = notes.get("source_done") or prev.get("source_done") or {}
    sp = []
    for ep, name in epics.items():
        mine = {k: c for k, c in cards.items() if c.get("ep") == ep}
        done = source_done.get(name, 0)
        if not mine and not done:
            continue
        doing = [k for k in mine if status_all.get(k) == "prog"]
        known = [step_of(mine[k].get("st")) for k in doing] or [step_of(c.get("st")) for c in mine.values()]
        known = [n for n in known if n is not None]
        owners = sorted({person_name(c.get("owner") or "") for c in mine.values()} - {NOBODY})
        sp.append({"id": ep, "name": name, "total": len(mine) + done, "doing": len(doing), "done": done, "step": min(known) if known else (0 if mine else len(steps()) - 1),
                   "sub": "owners: " + (", ".join(owners) or "nobody yet"), "rag": "g" if doing or done else "a"})
    agenda = prev.get("agenda", [])
    if A.calendar:
        agenda = []
        for e in read(A.calendar):
            if not e.get("subject") or e.get("isCancelled") or e.get("calendarOwnerResponse") == "declined":
                continue
            s, en = e["start"]["dateTime"], e["end"]["dateTime"]
            agenda.append({"date": s[:10], "start": s[11:16], "end": en[11:16], "title": " ".join(e["subject"].split())})   # subject only: never the body, link or passcode
    else:
        stale.append("calendar")
    changes = list(notes.get("changes", [])) + [f"Done in {tracker}: {k} · {t[:70]}" for k, t in closed][:6]
    if prev.get("issues"):
        old = {i["key"]: i for i in prev["issues"]}
        new = {i["key"]: i for i in issues}
        shut = {k for k, _ in closed}
        date = lambda x: dm(x) if x else "no date"
        changes += [f"New for you: {k} · {new[k]['summary'][:70]}" for k in new if k not in old][:6]
        changes += [f"Left your list (done or handed on): {k} · {old[k]['summary'][:60]}" for k in old if k not in new and k not in shut][:6]
        changes += [f"{k}: now in progress" for k in new if k in old and new[k]["status"] == "prog" != old[k]["status"]][:6]
        changes += [f"{k}: due date moved from {date(old[k].get('due'))} to {date(new[k].get('due'))}" for k in new if k in old and new[k].get("due") != old[k].get("due")][:6]
    same_day = prev.get("as_of") == A.as_of          # a second run on the same day keeps the day's recap and adds only what is new since
    if same_day and not notes.get("changes"):
        changes = list(prev.get("changes", [])) + [c for c in changes if c not in prev.get("changes", [])]
    keep = lambda key, default: notes.get(key, prev.get(key, default))
    data = {"as_of": A.as_of, "updated": A.updated or "", "tz": house.get("clock.timezone", "UTC"),
            "sources": [s for s, on in ((tracker, A.jira), ("calendar", A.calendar), ("card plan", cards), (CARRIED, A.notes or (same_day and CARRIED in prev.get("sources", [])))) if on],
            "stale": stale, "me": keep("me", {"hours_per_week": house.get("panel.hours_per_week", 40), "time_off": [], "holidays": []}), "issues": issues, "epics": epics, "cards": cards,
            "initiative": initiative, "sources_progress": sp, "steps": steps(),
            "source_done": source_done, "waiting_on_me": keep("waiting_on_me", []), "waiting_on_others": keep("waiting_on_others", []), "agenda": agenda,
            "milestones": keep("milestones", []), "people": keep("people", []), "changes": changes}
    for k in ("themes", "takeaways"):                            # optional: how the owner groups cards, and a written line under a figure
        if keep(k, None):
            data[k] = keep(k, None)
    # what is already completed: the owner's closed cards by kind, the designs approved, and what was delivered outside the tracker
    comp = json.loads(json.dumps(prev.get("completed", {})))
    for k, v in (notes.get("completed") or {}).items():
        comp[k] = {**comp.get(k, {}), **v} if isinstance(v, dict) and isinstance(comp.get(k), dict) else v
    if A.jira_mine_done:
        kind, note = comp.get("kind", {}), comp.get("note", {})
        comp["cards"] = sorted(({"key": i["key"], "summary": i["fields"]["summary"], "date": local_day(i["fields"].get("resolutiondate")),
                                 "kind": kind.get(i["key"], "delivered"), "note": note.get(i["key"], "")} for i in issues_of(A.jira_mine_done)),
                               key=lambda c: (c["date"], int(c["key"].split("-")[1])), reverse=True)
    if cards and epics:
        clear = lambda which: sum(1 for ep in epics if not any(c.get("ep") == ep and design_of(c) == which for c in cards.values()))
        comp["design_a"], comp["design_b"] = [clear("a"), len(epics)], [clear("b"), len(epics)]
    if comp:
        data["completed"] = comp
    # long text sections: yesterday's are carried over; a section in the notes replaces the one with the same id.
    sections = {x["id"]: x for x in prev.get("sections", [])}
    for x in notes.get("sections", []):
        sections[x["id"]] = x
    data["sections"] = list(sections.values())
    # meetings: the newest recaps on top, the last six kept
    rs = {(r["date"], r["title"]): r for r in prev.get("meetings", []) + notes.get("meetings_new", [])}
    data["meetings"] = sorted(rs.values(), key=lambda r: r["date"], reverse=True)[:6]
    # people: nothing is fixed. Each day's evidence is appended to the person's log (notes: "readings_new"), and today's stance
    # is rewritten only where the notes say so (notes: "stances": {name: {stance, confidence, moved, care, pending, ...}}).
    pr = json.loads(json.dumps(prev.get("people_reading", {})))
    byname = {q["name"].split(" (")[0].split()[0].lower(): q for q in pr.get("people", [])}
    for x in notes.get("readings_new", []):
        q = byname.get(x["name"].split()[0].lower())
        if q is None:
            q = {"name": x["name"], "role": x.get("role", ""), "log": []}
            pr.setdefault("people", []).append(q)
            byname[x["name"].split()[0].lower()] = q
        entry = {k: x[k] for k in ("date", "where", "fact", "tone", "reading") if k in x}
        if entry not in q.setdefault("log", []):
            q["log"].append(entry)
        q["log"] = sorted(q["log"], key=lambda e: e["date"])     # never cut: the page shows the newest twelve
    for name, up in notes.get("stances", {}).items():
        q = byname.get(name.split()[0].lower())
        if q:
            q.update(up)
    if pr:
        pr["as_of"] = A.as_of if notes.get("readings_new") or notes.get("stances") else pr.get("as_of", A.as_of)
        data["people_reading"] = pr
    import mirror  # noqa: E402  the mirror: the complete log of acts (never cut) and its written parts
    data["log"], data["mirror"] = mirror.merge(prev, notes)
    areg = {x["id"]: x for x in prev.get("artifacts_reg", [])}   # state of each artifact: [{id, title, slug, state, why, since}]
    for x in notes.get("artifacts_reg", []):
        areg[x["id"]] = {**areg.get(x["id"], {}), **x}
    if areg:
        data["artifacts_reg"] = list(areg.values())
    data["days"] = prev.get("days", [])                          # the day-by-day history travels with the data
    with open(A.out, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print(f"data: {len(issues)} issues, {len(cards)} cards, {len(agenda)} events, {len(changes)} changes, stale={stale}")


if __name__ == "__main__":
    main()
