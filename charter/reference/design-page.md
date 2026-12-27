# The design page

One markdown file per design. It is complete when someone who was not in the room can approve it, reject it or build it.

## Front matter

`title`, `status` (draft, review, accepted or retired), `owner` (a role, not a person), `version` (a whole number), `updated` (YYYY-MM-DD).

## Sections, in this order

1. **Purpose**: the question this design answers, in one or two sentences.
2. **Scope**: what is in and what is out.
3. **Context**: what exists today and what forces the change.
4. **Design**: the parts, what each one does, and one figure.
5. **Data handling**: personal data, access, how long data is kept, how fresh it is.
6. **Alternatives**: what else was considered and why it lost.
7. **Risks**: what may go wrong, how it would be noticed, what happens then.
8. **Rollout**: steps, and the way back from each.
9. **Open questions**: each with a role and a date.
10. **Changelog**: one line per version, newest first: `- v2 (2025-10-14): what changed`.

## Changing a page

Raise `version` by one, set `updated`, add a changelog line. An accepted page changes through review, like a new one.

## Checking a page

`python3 charter/check_design.py my-design.md` lists errors (must fix) and warnings (read and decide). A clean result means that the page is complete. It does not mean that the design is right: a person decides that.
