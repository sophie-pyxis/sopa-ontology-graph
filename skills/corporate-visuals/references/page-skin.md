# Page standard for HTML artifacts

One look for every HTML artifact: the design pages and the four tracking pages (panel, weekly page, leadership agenda, card board) follow it.

## What every page carries
1. **Dark theme, one set of tokens:** `--bg #0b0d0e`, `--panel #14181b`, `--line #2a3036`, `--ink #f2f4f3`, `--ink2 #b9c3ca`, `--mute #8d98a0`, `--mint #b8f5d0`, `--warn #f6c177`, `--hot #ff9b9b`, `--info #8fd3ff`. Body text at least 15 px, never under 12 px anywhere.
2. **An opening illustration of its own, never a shared one.** The picture shows what THIS artifact is for, so two artifacts of different kinds never open with the same drawing. Before building, name the artifact's subject in one line and draw that. SVG line art on a dark sky, slow twinkle and float, no text inside (the name goes in `aria-label`), no photo, no brand art. The scenes that ship:
   - personal panel: the day (a list with items done, the calendar with today lit, a path to follow, the sunrise);
   - weekly page: a report sheet on its way to its reader, past the milestones;
   - leadership agenda: the table, the screen with the bars that grew, the steps up to the decision;
   - card board: columns with cards moving from one to the next;
   - a source design: what that architecture does (the source's systems, the ingestion, the lake), different per source.
   A new kind of page gets a new scene: add a function to `dashboard/oxkit_assets/heroes.js` and pass its name as the fourth item of the `hero` call (`["hero", "ox-hero", "<label>", "<kind>"]`). Reusing another page's scene is a defect.
3. **An icon and a colour per section, by meaning, the same on every page:**
   mint = where things stand and what is done · sky = explanation and reference · violet = plan and architecture · amber = dates, load and risk · pink = people · teal = work in the tracker and the sources · silver = history.
   The icon sits in a 44 px rounded tile before the heading; the heading's rule, list markers, lead paragraph rail, table header rule and definition terms take the section's colour.
4. **One family of cards:** panel background, 1 px line, 12 to 20 px radius, a 3 px coloured rail (top or left) that says what kind of card it is, a 2 px lift on hover. Status chips carry an icon as well as a colour, so colour is never the only signal.
5. **Reading aids:** a 3 px progress bar at the top, the current section marked in the menu, two slow background lights. Tables are rounded, with an upper-case header row.
6. **Motion:** entrance by reading order, then a quiet endless loop; everything stops with the page's motion switch and with reduced motion; the still state is complete.
7. **One file, nothing from outside:** no web font, no CDN, no external image. Icons come from the kit's sprite (`dashboard/oxkit_assets/icons.svg`, `<use href="#i-name">`).
8. **Decoration is not content:** everything the look adds is `aria-hidden`, hidden in print, and changes no word, number, link or figure. Prove it with `pgskin.same_text(before, after)`.
9. **Checks before saving:** no page error, no horizontal overflow at 1440 and 390 px, every icon resolves, an executive view still prints on two A4 pages.

## Where the code is
- Tracking pages (panel, weekly page, leadership agenda, card board): `dashboard/pgskin.py` (`skin(html, page)`, `board(html)`), applied by the three builders after `oxkit`. The card board is hand-kept: `python3 dashboard/pgskin.py index.html board out.html`.
- Top-of-page figures and the hero: `dashboard/oxkit.py` + `oxkit_assets/render.js`.
- Architecture designs and executive views: same look; the page in the repo and the live page keep the same bytes; a change of look never changes the design version.
- Docs (the editable type) follow the editor's own theme: this standard does not apply to them.

## Standing against the charter
The charter says what a design page must contain (`charter/reference/design-page.md`); how it looks is a house rule: dark palette, icons on every box, every figure animated in an endless quiet loop, arrows that never cross or sit under text, an opening illustration drawn for that artifact. House rules only tighten, so no Exception is needed. A design page also carries the design head (status, owner, version, updated) and a Changelog section, the same as its markdown mirror.
