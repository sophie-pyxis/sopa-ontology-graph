# Diagram catalogue

Pick by the reader's question, not by habit. `kb_diagram`: type = er | sequence | timeline | matrix | tree, else layout = flow (columns) | bands (lanes) | tiles (map); groups may nest (`parent`). Default surface: interactive page (animated, pan/zoom, tour); Docs + Slides get auto overview + per-group views.

| Family | Diagram | Reader question | Notation essentials | kb_diagram |
|---|---|---|---|---|
| Architecture (C4) | System landscape / L1 context | What is it, who uses it, what does it talk to? | people, system of interest centre, externals grey, labelled relations | flow; person, platform, external |
| | L2 containers | What runs where (zones, environments, catalogues, apps)? | one box per deployable/data store, tech in tag | flow + groups (zone/env) |
| | L3 components | Inside one container | only for complex containers | flow |
| | Deployment | Which account/region/workspace hosts what? | nested boundaries cloud > account > region > VPC/workspace | flow + nested groups (template platform-cloud) |
| | Dynamic | In what order do things happen? | numbered steps on arrows | sequence, or flow w/ "1." labels |
| Cloud + network | Cloud topology (AWS/Azure) | Where do services live, how isolated? | official icons, group nesting cloud > account > region > VPC > AZ > subnet; global services outside VPC | flow + nested groups + aws/* icons (after `scripts/fetch_aws_icons.py`) |
| | Network / connectivity | Which path, port, protocol, firewall? | label arrows with protocol:port; zones = trust | flow; edge label "TCP 5432 via private link" |
| | Security zones / trust boundaries | What crosses a trust boundary? | dashed boundary per zone, data crossing in red only if risk | flow + groups; control kind |
| | Threat model (STRIDE DFD) | Where can it be attacked? | processes, stores, external entities, trust boundaries | flow + groups |
| Data | Conceptual / logical / physical model | What entities exist and how do they relate? | crow's foot; conceptual = names, logical = attributes + keys, physical = types | er |
| | Dimensional (star) | How do facts and dimensions join? | fact centre, dims around, 1:n | er (fact gold, dims silver) |
| | Lineage | Where does this column/table come from and go? | source -> bronze -> silver -> intermediate -> gold -> consumer | flow (source-flow) |
| | Medallion / layering contract | Which layer may read which? | lanes per layer, one allowed arrow | bands (platform-layers) |
| | PII / sensitivity zones | Who can see what, where is it masked? | classes of data, mask point, zone with no personal data | flow (data-zones) |
| | Data products / domain map (mesh) | Who owns which data product, consumes what? | domain boundaries, product boxes, contracts on arrows | flow + groups |
| | Ingestion flow (change capture or files) | How does a change reach bronze? | source log or file -> pipeline -> bronze, cadence | flow or sequence |
| Process | BPMN-style swimlane | Who does which step, hand-offs? | lanes = roles/teams, gateways = decisions | bands (lane per role) or sequence |
| | Flowchart / decision tree | What happens when? | one start, decisions labelled yes/no | flow / tree |
| | Sequence | Who calls whom, in what order? | lifelines, numbered messages, frames for alt/loop | sequence (access-sequence) |
| | State machine | Which states and transitions? | states + labelled transitions | flow |
| | Value stream / journey | Where is time/value lost? | stages left->right, metrics under each | flow / tiles |
| Teams + org | Org chart | Who reports to whom? | tree top-down | tree |
| | Team Topologies | How do teams interact (collab / XaaS / facilitation)? | stream-aligned, platform, enabling, complicated-subsystem; flow of change left->right | flow + edge kinds control/access |
| | Ownership / people matrix | Who owns, does, is consulted, is informed? Which role gives the go or no-go? | one owner per row; cells in words (owns, does, owns and does, consulted, informed), never bare R/A/C/I; a design's people view has a Data architect column | matrix (platform-ownership) |
| | Stakeholder map | Who to manage closely? | power x interest 2x2 | tiles (4 groups) |
| Enterprise (TOGAF / ArchiMate / BIAN) | Layered view | How business, application, technology align? | lanes business / application / technology | bands |
| | Capability map / BIAN service landscape | What can we do, where are the gaps? | areas -> domains -> capability tiles, heat by maturity | tiles (initiative-map) |
| | Application cooperation | Which apps exchange which data? | app boxes, data-flow arrows | flow |
| | Application portfolio (TIME) | Tolerate / Invest / Migrate / Eliminate | 2x2 | tiles |
| | Roadmap / plateau + gap | What changes when? | now-next-later or dated bars, milestones | timeline (initiative-timeline) |
| Delivery | Gantt / roadmap | When, in which lane? | lanes, bars, diamonds, today line | timeline |
| | Dependency graph / critical path | What blocks what? | arrows = "blocks", critical path focus | flow |
| | Risk heatmap | Which risks matter most? | likelihood x impact | matrix (cells = risk ids) |
| | Wardley map | What to build vs buy? | value chain x evolution | tiles (cheap) or page custom |
| Quantitative | KPI tiles, trends, sankey (cost/volume), treemap (cost) | How much, how fast, where does it go? | number + source line | Data type / dataviz skill |

Giant diagrams: one source spec, overview first (groups collapsed), zoom per group, details on demand; page = semantic zoom + minimap + search + tour; Docs/Slides = `views()` auto split (<= 14 per widget, <= 10 per slide). Motion: entrance staged by column (<= ~1.2 s), one pulse per directed edge (source -> target, same for every kind; paused off-screen, by the motion toggle and under reduced motion), tour transitions slow-in/slow-out ~0.6 s; no continuous motion in Slides. Every figure ends with its reading key (type, how to read, what it represents).

## Engine chooser (generated from diagram_catalog.py; kb_visual_pick ranks these)

| visual | answers | use for | avoid | spec |
|---|---|---|---|---|
| stat | one headline number and its change | a single KPI, a count that matters today, a date | several numbers to compare (use a bar chart) | stat tile (HTML, not a chart) |
| c4-context | who and what sits around our system, and the boundary | first view for a new audience; scope; integrations | internal components (use a container/flow view) | layout flow, kinds person/platform/external/source, one boundary group |
| flow | how the parts connect and where data or work moves | container view, pipelines, lineage, integrations end to end | more than ~25 boxes in one view (split: overview + zoom views) | layout flow (columns), kinds by layer, labelled edges |
| layers | which layer does what, and the one-way rules between layers | medallion (bronze/silver/gold), ArchiMate business/application/technology, tiers | time order (use a process or timeline) | layout bands (one lane per layer) |
| cloud | where things run: accounts, regions, networks | deployment, cost or security reviews, cloud topology | business audiences (use context or layers) | layout flow + nested groups (cloud > account > region > VPC > subnet) + cloud icons |
| network | which connection is allowed, on which port and path | firewall/DNS/private-link requests, source connectivity, access tickets | logical data flow (use flow) | same as cloud, edges labelled with protocol and port |
| capability | what we have, grouped, and where the gaps are | capability maps, source landscapes, BIAN service domains, coverage | flows and dependencies (use flow) | layout tiles (groups of tiles) |
| zones | what data may go where, and where it is stopped | PII by layer, security zones, access model | - | layout flow with control edges and zone kinds |
| process | the steps, in order, and who owns each | standard process, onboarding, runbook, how-to | many actors exchanging messages (use sequence) | layout flow, numbered step nodes, one row |
| sequence | who talks to whom, in what order | approvals, access requests, API calls, hand-offs | more than ~7 actors (split) | type sequence |
| state | the statuses a thing goes through and what moves it | ticket lifecycle, data quality status, release states | work by owner (use kanban) | type state |
| er | which entities exist, their keys and how they relate | data models, gold design, configs, contracts | data movement (use flow) | type er |
| timeline | phases and milestones over months | roadmap with dates, plan for executives | many small tasks (use gantt) | type timeline |
| gantt | which task runs when, what is due and what depends on what | deadlines, sprint plan, task windows, dependencies | undated priorities (use roadmap) | type gantt |
| roadmap | what comes now, next and later, without exact dates | now/next/later, story maps (activities x releases), release slices | committed dates (use timeline or gantt) | type roadmap |
| kanban | what is waiting, in progress or blocked, and on whom | work by status, RAID logs (risks, actions, issues, dependencies), WIP | trend over time (use a chart) | type kanban |
| matrix | who owns, does or approves each thing | people view (owns, does, consulted, informed), ownership, CRUD, capability x system | bare R/A/C/I letters in people cells (write owns, does, consulted, informed) | type matrix |
| tree | how a whole breaks down into parts | org charts, WBS, goal/OKR trees, epic -> story decomposition | many cross-links (use flow) | type tree |
| radial | who is around one person or system, and what each relationship is for | stakeholder maps, 'who to ask for what', integration hubs | ranking people (keep it factual) | type radial |
| progress | how far each epic or workstream is, and its RAG status | status reports, steering updates, epic progress | RAG without a written rule (always state the rule) | type progress |
| chart-line | how a measure changes over time | burnup (scope vs done), cost trend, usage trend | few points or categories without order (use bars) | type chart, mode line |
| chart-bar | how quantities compare across categories or periods | throughput per week, velocity, cost per app, counts | parts of one whole with few parts (donut) or continuous trends (line) | type chart, mode bar |
| chart-area | how the mix of a total changes over time | cumulative flow (CFD), cost mix over time | more than 4 bands | type chart, mode area (stacked) |
| chart-donut | how one whole splits into a few parts | status mix, share of tickets, budget split (2 to 6 parts) | more than 6 parts or comparing wholes (use bars) | type chart, mode donut |
| heatmap | where intensity concentrates across two dimensions | deadline or capacity load per week, coverage, usage by domain x month | exact values that must be read precisely (table) | type heatmap |
| sankey | how volumes flow from one set of categories to another | tickets by epic -> month -> status, data volumes by source -> layer, cost allocation | flows without volumes (use flow) | type sankey |
| quadrant | which items fall where on two criteria | value x effort, urgency x importance, risk matrix (likelihood x impact), who acts x when | axes without a written rule | type quadrant (grid 2 or 3) |
| kpis | the few numbers that matter, with their change | first screen of a status page or deck; KPI rows | more than 6 tiles | type kpis |
| bullet | how a measure compares with its target | KPI vs target, pace needed vs actual | gauges/speedometers (bullet replaces them) | type bullet |
| burndown | how much work remains against the ideal line | sprint or release burndown, remaining tickets to a date | scope that changes a lot (use burnup) | type chart, mode line, series remaining + ideal (dash) |
| waterfall | how a start value becomes an end value, step by step | scope bridge, cost bridge, budget changes, variance | unrelated categories (use bars) | type waterfall |
| decision | which option wins on the criteria that matter | weighted decision matrix, vendor or design choices, ADR options (Harvey balls) | scores without a written basis | type decision |
| funnel | where things drop off between stages | conversion, pipeline of sources or leads, adoption | stages that are not a subset of the previous | type funnel |
| pyramid | what sits on top of what: precedence or hierarchy | rule precedence, priorities, maturity layers | sequences (use chevrons) | type pyramid |
| cycle | a loop that repeats and feeds itself | feedback loops, PDCA, flywheels, rituals | one-off processes (use chevrons) | type cycle |
| chevrons | the big phases, in order, at a glance | value chain, phases of a plan, high-level process for executives | detailed flows with branches (use flow) | type chevrons |
| venn | what two or three groups share | shared ownership, overlapping scope, capability overlap | more than 3 sets | type venn |
| fishbone | the causes behind one problem, by category | root cause analysis, post-mortems, blockers | - | type fishbone |
| iceberg | the visible result versus the hidden work under it | explaining effort to executives, hidden dependencies | - | type iceberg |
| staircase | the levels to climb and where each item stands | maturity models, stage gates, 'you are here' | - | type staircase |
| compare | what changes from before to after | as-is vs to-be, before/after a decision, old vs new plan | - | type compare |
| canvas | a structured one-page view: strengths, weaknesses, opportunities, threats or a business model | SWOT, business model canvas, lean canvas, 2x2 text grids | - | type canvas (swot | bmc | grid) |
| options | the options on the table, side by side, and what each needs | decision papers, steering asks, trade-off slides | a recommendation without the options | type options |
| mindmap | everything about one topic, grouped around it | scoping, onboarding maps, glossary maps, brainstorm results | flows and order (use chevrons or flow) | type mindmap |
| table | exact values to look up | many precise values, lists to scan | a pattern or trend (chart it) | HTML table (not a chart) |

Rules:
- One question per visual; the title states the finding, not the topic.
- Pick by the job the reader needs (pick/why), never by habit.
- Every visual gets a one-line takeaway under it and a 'why this visual' line on boards.
- At most ~12 boxes per view; bigger -> overview + one zoom per group, and the interactive page for the giant.
- Label every arrow with what moves; legend for kinds; sentence case.
- Prefer a visual to prose for sequences, structures, comparisons, trends and ownership.
- Colour is never the only code: add text, icon or shape; charts get a table view.
- Motion: entrance once, flow only on data edges, always pausable; Docs stay static.
- Team-facing labels in UK business English; a page only the owner reads may use the owner's language (`owner.language`).
