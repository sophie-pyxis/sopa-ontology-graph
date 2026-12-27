---
name: corporate-architecture-diagrams
description: "Use when drawing or reviewing an architecture or data diagram (C4 context, containers, environments, cloud, data flow, lineage, personal-data zones, capability map, sequence) in any artifact, doc or deck. Gives the layout grammar (where each box goes, order, grouping), a dark-theme colour system with clearly distinct kinds, arrow and label rules, and renders the figure with kb_diagram."
---
# Professional architecture diagrams

A good diagram lets a cold reader point at the mechanism in 5 seconds. Draw what the decision turns on; leave the rest to text. Names of the company, platform, people and sources come from the house profile (`kb_house`, or `server/house.default.json` in the plugin folder).

## 0. Defaults
- Choose the type with `kb_visual_pick(need)` before drawing; give every spec a `represents` line - each figure carries a reading key in smaller text (type, how to read, what it represents).
- Diagrams are animated by default and interactive wherever the surface allows. Anything with > 12 elements or several groups is a "giant": build ONE spec, render `page` (interactive: pan/zoom, minimap, semantic zoom, search, guided tour, lineage highlight, entrance animation, one pulse per arrow from source to target, deep links, copy SVG), and let Docs / Slides take the auto-split views (overview with groups collapsed + one zoom view per group).
- Principles behind it: Moody's Physics of Notations (one symbol per concept; symbols far apart in several visual variables; shapes/colours that suggest meaning; complexity managed by modularity + hierarchy; dual coding text + graphics; cognitive fit per audience), Shneiderman's mantra (overview first, zoom and filter, details on demand), Heer & Robertson on animation (congruence, staging, simple transitions, as long as needed but no longer, slow-in/slow-out).
- Full type catalogue (C4, cloud, network, security, threat model, ER/data models, star schema, lineage, medallion, PII, data products, process/BPMN, sequence, state, teams/Team Topologies, RACI, TOGAF/ArchiMate, BIAN/capabilities, roadmap, dependencies, risk, Wardley, quantitative): references/catalog.md.

## 0b. Vertical-first, no crossings, labels beside arrows
Why: curved arrows read as crossings, a label plate on a line hides the arrow, and a wide flow forces sideways scrolling.
- **Vertical-first.** Flows read top to bottom and stay within ~960 px wide; grow down, not sideways. kb_diagram does this by default (`direction: "down"`; set `"right"` only for time, chevrons or slides). Two parallel paths (e.g. trial zone | live zone) = two columns side by side that merge below.
- **Orthogonal only.** Straight or right-angled arrows; never curves. Several arrows into one box merge into a bus (stubs -> one vertical bar -> one arrowhead), not a fan of separate lines.
- **Zero crossings.** Order boxes so no line crosses another line, a box or a boundary title. If two edges must cross, move a box; if you cannot, split the picture.
- **Labels beside, never on, the line:** above a horizontal segment, right of a vertical one (left if the right is taken). The whole arrow stays visible. A label never sits on a boundary line or over a boundary title.
- **Side boxes line up with the step they act on** (approver, CI/CD, owner, check), so their arrow is one straight horizontal line. Boxes with no arrow need no line.
- **Boundary titles stay clear of arrows:** if an arrow enters a boundary through its title, move the title to the top-right or bottom-left (`pos`).
- **Short gaps need short labels:** if a label is wider than its gap, shorten it or widen the gap; never let it cover the arrowhead.
- Check every figure in a screenshot at 1440 and 700 px before shipping; kb_diagram's QA flags lines through text.

## 1. Decide before drawing
- Reader + question -> one claim. Title = that claim as a sentence ("Every reader goes through the published layer"), subtitle = scope + date + source (ADR/DEC).
- One abstraction level (C4): L1 context (people, the platform, external systems), L2 containers (zones, environments, catalogues, apps), deployment (accounts, regions), dynamic (numbered steps). Never mix levels.
- Size: high-level 5-9 boxes; detailed <= 15; more -> split into two pictures or drill-down links.

## 2. Layout grammar (where things go)
- Reading order = data order. Top -> bottom for flows and layers (sources top, consumers bottom); left -> right only for time (timelines, chevrons) and for parallel paths shown side by side.
- The system of interest sits in the middle; people/actors at the left or top; external systems at the edges, grey.
- Boundaries (groups) = ownership or trust: source owner, zone, environment, cloud account/region. Nest at most 2 deep. Every box inside exactly one boundary or none.
- Grid: one column pitch, one row pitch; same kind = same box size; align centres; even gaps. Columns = stages (source, ingestion/bronze, silver/intermediate, gold, consumers).
- Order inside a column/lane so lines don't cross: put a box next to what it talks to (kb_diagram reorders by neighbours automatically when `row` is not set; set `row` only to force).
- Keep related boxes adjacent; the longest edge should still be short. Back edges (upwards) are rare: they route down the right-hand side; prefer re-ordering.

## 3. Colour system (dark theme)
- Colour = kind, never decoration. Each kind gets a distinct hue AND lightness: source indigo #818CF8, ingestion sky #38BDF8, bronze #E08A3C, silver #CBD5E1, intermediate teal #2DD4BF, gold #FACC15, app violet #C084FC, consumer emerald #34D399, person pink #F472B6, env blue #60A5FA, decision fuchsia #E879F9, control lime #BEF264, risk red #F87171, external/process grey.
- Box = 20% tint of its hue over #0f1419 + 1.3px border in the hue + 3.5px accent bar on the left + small uppercase kind tag in the hue; text #e6edf3 / #a9b7c6 (contrast >= 4.5:1). Never light text on a saturated fill; never a page of one hue in different shades.
- Max ~7 kinds per picture; the same kind keeps the same colour in every visual of a deck/doc.
- Emphasis: `focus:true` (thicker, lighter border) on what the title is about; history: `was:true` (dashed grey). Don't add a new colour to emphasise.
- Check in greyscale: kinds must still differ by lightness; red/green never the only difference.
- Docs: theme tokens (`--cds-chart-categorical-N`), grey first + one accent; Slides: >= 24px text, blue/orange over red/green.

## 4. Arrows and labels
- An arrow = direction of data (or of the call when labelled "calls"). Label every arrow with a verb + cadence/protocol: "change log, hourly", "reads", "serves", "deploys", "approves".
- Styles carry meaning, explained in the legend: solid = data, dashed = control/approval, dotted = access/read, green = deploy/promote, dashed grey = replaced (was).
- Enter on the side facing the source, leave on the side facing the target (TB: out bottom, in top; side boxes: in from the side). Several arrows on one side get separate ports (kb_diagram spreads them) or merge into one bus.
- No arrow through a box, a label or a boundary title; no unlabelled bidirectional arrows; number steps (1..n) in dynamic views.
- Edge labels sit BESIDE their line (above a horizontal segment, right or left of a vertical one) as small tags (BG plate, thin border in the edge colour), so the full arrow stays visible; message, milestone and value labels get a knock-out plate so grid and lifelines pass under text, never through it.
- Motion has one meaning: a pulse runs along every directed edge from source to target, whatever its kind; the line style (solid, dashed, dotted, green) keeps carrying the kind in both motion and still mode. Non-directional lines (ER relations) do not move.
- Box text: name (bold, <= 2 lines) + one line of what it does/holds; tech in the tag ("SOURCE SYSTEM · PostgreSQL"); icon top-right (kb_icons, official files only; `aws/*` appears only after `scripts/fetch_aws_icons.py` has been run).

## 5. Build it with kb_diagram
1. `kb_context(topic)` -> facts (newest wins); `kb_diagram(target="list")` -> templates.
2. Start from the closest template (`platform-layers`, `source-flow`, `env-topology`, `source-steps`, `data-zones`, `initiative-map`) or write a spec: layout (`flow` columns / `bands` lanes / `tiles` capability map), nodes with `kind`, `col` (flow), `group`, `icon`, `focus`, `was`, `detail`, `refs`; edges with `label` + `kind`; `notes` with FT/DEC/ADR ids.
3. Render for the surface: `page` (default; interactive + animated), `svg` (figure in a page), `docs` (Doc widget; big specs come back as several widgets separated by `=== i/n title ===`), `slides` (overview + one slide per group, entrance animation; special types come back as an SVG to upload as an image), `mermaid` (repo/Confluence; flow/bands/tiles). Types: `er` (entities + crow's foot rels), `sequence` (participants + numbered messages + frames), `timeline` (lanes, bars, milestones, today), `matrix` (RACI/ownership/risk), `tree` (org/teams), plus the PM/PO and business types (`kb_visual_pick` lists their fields); templates also cover platform-cloud (nested cloud groups), initiative-timeline, platform-ownership, access-sequence.
4. Look at the render (artifact-emulator / Docs screenshot / Slides preview) and fix: crossings, crowding, clipped text, unlabelled arrows.

## 6. Review checklist (C4 + house rules)
Run the browser QA first (`window.SOPAQA()`, from `server/diagram_qa.js`: overlaps, line over text, covered or clipped text, contrast, text under 9 px, static arrows, missing key), then:
Width <= ~960 px and the figure grows downwards; arrows orthogonal with zero crossings; no label covering any part of an arrow; no boundary title crossed by an arrow; Title states the finding; type + scope clear; reading key present; legend present; every element named, typed, tech shown where relevant; every arrow labelled + directional; one level of abstraction; boundaries = ownership/trust; colours distinct in hue and lightness; no crossings or overlaps; reading order = data order; facts match kb_facts; architecture claims pass corporate-standards (layers, ingestion route, sensitive-data classes, environments).

## Evidence-based additions (sources: `../corporate-visuals/references/evidence.md`)
- Layout effort in this order: crossings, then bends, then symmetry. Crossings cost the reader far more than the other two.
- At most six node kinds in one figure; a seventh means a second figure or a level down.
- The executive figure and the engineering figure are two drawings of the same model, each in its reader's vocabulary. Do not serve both with one drawing plus detail.

## Complex diagrams and motion
- Every architecture diagram is delivered animated; rules in corporate-visuals, sections "Always animated" and "Complex diagrams".
- C4 is the split rule: context, containers, components are three figures, each linked from the one above, never merged.
- A flow with more than about 9 steps becomes an overview of phases plus one figure per phase.

## Whole first, then focused views
- Open an architecture page with one or two large overviews: the whole architecture on one page (zones as frames, top to bottom) and, when work is in flight, the situation on a date. They let the approver see the whole before the detail.
- Then many focused views beat one dense view: one concern per view, at most six box colours, numbered "1 of 3". Keep every string of the dense view; add no new fact when splitting.
- Sections that hold only a table also get a figure built from that table.

## Icons and the architecture view set
- Every box carries its icon (technology, service, person or team). Hand-laid figures use `server/diagram_hand.py` (`Fig.box(..., icon=...)`, default from `auto_icon`).
- An architecture page plans the `architecture` view set (`kb_view_set("architecture")`): two overviews (the whole; the situation on a date), C4 context, containers and components with one concern per view, then sequence, state (how one record lives), er, the decision as options, the access matrix, risk tiles, the plan as a gantt and the conformance KPIs.

## Architecture pages: what they hold
- **Date-agnostic.** No plan dates, deadlines, gantt, hours or card boards, and no card-request process. A dated decision is history and stays; so do the end date of an Exception and the date of an open question, which the charter asks for.
- **Three things.** Where the work stands (history), the decision history, the final design.
- **People as a contract.** One view per page of who does what by role on this source: design, go or no-go, Exceptions, build, check of the loaded data, acceptance. General, not a card flow. Roles in body and figures; names only in the roles line and in sources.
- **The data architect has its own column** in the people view and is named as a role in the roles line ("Data architect and author of this design: <name>"), the asks and the decision history, even when the same person wrote the page. It is the one role that gives the go or no-go on the design, at the design review that closes the request for comments, recorded on the pull request. The enterprise architect rules on Exceptions and is mentioned when the design touches enterprise architecture or the platform; never "enterprise architect (approval)".
- **Roles in words.** People-view cells say owns, does, owns and does, consulted or informed (owns = answers for the result, RACI's A; does = does the work, RACI's R). No bare R / A / C / I letters: they read as a rendering fault. `kb_diagram` type `matrix` orders its legend that way; a CRUD matrix keeps its letters.
- **Named inputs.** A value the record does not hold is a marked chip that names the input and who supplies it ("input 3 · retention period of the raw files"), with a one-line legend. Fill every value the record or the repo holds. Never a bare `<placeholder>`.
- **The author in the third person**, by title (`owner.role` in the house profile).
- Card flows and dated plans belong in the tracker, the weekly page and the personal panel. To take a page to the repo, use the corporate-artifact-to-repo skill.

## Roles from the graph
The role contract of a source comes from the graph: `kb_card(<source>)` gives who builds, designs, knows and checks it; `kb_people()` gives each person's role; `kb_graph("design roles")` gives the pinned design rules, when the memory holds any, and the role that gives the go or no-go. Write the role, never the name, in the page body and figures; `kb_path(a, b)` and the `(derived)` lines (`within`, `works_on`) say how two boxes relate before an arrow is drawn.
