**English** | [Português](docs/pt/contributing.md)

# Contributing

Thank you for helping. Small, clear changes are the easiest to accept.

## Before you write code

Open an issue that says what you did, what you expected and what happened. Use the demo company in every example. **Never paste real work data**: no real names, tickets, links or messages.

## Check your change

```bash
python3 server/selftest.py
```

One run, 5 seconds at most. It must say that all checks passed.

```bash
python3 server/mcp_smoke.py
```

This starts the real server in a throwaway folder and calls every tool once.

If you changed the decision levels, run `python3 skills/corporate-architect-practice/scripts/decision_check.py --selftest`.

If you changed a tool's description or a skill's front matter, run `python3 scripts/build_docs.py`. If you changed the demo's facts, run `python3 demo/build_demo.py`; it must report 0 errors.

The public page and its figures are built too: `python3 tools/build_site.py` (Python 3.12 or newer), and `--check` says whether they are current. Every sentence there needs its Portuguese twin, or the build stops.

If you changed a figure, open the page in a browser and run `window.SOPAQA()` in the console. It lists overlaps, small text and weak contrast.

If you changed a guide, change its twin too: `docs/pt/` holds the Portuguese version of each one. `docs/pt/tools.md` is written by hand.

## House rules

- No name of a company, person or product of yours in the code. Names come from `server/house.default.json`.
- The server has three dependencies: `mcp`, `fastembed` and `numpy`. The graph, the builders and the scripts use the standard library only. Keep it that way.
- UK English, short sentences, absolute dates. See [Neuroinclusive design](docs/neuroinclusive-design.md).
- Say what you tested, and say what you did not.

By contributing you agree that your work is published under the MIT licence.
