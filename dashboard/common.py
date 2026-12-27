"""What the page builders share: names from the house profile (server/house.py), dates in words, and how a tracker issue is read.
Nothing here holds a name of its own. Standard library only."""
import datetime as dt
import html
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SERVER = os.environ.get("SOPA_SERVER") or os.path.join(HERE, "..", "server")
if SERVER not in sys.path:
    sys.path.insert(0, SERVER)
import house  # noqa: E402

E = lambda s: html.escape(str(s), quote=True)
WD = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
MO = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
PALETTE = ["#5EEAD4", "#8fd3ff", "#F472B6", "#BEF264", "#A78BFA", "#FBBF24", "#CBD5E1"]
NOBODY = "no owner"
IN_PROGRESS = {"in progress", "in review", "in development", "doing"}


def D(x):
    return x if isinstance(x, dt.date) else dt.date.fromisoformat(str(x)[:10])


def dm(x):
    """17 Oct: a day and a month in letters, so no reader has to guess the order."""
    return f"{D(x).day} {MO[D(x).month - 1][:3]}" if x else ""


def long_day(x):
    return f"{WD[D(x).weekday()]}, {D(x).day} {MO[D(x).month - 1]}"


def plural(n, one, many=""):
    return f"{n} {one if n == 1 else (many or one + 's')}"


def load(path, default=None):
    return json.load(open(path, encoding="utf-8")) if os.path.exists(path) else default


def dump(obj, path):
    json.dump(obj, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


# ---------------------------------------------------------------- names
def steps():
    """The steps every source takes, in order."""
    return list(house.get("naming.steps", []))


def step_of(name):
    """Position of a step in the plan, or None for a step the plan does not name."""
    low = [s.lower() for s in steps()]
    return low.index(str(name).lower()) if str(name or "").lower() in low else None


def owner_key():
    return house.get("owner.first", "").lower()


def person_key(display):
    """The short key of a person: the first name in lower case, as the house profile spells it."""
    display = (display or "").strip()
    for p in house.people():
        if display.lower() == p["name"].lower():
            return (p.get("first") or p["name"].split()[0]).lower()
    return display.split(" ")[0].lower()


def person_name(key):
    if not key:
        return NOBODY
    return next((n for n in house.first_names() if n.lower() == key), key.capitalize())


def person_colour(key):
    """One colour per person: "colour" in the house profile, or the palette in the order of the profile."""
    for i, p in enumerate(house.people()):
        if (p.get("first") or p["name"].split()[0]).lower() == key:
            return p.get("colour") or PALETTE[i % len(PALETTE)]
    return "#8d98a0"


def tag():
    return house.get("initiative.tag", "")


def untag(summary):
    t = tag()
    return summary[len(t):].strip() if t and summary.startswith(t) else summary


# ---------------------------------------------------------------- tracker issues
def issues_of(path):
    """The issues of a saved search result: a list, {"issues": [...]} or {"data": {"issues": [...]}}."""
    j = load(path, [])
    j = j.get("data", j) if isinstance(j, dict) else j
    return j.get("issues", []) if isinstance(j, dict) else j


def is_prog(issue):
    st = issue["fields"]["status"]
    return (st.get("statusCategory") or {}).get("key") == "indeterminate" or st["name"].lower() in IN_PROGRESS


def is_epic(issue):
    return (issue["fields"].get("issuetype") or {}).get("name", "").lower() in ("epic", "initiative")


def is_card(issue):
    """A card of the initiative: it carries the initiative's label and is not an epic."""
    return house.get("initiative.label") in (issue["fields"].get("labels") or []) and not is_epic(issue)


def epics_in(issues):
    """{epic key: source name}, read from the epics whose title ends with a source of the house profile."""
    out = {}
    for i in issues:
        if is_epic(i):
            last = i["fields"]["summary"].split(house.get("naming.epic_separator", " / "))[-1].strip()
            if last in house.source_names():
                out[i["key"]] = last
    return out
