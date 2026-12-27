# Animation by visual type

Motion is an encoding. Use it for what it explains best: direction, order, change and focus. Sources: `evidence.md`, section "Animation, by study".

## House rule: motion never stops
Every figure keeps moving after its entrance: an endless, quiet loop that suits its type. This rule wins over "nothing loops" and over the timing limits below wherever they disagree.
- The entrance still plays once, in the choreography of the family. The loop starts after it and never hides a mark: the still state stays complete and readable.
- Loop by family: arrows keep their travelling pulse; bars, lines and areas breathe (opacity 1 -> .72 -> 1, 3.6 s); boxes pass a slow wave in reading order; markers and the item in focus beat; a timeline or stepper carries a mark that travels along its line; progress bars carry a sheen; "in progress" cells move their stripes; headline numbers glow.
- Never loop the entrance itself (a bar that regrows reads as a changing quantity) and never flash.
- The motion switch and reduced-motion stop every loop.
Engine: `sopa-breathe`, `sopa-wave`, `sopa-beat` in `server/diagram.py`; the leadership page has its own (`sheen`, `stripes`, `travel`, `glow`, `ping`).

## Seven rules from the studies
1. **Direction on a line**: a mark that moves along an edge tells direction; in user studies the tapered and the animated edge representations were the ones recommended over the plain arrow. Keep every pulse the same length, and vary speed only when speed encodes something.
2. **Change between two states**: an animated transition helps people see what changed, if the graphic stays valid during the move, similar moves are grouped, occlusion is low and the move is predictable. Complex changes are staged.
3. **Pacing**: slow-in, slow-out (ease-in-out). As long as needed and no longer.
4. **Stagger by meaning, never for effect**: delaying items one by one does not help tracking and can hurt. Stage by layer, level, time or step.
5. **Time series**: a looping time animation is engaging and quick to present and leads to reading errors. Draw the line once and leave the whole trace on screen.
6. **Attention**: simple motion is noticed faster than colour or shape, even at the edge of vision, and it also distracts. One thing moves on purpose; nothing moves idly.
7. **Control**: motion that starts by itself, lasts over five seconds and sits beside other content needs a pause, stop or hide control; honour reduced-motion; no flashing.

## Engine primitives today
`draw` (a line draws from start to end), `fade`, `grow-x` / `grow-y` (a bar grows from its baseline), `rise` (an element settles into place), `pulse` (a mark travels along an edge), entrance by layer or step, the page's motion toggle, pulses paused off-screen, reduced-motion, hover lineage.
Not among the renderer's animation primitives: number count-up, particles on Sankey bands, step-through and replay controls, an animated move of a card between columns, tapered edges. Treat these as engine work, not as available effects.

## Choreography by family
| Family (types) | Motion explains | Entrance, once | Continuous | On hover or click | Never |
|---|---|---|---|---|---|
| Flow and architecture (C4, flow, layers, cloud, network, zones, process, ER) | direction and order of flow | boundaries `fade`; nodes `rise` layer by layer in reading order; then edges `draw` from source to target | `pulse` on every edge, same length and speed; line style still says the kind | the upstream and downstream path stays lit and only its pulses run | nodes that bounce; pulses at mixed speeds; edges that appear before their nodes |
| Sequence | order in time | lifelines `fade`; messages `draw` one at a time, top to bottom | none | the message and its reply light up | several messages at once |
| State | the main path | states `rise`; transitions `draw` along the happy path first, exceptions after | none, or one `pulse` pass on the current transition | outgoing transitions of the state | every transition moving |
| Tree, mind map, fishbone, capability tiles | hierarchy | root first, then one level at a time; branches `draw` parent to child | none | the branch to the root lights up | random order of leaves |
| Sankey | where volume goes | bands `grow-x` from source to target with their final width from the first frame | none today | one flow highlighted, the rest dimmed | animating the width (it reads as a changing quantity) |
| Timeline, roadmap, Gantt | sequence and duration | axis `fade`; bars `grow-x` from start date to end date in date order; dependencies `draw` after the bars; the today line `draw`s last | none | the item and what it blocks | looping; bars that slide in from the side |
| Kanban, progress, RAG | how much is where | columns `fade`; cards `rise` column by column, left to right; progress bars `grow-x` to their value; RAG marks `fade` last | none | the card's details | cards that keep moving |
| Line charts (burndown, burnup) | the trend and the gap to plan | axes `fade`; plan line `draw`; actual line `draw` left to right; end label `fade` | none | the value at the pointer | replaying in a loop; hiding earlier points |
| Bars and steps (bar, waterfall, bullet, funnel, pyramid, staircase) | size and how the total builds | all bars `grow` from the baseline in the same time, so lengths stay comparable while moving; waterfall steps in order, each starting where the last ended; bullet: target tick first, then the measure | none | the value and its source | bars growing at different speeds; growth from a non-zero base |
| KPI tiles | the headline number | tile `fade`; number `fade`; change arrow last | none | definition and source | a number that spins without ending on the exact value |
| Grids (heat map, matrix, decision matrix, options, compare) | the winning cell or option | grid `fade` by row or column in reading order; the chosen cell or option highlights last | none | row and column of the cell | cell-by-cell random stagger |
| Quadrant | where the items fall | axes and quadrant names `fade`; items `fade`; the focus item one `pulse` | none | the item's details | items flying in from outside |
| Radial, cycle, chevrons | order around a loop or along a process | `draw` clockwise from the top, or left to right in process order | cycle only: one `pulse` pass around the loop, then stop | the step's details | endless spinning |
| Venn, iceberg, canvas | parts and what is hidden | Venn: sets `fade` one by one, overlap last; iceberg: waterline, visible part, then the hidden part `rise`s; canvas: blocks `fade` in reading order | none | the part's details | parts moving after they land |

## Timing
- Simple figure: whole entrance within about 1.2 s. Complex figure: one stage per level or phase, and automatic motion ends within 5 s.
- The arrow pulse is the only motion allowed to continue; it runs under the page's motion toggle and stops off-screen.
- The still end state is complete: every label, number and legend is readable with motion off.
