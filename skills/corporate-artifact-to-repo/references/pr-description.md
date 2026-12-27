# Pull-request description for a design (request for comments)

Title: `<TICKET>: design RFC - <design title>`

```
Ticket: <KEY> · Design version: <n> · Status: review
Page: <link to the live page> · file `<slug>-design.html` (opens with the executive summary)
Markdown (the record; comment line by line here): file `<slug>-design.md`
Release: <not needed (docs only) | needed, owner <role>>

What this design covers
<two or three lines: the source, the products or the subject, and its boundary>

Decisions to review
D1. <decision, one line>
D2. <decision, one line>

Exceptions
<rule, what instead, why, role that allowed it, end date; or "none">

Questions for reviewers
Q1. <what the author needs answered, and from which role>

How to review
- Start with the executive summary at the top of the page: one complete diagram, what is asked of whom. Read on for the detail behind a decision.
- Open the live page, or download the HTML file from this branch. Comment on the markdown and cite the decision number.
- The design is presented at the design review on <weekday date>; comments made before it are answered there.
- Go or no-go: the data architect, recorded on this pull request. The enterprise architect is mentioned for <D-numbers that touch the platform or need an Exception, or "none">.

Checks
- charter check: <passed | not run, and why> · mirror check: <passed>

Changelog entry
<the entry added to CHANGELOG.md>
```

Rules: roles, not people; no plan dates beyond the review date; no meeting links; UK business English (corporate-exec-comms).
