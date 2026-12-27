---
name: corporate-artifact-to-repo
description: "Use when the owner wants a Claude artifact kept in a repository - \"artifact to repo\", \"put this design in the repo\", \"design by pull request\", \"export the architecture\", \"design changelog\", \"levar o artefato para a repo\", \"transformar o artefato em arquivo da repo\", \"submeter o design por PR\", \"exportar a arquitetura\", \"changelog do design\" - or when an architecture page (source, products or general) is ready for review. Exports the design page (one page that opens with the executive summary) and its token-dense markdown mirror, checks that the two say the same and that the charter's design check passes, places them in the working tree and prepares the pull request. Never pushes without the owner's explicit OK."
---

# Artifact to repo

A Claude artifact is the live page; the repo holds the reviewed copy. One design becomes one design folder with its own changelog, so a reader of the repo sees what the design is, where it came from and how it changed. Names of the company, platform, people, sources and ticket keys come from the house profile (`kb_house`, or `server/house.default.json` in the plugin folder).

## Rule layers and the design contract
Read `references/rule-layers.md` first. In short:
- **Order of rules:** charter -> the platform's ADRs, standards and working agreement -> the house rules of this plugin. A lower layer adds or tightens and never contradicts; a contradiction is settled by the upper layer or by an Exception with an end date, recorded in the design under Risks.
- **House rules stay law here:** executive communication (corporate-exec-comms), the visual standard and many figures of different kinds (corporate-visuals, corporate-architecture-diagrams, page-skin), the data architect named as a role, finished-work vocabulary.
- **One page per design in the repo.** The executive view is the opening of that page (the executive summary, with its one complete diagram, two at most).
- **Shared with the team: three separate artifacts:** (1) the executive view, in English, with a language toggle when the readers need one; (2) the complete design; (3) the markdown mirror on its own page. Each links the other two and all three carry the same version. The executive view is cut from the complete design and adds nothing. Never pack them as files inside one artifact: readers do not find them.
- **Artifact first, markdown its mirror.** Write the artifact under the visual rules; draft the markdown from it with `scripts/design_mirror.py draft`, then review it: same head, sections, numbers and changelog, token-dense. `scripts/design_mirror.py check --page ... --md ...` must pass before anything is shown as ready. In the repo both change together, and the markdown is the record.
- **Head and changelog on both:** status (`draft`, `review`, `accepted`, `retired`), owner (a role), version and updated on the page (`<meta name="design:...">` and a visible strip) and in the markdown front matter; a `Changelog` section on both, entries `- v<n> (<YYYY-MM-DD>): <what changed>`.
- **Version = a whole number from 1.** New content or a changed decision is the next number (a changed decision also needs a new go or no-go); presentation alone is not a version.
- **Sections = the charter's outline**, in this order: Purpose, Scope, Context, Design, Data handling, Alternatives, Risks, Rollout, Open questions, Changelog. The house sections are subsections under them (table in `references/rule-layers.md`).
- **Use the charter through its tools:** `kb_charter_check(text=<the markdown>)` runs `charter/check_design.py`; `ran: false` means the check was not run, and is reported in those words, never as a pass. `kb_charter_rule(name, section)` returns the current text of a principle (P1 to P8) or reference page (`design-page`): read the rule there before applying it. `kb_charter_sync` before any repo work.

## Where it goes
The layout below is the default. If the platform repo already names a home for designs, use that one and record the fact with `kb_note`.

    docs/designs/<sources|products|general>/<slug>/
      <slug>-design.html           the design page; opens with the executive summary; bytes as exported
      <slug>-design.md             its markdown mirror, the record
      <slug>-executive-view.html   optional: the two-page executive view, when the readers want it in the repo
      CHANGELOG.md    its own changelog, newest first, entries never rewritten
      design.json     provenance of each page: artifact slug, artifact version, sha256; ticket, status
      README.md       what it is, how to open it, how to propose a change

## Names: design A and B, design and executive view
Every source has two designs, each with its own page, mirror, ticket, folder and request for comments.

| | Design A | Design B |
|---|---|---|
| Covers | source to conformed | published products |
| Kind (repo folder and artifact folder) | `sources` | `products` |
| Slug | `<source>-ingestion` | `<source>-products` |
| Files | `<slug>-design.html`, `<slug>-design.md` | the same two names on its slug |
| Artifact titles | `<Source>: design A (source to conformed) - design`, `... - executive view`, `... - markdown` | `<Source>: design B (published products) - design`, `... - executive view`, `... - markdown` |
| Branch | `<TICKET>/<slug>` | `<TICKET>/<slug>` |

Example (demo company): `reefer-telemetry-ingestion` is design A of Reefer Telemetry; `reefer-telemetry-products` is its design B, which feeds the Cold Chain Report.

- The file name carries the slug, so a downloaded page still says which design it is. A page is never named `index.html`.
- All pages of a design share one version, one `CHANGELOG.md` and one `design.json`: the executive view is cut from the design, so a change to one is a version of both.
- Artifacts are kept apart by kind in private folders: `Architecture / Sources`, `Architecture / Products`, `Architecture / General`; leadership pages and the personal panel never sit with them. Moving an artifact to a private folder never changes who can open it.
- A general design (kind `general`) has a slug that names the subject.

## The executive view
- Two pages when printed to A4, and never more: page one is the text, page two the diagram with the risks under it. Print to PDF and count the pages before publishing.
- **One complete diagram, two at most**: the whole architecture on one page, cut from the design (`fig-whole`); the second, when the reader needs the state, is where it stands (`fig-situation`). No small figures.
- **Written for the enterprise architect**, who reviews at a high level. The page answers that reader's questions in order, and each answer is one glance long:
  1. *What is it, and where does it stop?* The design in one sentence, two or three sentences of context, where it stands, and what a separate design covers.
  2. *What am I asked for?* One card for the data architect's go or no-go and one for the enterprise architect. When nothing waits for a ruling, the card says so in those words.
  3. *What was decided?* Every numbered decision in one line, grouped by theme, with the design's own numbers. Decisions are written as decided, never as proposals or questions.
  4. *Does it follow the platform?* **Fits the platform**: four to six rules this reader checks first, each with how the design meets it and its source (a charter principle or an ADR), and the count of rules checked. Usual ones: how data is captured, zones and environments, sensitive data by layer, ownership, cost. Required: the script refuses a spec without it.
  5. *Where does it leave the usual route?* The recorded Exception (status, rule, instead, why, end date) and each place the design touches or changes the platform. An Exception already decided says which role decided it and when.
  6. *What else was weighed?* **Weighed and set aside**: three or four alternatives, each with the reason in a clause.
  7. *What does it depend on?* The named inputs grouped by supplier, and the four or five risks that set the pace with their mitigations.
  8. *Who?* The roles line, naming the data architect.
- **Vocabulary: finished work, awaiting sign-off.** A design that goes to the team is complete, and every page says so. Status `review` reads as "final, ready for sign-off"; "decisions taken" (never "proposed"); "raise an exception by decision number" (never "please review and comment"); "execution inputs" (they release build steps and change no decision); "delivery risks and their mitigations". Never write "accepted" before the go is recorded on the pull request: after it, status `accepted`.
- Nothing on the page reads as open: no question, no "to be decided", no "proposed". What the record does not hold is a named input with a supplier and a default.
- It adds nothing to the design. Each line shortens a line of the design; a fact that is not in the design goes into the design first. Where the two differ, the design is the record.
- Build it with `scripts/executive_view.py --design <design page> --spec <spec.json> --out <slug>-executive-view.html`: the script cuts the diagrams from the design page by figure id, so they cannot drift, lays the page out for screen and print, animates the arrows and refuses a third diagram, a missing data architect or a fourth call. Its docstring gives the spec. Keep the spec beside the export (`executive.json` in the work folder).
- Publish it as its own artifact, titled as in the table, in the same private folder as the design. A new artifact starts private: remind the owner to share it like the design.

## Steps
1. **Read the artifacts.** `read_artifact` for the design page and for its executive view; `list_files` and `read_file` for any other file. Keep the version id. Export only architecture pages; never the personal panel, a page with readings of people, or the weekly page.
2. **Review before export.** The page must already follow the architecture rules (corporate-architecture-diagrams, corporate-exec-comms): roles, not people, in body and figures; the data architect named as a role (roles line "Data architect and author of this design: <name>", its own column in the people view, the asks, the decisions); people-view cells in words (owns, does, owns and does, consulted, informed), never bare R/A/C/I; no bare `<placeholder>` (a missing value is a named input chip with a legend); the author in the third person by title; no plan dates (the charter asks for two dates, and they stay: the end of an Exception and the date of an open question), no card-request process; a contract view of who does what by role. Validate with the `corporate-standards` skill and cite the rules. Fix the artifact first; the repo copy is never edited by hand.
3. **Pick the version.** A whole number: first export = 1; new content or a changed decision = the next number (a changed decision needs a new go or no-go); wording or visuals alone = no new version. Read the folder's current `CHANGELOG.md` from the repo if it exists.
4. **Build the folder.** Draft and check the mirror (`scripts/design_mirror.py`). Then run `scripts/artifact_to_repo.py` (in this skill's folder) with `--html` (the design page), `--markdown` (the mirror), `--out <work dir>`, `--slug`, `--title`, `--kind`, `--version`, `--status`, `--ticket`, `--artifact-slug`, `--artifact-version`, `--artifact-url`, one `--change` per changelog line (`Added:`, `Changed:`, `Removed:`, `Fixed:`, `Decided:`), `--changelog <current file>` on a re-export, and `--forbid "<term>"` for any name or term that must not appear. When the executive view also goes to the repo, add `--executive-html` and its three `--executive-artifact-*` values. It blocks on an external script, a meeting link, a share key, a credential, a statement of work, a forbidden term, a broken mirror or a failed charter check, and warns on a charter check that did not run, first-person wording, external resources, size, a page that never names the data architect, and the wording "enterprise architect (approval)". Fix every block in the artifact and export again.
5. **Show the owner**, in their language: the files and sizes, the changelog entry, each warning, and whether the charter check ran. Wait for their OK before touching the repo.
6. **Place the files.** Copy the built folder into `docs/designs/<kind>/<slug>/` of the owner's local clone. Read the repo as it is on disk.
7. **Git, only when the owner asks**, with a clean tree: branch `<TICKET>/<slug>` from the current main, one `docs` commit with the ticket in it. Never commit to main, never merge.
8. **Push and pull request only with the owner's explicit OK.** One pull request per design. Write the description from `references/pr-description.md`: the decisions to review, numbered, so a comment can cite the number.
9. **The review.** Reviewers comment on the pull request. The data architect writes go or no-go on it at the design review. The enterprise architect rules on Exceptions.
10. **At the go.** Apply the agreed changes to the artifact, set its status to `accepted`, then run steps 3 and 4 again with `--status accepted`. If the review changed content, that is the next version, with a `Decided:` line that names the review and the pull request; if only the status changed, keep the version and give `--changelog` with no `--change`: the changelog stays as it is and the page, the mirror and `design.json` carry the new status. Commit to the same pull request, so `main` only ever holds accepted versions. A person merges; Claude never merges. Then snapshot with `kb_artifact_put` and add a fact with the repo path and version.

## Working in the platform repo
- The rules of record are the repo's own: its working agreement, runbooks and ADRs, under the charter. `references/working-agreement-addition.md` is a template for a section on designs (how one is proposed, reviewed and changed); until the team merges it, it is a proposal.
- **A source:** design A is agreed before the build starts; design B before the products are built.
- **A change to an accepted design:** raised on the build ticket with the data architect mentioned; answered there; recorded in the design by pull request with a changelog entry. A changed decision = the next version, a new request for comments, a new review.
- **Not in the repo:** plans, epics, hours, dates and names of owners (the tracker holds them).

## Before a merge or a tag
Check what a merge or a tag triggers in this repo before you do either, and say it in one line in the pull request. A design's version lives in its front matter, `CHANGELOG.md` and `design.json`, not in a git tag.

## Changelog rules
- One file per design, beside the page: `CHANGELOG.md`. Newest first. One entry per version taken into the repo, with its date, status, ticket and artifact version.
- An entry is never rewritten or removed. A correction is a new entry.
- Lines say what changed for the reader of the design, in plain UK English, and cite the decision or ticket when one exists. No names of people; roles only.

## Before a pull request and before a merge
- **Before opening a pull request:** cut the branch from fresh `main`. State in the description whether a release is needed and who owns it (`Release: not needed (docs only)` or `Release: needed, owner <role>`).
- **Before the owner merges:** read the state of main's newest pipeline run and tell them in three lines: its state, who owns it, and whether this merge would get in the way of someone else's release. If it would, draft the message that asks that person first.
- **After the merge:** follow the run until it ends and tell the owner the result.
- **Never merge, never release.** Both are a person's action.

## Never
Secrets, credentials, meeting links or passcodes, share keys, commercial terms, staffing, personal or health data, readings of people. No remote address with a token in it. No push, merge or pull request without the owner's OK in the chat.
