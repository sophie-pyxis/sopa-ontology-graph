---
name: "corporate-artifact-standard"
description: "Use whenever creating or revising any artifact for work (doc, deck, page, dashboard, diagram, design, brief, team message), or when asked to make one clearer or better looking: dark theme, polished visuals (C4, TOGAF, BIAN, infographics), executive-first content, principal-level architecture, plain business English."
---

# Artifact standard

Applies to every artifact: Docs, Slides, Design, pages, dashboards, whiteboards, diagrams, briefs, team messages. Names of the company, platform, people and sources come from the house profile (`kb_house`, or `server/house.default.json` in the plugin folder).

## Language
- Artifacts and team messages: UK business English in the executive register, not simplified (follow the `corporate-exec-comms` skill; check with `kb_comms_check`). Chat with the owner: their language (`owner.language` in the house profile).
- Team messages always open with `[Topic] - Action required`.
- Data and notes: token-dense English (one-line cards, ASCII operators). Artifacts: clarity comes from structure (answer first, one idea per sentence), not from simpler words; split sentences past ~38 words.

## 1. Dark theme, always
- Dark backgrounds, high-contrast text (WCAG AA), one accent family; never light as the default.
- If the artifact type offers a theme or design system, pick its dark option; otherwise set dark CSS variables.
- Dark surfaces need larger type: light-on-dark is read less accurately than dark-on-light, and the gap grows as type shrinks (Piepenbrock 2014; Dobres et al. 2017). House threshold: body text >= 16 px, nothing meant to be read under 12 px. Never shrink text to fit; split the content.

## 2. Beautiful and pleasant
- Generous spacing, clear type scale, aligned grid, consistent icons; one idea per slide or section; no clutter.
- Before shipping, render it and look (artifact emulator or screenshot): fix overlaps, clipping, low contrast, orphan lines.

## 3. Visual first
Pick the view the reader's decision needs (`kb_visual_pick`); every visual gets a one-line takeaway and a reading key in smaller text (visual type + what it represents). The title states the finding and its key number is repeated on the mark it belongs to: readers look longest at titles and recall what they say (Borkin et al. 2016). Compare on position or length before area, angle or colour (Franconeri et al. 2021).
- **C4:** context (people and systems around ours), container (deployables + data stores), component (inside one container).
- **TOGAF:** business capability map, value stream, application / data / technology views, baseline -> target gap analysis, building blocks.
- **BIAN:** service landscape and service domains when mapping financial-services capabilities (customer, billing, payments, risk); map only where they fit.
- **Data:** lineage source -> bronze -> silver -> intermediate -> gold -> consumer; access model; sensitive data by layer.
- **Flows and plans:** sequence, state, swimlanes (who does what), roadmap or timeline w/ gates, 2x2, funnel, driver tree.
- **Infographics and interactive visualizers** (filters, toggles, hover detail) when the reader explores numbers or options.
- **Illustrative images:** original SVG illustrations or the artifact type's licensed library; never copyrighted, branded or real-person imagery.

## 4. Content: executive first, then the views the subject needs
1. **Executive layer** (first screen): context in 2-3 lines -> the decision or ask -> impact (cost, risk, dates) -> what we need from whom, by when. A likelihood word carries a number ("likely, about 70%"); a RAG colour names its criterion and the measure behind it (Budescu et al. 2014; Keil et al. 2014).
2. **Architecture layer**, at principal data + enterprise architect depth:
   - options w/ trade-offs (solves / worsens / when to change);
   - NFRs: cost, security, sensitive data, freshness, scale, operability;
   - failure modes, migration path, risks w/ mitigations, open questions w/ owners.
   - Then alternate the other views the subject needs (engineering and code, projects/delivery, security, operations, cost), each with its own takeaway line.
3. **Conformance:** validate w/ the `corporate-standards` skill (charter, ADRs, working agreement); cite the principle and the ADR number; propose Exceptions explicitly.
4. **Facts** from the sopa memory (`kb_context`, `kb_facts`): newest wins, sourced (Fxxx, DEC-xxx, ADR-xxxx, FT-xxx); inference marked as such.

## 5. After publishing
- Snapshot it into memory: `kb_artifact_put(ART-xx | url, markdown, version)`; a new artifact also passes `title` and `url`.
- Tell the owner, in their language: one line on what was built and changed; the artifact card carries the link.
