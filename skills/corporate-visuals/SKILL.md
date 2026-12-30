---
name: corporate-visuals
description: "Use whenever an output needs a diagram, chart, icon or other visual (architecture, data flow, lineage, personal-data zones, environments, roadmap, gantt, kanban, burndown, KPI tiles, decision matrix, executive deck, doc figure, interactive explainer, animation), or when someone asks which visual fits a question. Picks the visual with kb_visual_pick, renders it with kb_diagram on the right surface (page, board, Docs, Slides, Mermaid) with a reading key, uses only official or free icons with their licence notes, and checks it with the browser QA."
---
# Visuals

Every visual: one finding, one visual vocabulary, true to sopa facts (newest wins). Labels, titles and keys in UK business English (corporate-exec-comms); talk to the owner in their language (`owner.language` in the house profile). Success measure: the reader understands and decides faster because of the picture.

## 1. Pick the picture (the engine's chooser first)
Call `kb_visual_pick(need)` with the reader's question in plain words (English or Portuguese). It ranks 45 visual types - architecture (C4, flow, layers, cloud, network, zones, capability, process), PM/PO (kanban, gantt, roadmap, burndown, burnup, quadrant, progress/RAG, state, sankey, heatmap, radial, matrix, tree, timeline) and business (KPI tiles, bullet, waterfall, decision matrix, funnel, pyramid, cycle, chevrons, venn, fishbone, iceberg, staircase, compare, canvas, options, mind map) - with the job, when to use and avoid, data needed and the spec fields. Use its first pick unless the audience says otherwise:

| Reader / question | Picture | Start from |
|---|---|---|
| Exec: what is it, where are we, what do you decide | KPI tiles, 5-7 box overview with the one change highlighted, before/after, decision matrix, waterfall | `platform-layers`, `initiative-map`; types kpis, decision, compare |
| Architect: how it works, what lives where | C4 context/containers, deployment, sequence, state | `env-topology`, `source-steps`, `platform-cloud`, `access-sequence` |
| Data: where data comes from/goes, who may see it | lineage, PII zones, ER, medallion contract | `source-flow`, `data-zones`, `platform-layers` |
| Delivery / PO: when, who, what is stuck | gantt, roadmap (now/next/later), kanban, burndown/burnup, progress + RAG, risk quadrant | types gantt, roadmap, kanban, chart, progress, quadrant |
| Enterprise (TOGAF / BIAN) | capability map (tiles), ArchiMate layered view (bands) | layouts tiles, bands |

Rules (full set in skill corporate-architecture-diagrams): title = the finding as a sentence (with its number); `represents` = what the figure shows (it feeds the reading key every figure carries in smaller text: type, how to read, what it represents); every element named + typed (+ tech); every arrow labelled with a verb; legend whenever colour or line style carries meaning (renderer adds it); one abstraction level per picture; ~12 nodes max, split otherwise; `focus:true` on what the title is about; `notes` cite FT/DEC/ADR. Validate architecture claims with corporate-standards.

## 2. Render (kb_diagram)
`kb_diagram(template, spec, target)`; `target="list"` lists templates. Spec JSON: `title, subtitle, represents, lang, layout (flow|bands|tiles), nodes[id,label,sub,tech,kind,col,row,group,focus,was,icon,detail,refs,link], groups[id,label,parent], edges[from,to,label,kind], notes`; or `type` for er, sequence, timeline, matrix, tree and every PM/business type (`kb_visual_pick` gives the fields). `{"board": [spec, ...]}` puts many figures on one page. A spec passed with a template overrides its keys.
Node kinds: source, ingestion, bronze, silver, intermediate, gold, app, consumer, person, platform, env, external, process, decision, control, risk, note. Edge kinds: data (solid), control (dashed), access (dotted), deploy (green), was (dashed grey).
Flow: kb_context(topic) -> facts -> kb_visual_pick(need) -> spec (or template + overrides, with `represents`) -> kb_diagram -> place -> check (section 6) -> fix.

| Surface | target | Place it | Motion / interaction |
|---|---|---|---|
| HTML artifact | `page` (one interactive figure), `board` (many figures), or `svg` (figure inside your own dark page) | publish as a page | entrance on view; every arrow carries the same pulse from source to target (line style still says the kind); pulses pause off-screen, with the page's motion toggle and under reduced motion; hover = lineage, click = pinned details; full-screen explorer (pan/zoom, minimap, search, tour); wide figures break out wider or scroll with a hint |
| Claude Docs | `docs` | widget `create` + prose embed in ONE batch (Docs guide topic.diagram) | static by rule; reading key included; each box = comment anchor; link the interactive page for exploring |
| Slides | `slides` | write the returned `<section>` as `project/slides/<id>.html`; add its CSS once to `project/deck.css` | staged entrance (~1 s); the reading key goes in the speaker notes (`<aside>`) for flow slides and inside the image for typed figures |
| Repo docs / Confluence / markdown | `mermaid` | paste under `docs/` | reading key as `%%` comments |
| Motion type | - | animated explainer (e.g. one source through its steps) | film |
| Whiteboard type | - | live workshop board (C4 sketch, retro) | collaborative |

## 3. Icons (kb_icons)
Kit ids: `logo/*` (Databricks, Claude, Anthropic, OpenAI, Jira, Confluence, Bitbucket, GitHub, PostgreSQL, MySQL, Oracle, Python, Tableau, Power BI, Kafka, Spark, Terraform, Okta, Snowflake, Airflow, dbt, Slack, Teams...), `mono/*` (one-colour brand glyphs), `ui/*` (Tabler concept icons: database, server, user(s), lock, shield-check, key, git-branch, git-merge, table, gavel, building-bank, mask, eye-off, rocket...), `custom/*` (official files the owner drops in `~/.sopa/icons/custom`, e.g. the company logo). `aws/*` (official AWS Architecture Icons) is not shipped: it appears only after running `scripts/fetch_aws_icons.py`, which fetches the package from the official source. Licences and trademarks: `NOTICE` in the plugin folder.
- Never draw, redraw, recolour, crop or rotate a logo or product icon; use the published file; put the product name next to it (renderer shows the label).
- AWS / Azure icons: architecture diagrams, docs, training only. Brand logos: only to name that product. Company marks: only from the company's own brand files.
- Dark pages: brand logos sit on a light tile (renderer does it); mono glyphs fall back to light ink when the brand colour is too dark.
- A product that is not in the kit -> `ui/database` (or the nearest concept icon) + label, or `custom/*`. Full official packs when needed: AWS (aws.amazon.com/architecture/icons), Azure (learn.microsoft.com/azure/architecture/icons), or the vendor's own brand site. Community icon sets: check the licence before adding one.

## 4. Visual vocabulary
Drawing rules (layout grammar, dark-theme colour system, arrows, labels, review checklist): skill corporate-architecture-diagrams. Page tokens: bg #0f1419, panel #161c24, line #2c3644, ink #e6edf3, ink-2 #a9b7c6, muted #6b7a8c, accent #4f9cf9. Same kind = same colour in every visual. Docs: theme tokens only, never a hard-coded dark background.

## 5. Exec craft
- Decision first, context second, detail last (pyramid); one claim per visual; the title states the finding as a sentence.
- Show the change, not the inventory; grey first, one accent; colour only when it carries meaning, and say what it means in the reading key.
- Motion paces the story: entrance by layer or step (whole build <= ~1.2 s); the only continuous motion is the arrow pulse (direction cue), never flashing (> 3 per second).
- Every number carries a source line (FT/DEC/F id or system) and a date.
- Big numbers, before/after, swimlane roadmap, risk quadrant, owner matrix beat bullet lists.
- Several views in one artifact: executive figures first, then architecture, data, engineering, delivery (corporate-exec-comms views).

## 6. Check before handing over
1. **Automated:** every figure goes through the browser QA (`window.SOPAQA()`, from `server/diagram_qa.js`; on boards with a Lab section its verify button runs it in the reader's own browser): no label overlaps, no line or edge crossing text (labels sit on plates), no text covered by a box or clipped, WCAG contrast >= 4.5:1 (3:1 large text), no rendered text under 9 px, no arrow without its pulse, every figure with its reading key.
2. **Look at it:** page/board/svg -> artifact-emulator skill; Docs -> widget `read` screenshot; Slides -> viewer preview.
3. **Content:** title states the finding, every arrow labelled with a verb, legend where colour or line style carries meaning, facts match kb_facts, sources cited, architecture claims pass corporate-standards, labels in UK English (`kb_comms_check` on titles and keys when in doubt).

## Layout rules that apply to every visual
Vertical-first (<= ~960 px wide, grow downwards), orthogonal arrows with zero crossings, edge labels beside the line (never on it), side boxes aligned with the step they act on, boundary titles clear of arrows. Details and checklist: corporate-architecture-diagrams §0b.

## Evidence-based rules (sources: `references/evidence.md`)
- Put the comparison that matters on position along a common scale, then length. Area, angle and colour intensity are read less precisely: keep them for secondary values.
- Title and text do most of the work: readers look longest at them and recall what the title says. State the finding in the title and repeat its key number on the mark it belongs to.
- Dark surfaces need larger type: light-on-dark is read less accurately than dark-on-light, and the gap grows as type shrinks. Never shrink text to make a figure fit: split the figure. Text meant for long reading is at least 14 px.
- At most six node kinds in one figure. Split by level when a figure needs more.
- Layout effort in this order: remove crossings, then bends, then tidy symmetry.

## Always animated
Choreography for each visual type (what moves, in which order, what never moves): `references/animation-by-type.md`. Read it before setting the order of a spec.
- Every diagram ships as an animated figure: target `page`, `board`, `svg` or `slides`. A static surface (Docs, Mermaid, PDF, a repo file) carries a still frame of the end state plus the link to the animated page; the still never replaces it.
- Motion carries meaning, never decoration: the entrance follows the reading order (source to consumer, top to bottom, step 1 to n) and the arrow pulse shows the direction of flow. Nothing else moves.
- Order the spec so the entrance tells the argument: nodes and groups in the order the reader should meet them; the focus element last.
- The reader stays in control: the page's motion toggle, pulses paused off-screen, reduced motion respected. The still end state must be fully readable on its own, because animation helps only when the reader can follow it at their own pace.

## Complex diagrams (more than about 9 boxes, or more than one level)
1. Overview first: one figure of 5 to 9 boxes that names the parts. Each part opens its own figure (link or board section). Never one figure with everything.
2. Keep the thread: a part keeps the same name, colour and relative position in the overview and in its detail figure, and each detail figure says where it sits in the overview (subtitle or breadcrumb).
3. At most six node kinds and one abstraction level per figure.
4. Layout effort: crossings, then bends, then symmetry. A crossing that cannot be removed means the figure is split.
5. One focus per figure: the change or the decision in the accent colour, the rest neutral.
6. Words do the remembering: finding in the title, key number on the mark, reading key under the figure, legend whenever colour or line style carries meaning.
7. Details on demand: hover for lineage, click for pinned details, full-screen explorer for the large ones. Detail never goes into the box label.

## Enforced by the engine
- No label under 12 px: every renderer writes >= 12; a board figure never shrinks below its natural size (MIN_PX 12): it scrolls or opens full screen.
- Node tag = kind + tech; when both do not fit, the tech stays (kind = colour + legend + tooltip).
- Flow: group titles avoid arrows (top-left -> top-right -> centre -> just outside the corner, canvas grows); edge labels never cover a group title; legends wrap; titles never clip.
- Tree: one parent with many children wraps into rows of six (vertical first, <= 1160 px).
- QA (`diagram_qa.js`, SOPAQA) adds: small (< 12 px), many-kinds (> 6 box colours), many-boxes (> 9 with no grouping; tree and radial do not count the root), no-number (title, subtitle and takeaway carry no quantity), no-entrance.
- Hand-laid C4 views (`server/diagram_hand.py`) follow the same rules: boxes enter by row, the reading key wraps.
- A view over six box colours is split by concern into focused views. Example (demo company): the containers of the Cold Chain Report become two views, one for how 15-minute reading files arrive and one for how a breach reaches the shipper.
- Overview maps: every architecture page opens with one or two large figures so the approver sees the whole first: (1) the whole architecture on one page, (2) the situation on a date (path coloured by state, done on the left, open questions on the right, programme dates below). Mark them `class="overview"`: zoned by frames, followed by focused views, exempt from the six-colour check. Use the ids `fig-whole` and `fig-situation`. A situation map is dated: redraw it when the facts move.
- Tables become views too: when a section has only a table, add a figure built from that table (a list of options becomes a compare, a risk list becomes tiles, a count of rules becomes a KPI strip).
- Slides (Claude Slides type): no rule under prefers-reduced-motion in deck.css; the viewer already drops animation for Reduce Motion.

## Variety and icons by default
- Plan the views before drawing: `kb_view_set(kind)` (architecture | status | decision | panel) lists the questions an artifact of that kind answers and the visual for each. Draw every view whose facts exist: boxes and arrows are one kind among more than thirty.
- The browser QA flags `low-variety`: a page of eight figures or more with fewer than five kinds of visual, or one kind on more than half of them. Hand-laid architecture figures count as one kind and are exempt from the share test.
- Icons are on by default: every box in flow, bands, tiles, tree, sequence and hand-laid figures carries the icon of its technology, service or role (`auto_icon`: product rules first, then generic marks by technology, then by kind - person, team, database, queue, bucket, job, rule). One box off: `"icon": false` on the node; all off: `"icons": false` on the spec; a chosen one: `"icon": "<kit name>"`. Logos only name their product, unmodified (kit licence notes).
- Options wrap their bullets and mark the chosen card (`"recommended": true`, `"mark": "chosen"`); a state diagram puts each transition label beside its arrow, never on it; a gantt takes `milestones`.

## Motion never stops
Every visual is animated and keeps an endless, quiet loop after its entrance, in the way its type asks (`references/animation-by-type.md`, house rule on top). The still state is always complete; the motion switch and reduced-motion stop the loops.

## Page standard for HTML artifacts
Every HTML artifact follows `references/page-skin.md`: opening illustration, an icon and a colour per section by meaning, one family of cards, reading-progress bar, marked menu, one file with nothing from outside, decoration hidden from screen readers and print. Tracking pages get it from `dashboard/pgskin.py` (the builders call it); the card board with `python3 dashboard/pgskin.py <in> board <out>`. Check with `pgskin.same_text`: the look changes no text.
The opening illustration is the artifact's own: it shows what that artifact is for and is never reused from another kind of page (`references/page-skin.md` §2; scenes in `dashboard/oxkit_assets/heroes.js`).

## Narration
A lesson or a long explanation may also be heard: text for the ear, sound settings, controls and the synthetic-voice notice are in `references/narration.md`. The text on the page stays complete without the sound.
