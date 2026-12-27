#!/usr/bin/env python3
"""One command for the tracking pages (the personal panel every working day, the project manager's page on its weekday): one
read of the tracker and the calendar feeds them, only what changed is written, and the run ends by checking that the pages
and the tracker agree. It obeys the register of artifacts (guard.py): a page that is not live is written only with
--asked <id>, which stands for an explicit request.

    python3 refresh.py --dir <day folder> --as-of YYYY-MM-DD --updated "17 Oct 08:00" [--state preview|draft|confirmed|sent] [--asked weekly,board]

The day folder holds what was read once:
    mine.json       the owner's open issues             all.json        every open card of the initiative, with assignee
    done.json       cards closed in the last days       mine_done.json  the owner's closed issues, with resolutiondate
    cal.json        the calendar of the next 8 days
    panel_prev.json / weekly_prev.json / board_status_prev.json   the three data files as they were last published
    mirror.json     the mirror's own copy, if there is one: it is used when panel_prev.json has lost the log
and, only where a fact changed (each is optional, and a page without one keeps its text):
    notes.json          the panel's notes of the day: only the blocks that changed (make_data.py says which keys)
    weekly_patch.json   keys of the weekly page's data to replace    new_report.json   this week's report block
    board_news.json     the latest news for the board's decisions list: [["label", "text"], ...]
It writes out/panel/{index.html,data.json,mirror.json} and, when allowed, out/weekly/{index.html,data.json} and
out/board/status.json. Publish only the files that changed. Exit 0 = no drift, 1 = drift (the last line says what)."""
import argparse
import os
import subprocess
import sys

import guard
from common import D, HERE, MO, SERVER, WD, dump, house, is_card, is_prog, issues_of, load, person_name, steps


def run(*cmd):
    r = subprocess.run([sys.executable, *cmd], capture_output=True, text=True, encoding="utf-8", env={**os.environ, "SOPA_SERVER": SERVER, "PYTHONIOENCODING": "utf-8"})
    if r.returncode:
        sys.exit(f"{os.path.basename(cmd[0])} failed:\n{r.stderr[-900:]}")
    return r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--as-of", required=True)
    ap.add_argument("--updated", default="")
    ap.add_argument("--state", choices=["preview", "draft", "confirmed", "sent"])
    ap.add_argument("--asked", default="")
    A = ap.parse_args()
    f = lambda n: os.path.join(A.dir, n)
    out = f("out")
    tracker = house.get("tracker.system", "tracker")
    asked = set(A.asked.split(","))
    prev = load(f("panel_prev.json"), {})
    bak = load(f("mirror.json"))
    if bak and not prev.get("log"):                          # the page was saved without the mirror: put it back from its own file
        prev.update({k: bak[k] for k in ("log", "mirror", "artifacts_reg") if bak.get(k)})
        dump(prev, f("panel_prev.json"))
        print("mirror: restored from mirror.json")
    can = {k: guard.may(k, k in asked, A.as_of, prev) for k in ("panel", "weekly", "board")}
    for sub in ["panel"] + [k for k in ("weekly", "board") if can[k][0]]:
        os.makedirs(os.path.join(out, sub), exist_ok=True)
    cards_open = [i for i in issues_of(f("all.json")) if is_card(i)]
    done_now = issues_of(f("done.json"))
    inprog = sorted(i["key"] for i in cards_open if is_prog(i))

    # 1. the panel
    pdata, wdata = os.path.join(out, "panel", "data.json"), os.path.join(out, "weekly", "data.json")
    cmd = [os.path.join(HERE, "make_data.py"), "--as-of", A.as_of, "--updated", A.updated, "--out", pdata]
    for flag, name in (("--jira", "mine.json"), ("--jira-all", "all.json"), ("--prev", "panel_prev.json"), ("--jira-done", "done.json"), ("--jira-mine-done", "mine_done.json"), ("--calendar", "cal.json"), ("--notes", "notes.json")):
        if os.path.exists(f(name)):
            cmd += [flag, f(name)]
    print("panel :", run(*cmd), "|", run(os.path.join(HERE, "build_panel.py"), pdata, os.path.join(out, "panel", "index.html")))
    if not can["panel"][0]:
        print(f"panel : built, but its state is {can['panel'][1]}: do not publish it unless the owner asked (--asked panel)")
    p = load(pdata, {})
    if p.get("log"):                                         # the mirror also travels in a file of its own, saved with the page
        dump({k: p.get(k) for k in ("as_of", "log", "mirror", "artifacts_reg")}, os.path.join(out, "panel", "mirror.json"))

    # 2. the project manager's page
    w = load(f("weekly_prev.json")) if can["weekly"][0] else None
    if not can["weekly"][0] and os.path.exists(f("weekly_prev.json")):
        day = (guard.find("weekly", prev) or {}).get("weekday", house.get("weekly.weekday", 1))
        when = f"on {WD[day]}s or " if can["weekly"][1] == "weekly" else ""
        print(f"weekly: not today; it is written {when}with --asked weekly")
    if w is not None:
        w.update(load(f("weekly_patch.json"), {}))
        dump(w, wdata)
        cmd = [os.path.join(HERE, "build_weekly.py"), wdata, os.path.join(out, "weekly", "index.html"), "--jira", f("all.json"), "--as-of", A.as_of, "--updated", A.updated]
        if os.path.exists(f("new_report.json")):
            cmd += ["--report", f("new_report.json")]
        if A.state:
            cmd += ["--state", A.state]
        print("weekly:", run(*cmd))

    # 3. the board: one small file, and only when it is asked for
    if not can["board"][0]:
        print(f"board : {can['board'][1].replace('_', ' ')}, not written")
    else:
        st = load(f("board_status_prev.json"), {"done": [], "news": []})
        pc = prev.get("cards", {})
        have = {x["k"] for x in st.get("done", [])}
        for i in done_now:
            c = pc.get(i["key"])
            if c and i["key"] not in have:                   # a card of the board that the tracker now shows as done
                st["done"].append({"k": i["key"], "e": c.get("ep"), "s": c.get("st") or (steps() or [""])[0], "by": person_name(c["owner"]) if c.get("owner") else "", "t": c.get("t") or i["fields"]["summary"], "h": 0})
        d = D(A.as_of)
        st.update({"as_of": A.as_of, "as_of_label": f"{d.day} {MO[d.month - 1]} {d.year}", "jira": {k: "prog" for k in inprog}})
        if os.path.exists(f("board_news.json")):
            st["news"] = load(f("board_news.json"))
        dump(st, os.path.join(out, "board", "status.json"))
        print(f"board : status.json, {len(inprog)} in progress, {len(st['done'])} closed")

    # 4. do the pages and the tracker agree?
    bad = []
    board_keys = set(p.get("cards", {}))
    open_keys = {i["key"] for i in cards_open}
    says, real = p.get("initiative", {}).get("in_progress"), len([k for k in inprog if k in board_keys])
    if says != real:
        bad.append(f"the panel says {says} in progress, {tracker} {real}")
    still = sorted(board_keys & {i["key"] for i in done_now})
    if still:
        bad.append(f"closed in {tracker} and still open on the panel: " + ", ".join(still))
    fresh = sorted(open_keys - board_keys)
    if fresh:
        bad.append(f"open in {tracker} and not on the panel (add to notes.json, cards_new): " + ", ".join(fresh[:8]))
    missing = sorted(board_keys - open_keys)
    if missing:
        bad.append(f"on the panel and not among the open cards of {tracker}: " + ", ".join(missing[:8]))
    if w is not None:
        wj = load(wdata, {}).get("jira", {})
        if (wj.get("in_progress"), wj.get("cards")) != (len(inprog), len(cards_open)):
            bad.append(f"the weekly page says {wj.get('cards')} open and {wj.get('in_progress')} in progress, {tracker} {len(cards_open)} and {len(inprog)}")
    print("drift : none" if not bad else "drift : " + " | ".join(bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
