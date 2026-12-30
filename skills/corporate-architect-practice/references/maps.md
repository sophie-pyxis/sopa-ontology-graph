# Maps: capabilities and stakeholders

## Capability map
A capability is what the organisation must be able to do. A process is how. A system is with what. Map the first: it outlives the other two.

1. **Fix the frame first.** Layers (for example business, digital platform, data and AI, engineering), whether to rate maturity, whether to show systems. Changing the frame halfway throws the work away.
2. **Ask one by one, not in a workshop.** 30 to 45 minutes each: "What does your team do that would break something important if it stopped?"
3. **Rate with evidence.** From 1 (absent) to 5 (excellent). Is it documented? Is there a service target? Is it monitored? Has recovery been tested? No evidence, no rating: write "not known".
4. **Rank gaps by effect on the business,** not by technical completeness: legal risk, business risk, technical risk, then efficiency. A missing tool is not a gap if what exists does the job.
5. **Feed something with it.** Each gap goes to the roadmap, the risk register or a level 4 or 5 record. A map that feeds nothing is decoration.

Draw it with `kb_diagram` (layout `tiles`; see `corporate-visuals`). Colour means maturity and nothing else.

**Example (demo company).** The capability "tell a shipper when a berth changes" exists whatever system does it. Evidence: a published page, no service target, no tested recovery. Rating: 2. The gap goes to the risk register: "planner outage -> no berth changes shown -> shippers send lorries at the wrong time".

**One page for the directors.** The main processes, the shared data, the key technology. Its use is the debate it starts, so bring it unfinished. [B5]

**Do not plan to skip a stage.** Companies that jumped with one large system often stopped: the people could not take in so much change. Next to each gap write what it asks people to do differently. [B5]

**Look for what is kept because it was good.** Past success is a strong reason to stay still, for a team and for its supplier. [B9]

## Stakeholder map
It says who needs what from the user, and how to work with them. It is a private tool: never published, never in the graph.

| Look at | How to tell |
|---|---|
| Influence | who approves budget; who is heard before a decision |
| Interest | how many of these decisions change their work |
| Technical depth | the questions they ask |
| Openness to change | what they adopted before, and what made it work |
| Current stance | what they did, with a date. Never a label on the person |

| | High interest | Low interest |
|---|---|---|
| **High influence** | consult before deciding; involve in the standard itself | keep informed with cost, risk and roadmap |
| **Low influence** | work with them; they use the standards and know where they hurt | usual channels |

**Who really has to say yes?** Even in a large company it is often a small group. Name the roles before you prepare the case, and make the case for the whole company, not for the group. [B10]

For each person of the first row: what they have said they want, what they answer for, what helps them, what to avoid. "What they answer for" comes from their role, not from a guess about character.

**Keep it alive.** Look again once a month, and when: an unexpected invitation arrives; an expected one does not; someone changes role. Do not rest on one sponsor: at least two other areas should know the work directly.

## Speak each reader's language
| Reader | Wants | Give |
|---|---|---|
| Executive | cost, risk, date | one line and one figure |
| Engineering lead | less friction, room to choose | a template and the edges of the choice |
| Product | the user's journey, the next step | what the design makes possible, and when |
| Operations | stability | load, failure modes, who is called |
| Security and legal | exposure | data, access, evidence |

*[B…]: the book and the pages are in [books.md](books.md).*
