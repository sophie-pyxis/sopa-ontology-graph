#!/usr/bin/env python3
"""The charter from the local memory server: keep it current, run its design check, read its rules.

    python3 charter.py sync
    python3 charter.py check <design.md>
    python3 charter.py rule design-page [section]

The charter is layer 1 of the rule order (charter -> ADRs and platform standards -> house rules). Which charter: SOPA_CHARTER,
then charter.path in the house profile, then the small one shipped with this plugin. A charter is any folder that holds
principles/*.md, reference/*.md and check_design.py. If the folder is a git clone, it is fast-forwarded before use, only on its
main branch and only with a clean tree; never a merge, a rebase, a reset or a stash. When it cannot pull it says why and goes on
with what it has. Standard library only."""
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import house

EVERY_S = 600
_last = {"t": 0.0, "out": None}
ENV = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_SSH_COMMAND=os.environ.get("GIT_SSH_COMMAND", "ssh -o BatchMode=yes -o ConnectTimeout=10"))


def root_dir() -> Path:
    own = os.environ.get("SOPA_CHARTER") or house.get("charter.path")
    return Path(own).expanduser() if own else Path(__file__).resolve().parent.parent / "charter"


def git(root, *a, timeout=25):
    r = subprocess.run(["git", "-C", str(root), *a], capture_output=True, text=True, timeout=timeout, env=ENV)
    return r.returncode, (r.stdout or "").strip(), (r.stderr or "").strip()


def head(root):
    """Which charter this is: its last commit when it is a clone, otherwise the version written in its README."""
    root = Path(root)
    if (root / ".git").exists():
        return git(root, "log", "-1", "--format=%h %cs %s")[1]
    readme = root / "README.md"
    m = re.search(r"(?m)^version: *(\S+)", readme.read_text(encoding="utf-8")) if readme.exists() else None
    return f"version {m.group(1)}" if m else "no version"


def sync(root=None, force=False):
    root = Path(root or root_dir())
    if not force and _last["out"] and time.time() - _last["t"] < EVERY_S and _last["out"].get("root") == str(root):
        return dict(_last["out"], cached=True)
    out = {"root": str(root), "pulled": False}
    if not root.is_dir():
        return dict(out, reason="no charter at this path")
    if not (root / ".git").exists():
        return dict(out, head=head(root), reason="a plain folder, not a git clone: nothing to pull")
    main = house.get("charter.branch", "main")
    out["head_before"] = head(root)
    try:
        branch = git(root, "rev-parse", "--abbrev-ref", "HEAD")[1]
        dirty = git(root, "status", "--porcelain")[1]
        code, _, err = git(root, "fetch", "--quiet", "origin", main, timeout=40)
        if code:
            out["reason"] = "fetch failed (offline or no access): " + err[:160]
        else:
            behind = int(git(root, "rev-list", "--count", f"HEAD..origin/{main}")[1] or 0)
            out["behind"] = behind
            if not behind:
                out["reason"] = "already current"
            elif branch != main:
                out["reason"] = f"on branch {branch}, not {main}: not pulled"
            elif dirty:
                out["reason"] = "uncommitted changes in the clone: not pulled"
            else:
                code, _, err = git(root, "merge", "--ff-only", f"origin/{main}")
                out["pulled"] = code == 0
                out["reason"] = f"fast-forwarded {behind} commit(s)" if code == 0 else "fast-forward refused: " + err[:160]
    except (subprocess.TimeoutExpired, OSError, ValueError) as e:
        out["reason"] = f"git did not answer ({type(e).__name__})"
    out["head"] = head(root)
    _last.update(t=time.time(), out=out)
    return out


def check(text="", path="", root=None, pull=True):
    """Run the charter's check_design.py on a design's markdown. Returns ok, errors, warnings and the charter used."""
    root = Path(root or root_dir())
    out = {"sync": sync(root) if pull else None}
    script = root / "check_design.py"
    if not script.exists():
        return dict(out, ok=None, ran=False, reason=f"{script} not found: the charter's check was NOT run")
    if not path and not text.strip():
        return dict(out, ok=None, ran=False, reason="no text and no path: nothing was checked")
    tmp = None
    if not path:
        tmp = tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8")
        tmp.write(text)
        tmp.close()
        path = tmp.name
    try:
        r = subprocess.run([sys.executable, str(script), str(Path(path).expanduser()), "--json"], capture_output=True, text=True, timeout=30)
        if not r.stdout.strip():
            return dict(out, ok=None, ran=False, reason="the charter's check could not run: " + (r.stderr or "").strip()[-400:])
        res = json.loads(r.stdout)
        return dict(out, ran=True, ok=not res["errors"], errors=res["errors"], warnings=res["warnings"], charter=head(root))
    except (subprocess.TimeoutExpired, OSError, ValueError) as e:
        return dict(out, ok=None, ran=False, reason=f"the charter's check could not run ({type(e).__name__})")
    finally:
        if tmp:
            os.unlink(tmp.name)


def rule(name, section="", root=None, max_chars=6000, pull=True):
    """The current text of a principle or reference page, by file name (P3-one-meaning, one-meaning, design-page) or by id (P3)."""
    root = Path(root or root_dir())
    s = sync(root) if pull else None
    key = re.sub(r"[^a-z0-9]+", "-", name.lower().replace("charter:", "").replace(".md", "")).strip("-")
    cands = [p for pat in ("principles/**/*.md", "reference/**/*.md", "*.md") for p in sorted(root.glob(pat))]
    hit = [p for p in cands if p.stem.lower() == key] or [p for p in cands if p.stem.lower().split("-")[0] == key] or [p for p in cands if key and key in p.stem.lower()]
    if not hit:
        return {"found": False, "sync": s, "known": sorted({p.stem for p in cands})[:80]}
    text = hit[0].read_text(encoding="utf-8", errors="replace")
    if section:
        n = re.escape(section.lstrip("§ ").strip())
        m = re.search(rf"^(#+)[ \t]+(?:{n}[.)]?[ \t].*|.*{n}.*)$", text, re.M | re.I)
        if m:
            nxt = re.search(rf"^#{{1,{len(m.group(1))}}}[ \t]", text[m.end():], re.M)
            text = text[m.start(): m.end() + (nxt.start() if nxt else len(text))]
    return {"found": True, "path": str(hit[0].relative_to(root)), "charter": head(root), "sync": s, "truncated": len(text) > max_chars,
            "text": text[:max_chars], "others": [str(p.relative_to(root)) for p in hit[1:6]]}


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] not in ("sync", "check", "rule") or (a[0] != "sync" and len(a) < 2):
        print(__doc__)
        sys.exit(2)
    res = sync(force=True) if a[0] == "sync" else check(path=a[1]) if a[0] == "check" else rule(a[1], a[2] if len(a) > 2 else "")
    print(json.dumps(res, indent=2, ensure_ascii=False))
    sys.exit(1 if res.get("ok") is False else 0)
