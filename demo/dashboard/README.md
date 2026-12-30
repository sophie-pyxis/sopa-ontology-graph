**English** | [Português](../../docs/pt/demo-pages.md)

# Demo pages

Everything here is invented: the company, the people, the words and the numbers. The day is Friday 17 October 2025.

| Path | What it is |
|---|---|
| `day-2025-10-17/` | the day folder of the panel and the weekly page |
| `leadership/` | the leadership agenda, with two weeks on record |
| `leadership_outcome_2025-10-15.json` | what the review of 15 October decided |
| `leadership_week_2025-10-22.json` | the agenda of the next review |

## Build the three pages

Run from the plugin folder, with Python 3.11 or later. Set `OUT` to an empty folder of your choice.

```bash
OUT=~/sopa-demo
mkdir -p "$OUT"
cp -R demo/dashboard/day-2025-10-17 "$OUT/day"
cp -R demo/dashboard/leadership "$OUT/leadership"

# the panel and the weekly page
python3 dashboard/refresh.py --dir "$OUT/day" --as-of 2025-10-17 --updated "17 Oct 08:00" --state draft --asked weekly

# the leadership agenda: first the outcome of the last review, then the new week
python3 dashboard/build_leadership.py "$OUT/leadership" --outcome demo/dashboard/leadership_outcome_2025-10-15.json
python3 dashboard/build_leadership.py "$OUT/leadership" --add demo/dashboard/leadership_week_2025-10-22.json --as-of 2025-10-17 --updated "17 Oct 08:00"
```

The run of `refresh.py` ends with `drift : none`. `--asked weekly` is there because the weekly page has its own day, Tuesday. Leave it out and only the panel is built.

Open these files in a browser:

- `$OUT/day/out/panel/index.html`
- `$OUT/day/out/weekly/index.html`
- `$OUT/leadership/index.html`

The demo uses the default house profile. If you already have `~/.sopa/house.json` or `~/.sopa/artifacts.json`, put `SOPA_HOME=$(mktemp -d)` in front of each `python3`.
