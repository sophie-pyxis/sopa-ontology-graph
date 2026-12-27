# Rule layers for designs

Three layers, read in this order. A lower layer may add or tighten; it never contradicts the layer above. Where it would, the upper layer holds, or the design records an Exception: a line that starts with `Exception:` under Risks, naming the rule, what is done instead, the reason, the role that allowed it and the date it ends (`charter/reference/exceptions.md`). An Exception is never written into the plugin.

| Layer | What | Where |
|---|---|---|
| 1 | The charter: principles P1 to P8 and the reference pages (design page, words for data handling, exceptions) | `charter/principles/`, `charter/reference/`, `charter/check_design.py` in the plugin folder (or the folder `SOPA_CHARTER` names) |
| 2 | The platform's own decisions and agreements: ADRs, platform standards, working agreement, with any recorded Exception | the platform repo; ADRs in `platform-repo/docs/adr` of the workspace |
| 3 | House rules of this plugin: executive communication, visual standard, many views of different kinds, people by role | the skills of this plugin |

## What each house rule is, against the charter

| House rule | Charter | Result |
|---|---|---|
| Executive communication: answer first, UK business English, owned and dated asks (corporate-exec-comms) | says what a section must contain, not how it is worded | law in house |
| Visual standard: dark theme, icons on every box, every figure animated in an endless quiet loop, arrows that never cross or sit under text, opening illustration drawn for this design (corporate-visuals, page-skin) | leaves the look open | law in house: it only tightens |
| Many figures of different kinds; `kb_view_set` plans them; the QA flags low variety | leaves the choice open | law in house |
| The data architect named as a role; roles, not people; author in the third person | asks for an owner | law in house: it only specifies |
| Finished-work vocabulary; nothing reads as open | asks for an "Open questions" section, each question with a role and a date | law in house; the section stays and says "None." when none is open |
| Executive view | asks for one design with fixed sections | the executive view is the opening of the page, inside Purpose. When the design is shared as Claude artifacts, it is also an artifact of its own, beside the design and the markdown |
| Version | a whole number, with a changelog | follow the charter. A change of content or decision is the next number; a change of presentation alone is not a version |

## The mirror: artifact first, markdown its token-dense twin

- **House order of writing:** the Claude artifact is written first, under the visual rules. The markdown is drafted from it (`scripts/design_mirror.py draft`) and reviewed. It carries the same head, sections, numbers and changelog, in token-dense English: one fact per line, telegraphic, ASCII operators, tables as rows, a figure as title + takeaway + labels.
- **One change, two files:** a pull request that changes the page also changes the markdown. The markdown is the record. `scripts/design_mirror.py check` enforces it and blocks the export.
- **The page carries the same head and changelog as the markdown:** `<meta name="design:status|owner|version|updated">` (and `design:ticket`), a visible head strip marked `data-design-head`, and a Changelog section with the same entries.
- **Two jobs:** the page is for understanding, so it draws and explains; the markdown is for checking, so no table is shortened there.
- **The charter's own check still runs:** `charter/check_design.py` on the markdown, through `kb_charter_check`. `design_mirror.py check` calls the same code. Then ask someone who did not write the page to read it once: a script cannot tell whether a sentence is true.

## Sections: the charter's outline, with the house sections under it

The names and the order are fixed. On the page each one is `<section data-chapter="<name>">`; a house section is a `<section>` with an `<h3>` inside it. In the markdown they are `##` and `###` headings.

| Section (charter) | House sections that sit under it |
|---|---|
| Purpose | executive summary (`id="exec"`): the design in one sentence; what is asked of whom; the whole design on one page; where it stands; the problem and what it costs today |
| Scope | what is in, what is out, who needs it |
| Context | the source or product as it is today; C4 context; what the platform already has |
| Design | the idea in a paragraph and a picture; one record followed from source to reader; C4 containers and components; schedule and freshness; who does what, by role; numbered decisions; fits the platform (rules checked, with sources) |
| Data handling | data model and lineage; personal data by layer (mask or restrict, in the words of `charter/reference/data-handling.md`); access; keep period; freshness |
| Alternatives | what was weighed and set aside, each with its reason |
| Risks | delivery risks with mitigations; what runs and what it costs; each `Exception:` line with its end date |
| Rollout | the build steps in order and what proves each; named inputs by supplier; the way back |
| Open questions | "None.", or each question with a role and a date, and the default that holds until then |
| Changelog | `- v<n> (YYYY-MM-DD): ...`, newest first (`id="changelog"`) |

Front matter of the markdown: `title`, `status` (draft, review, accepted or retired), `owner` (a role), `version` (a whole number), `updated` (YYYY-MM-DD). `ticket` is a house addition.

## Decision records
On the page a decision is a card with `data-choice="D3"` and `data-role="<role>"`. It holds the statement (`<p>`) and the option that lost, with the reason (`<small>Instead of: ...`). The mirror writes `- **D3. <statement>**`, then `Role: ...` and `Instead of: ...`. Any role name is fine; a person's name is not. A changed decision gets a new number and points to the one it replaces (P7).

## Reading the charter
Layer 1 is applied by running and reading the charter itself, never from memory: `kb_charter_sync` says which copy is in use and brings it up to date, `kb_charter_rule` returns the current text of a principle or reference page, `kb_charter_check` runs the check on the markdown. `ran: false` means the check was not run: report it in those words, never as a pass.
