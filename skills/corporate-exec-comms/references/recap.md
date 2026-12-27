# The house recap

One shape for every recap, so a reader who missed the meeting finds the outcome in the first lines. It is held to UK business English. Its voice: warm at the edges, exact in the middle.

## Rules

1. **Send within 24 hours**, the same day when the work moves fast. A late recap loses its authority as the record.
2. **Bracketed title** with meeting and date, day before month: `[Design Review Recap, 14 October]`.
3. **One opening line:** "Hello all, thank you for the time today. The outcome is below." (variants: "Thank you for reviewing … today.", "Hello all, a short record of what we settled.")
4. **ALL-CAPS section headers**, plain text (bold if the channel renders it). Use only the sections the meeting produced, in this order:
   - WHERE WE LANDED (the outcome in 2-4 bullets: this is the bottom line)
   - DECISIONS (what was decided, by whom, with ids: DEC-xxx when recorded)
   - HOW WE'LL RUN… / WHAT WE MEAN BY… (process or definition agreed)
   - PRIORITIES WE HEARD (Now / Next / Later)
   - RISKS AND BLOCKERS (cause → effect, owner)
   - OTHER POINTS
   - OPEN POINTS (unresolved, with who resolves them)
   - CALENDAR (absences, holidays, key dates)
   - NEXT STEPS (one line each: `Name: action by date`)
5. **Decisions apart from actions.** A decision is a fact the team relies on; an action is a promise someone keeps.
6. **Every next step has an owner and, wherever possible, a date.** "Mei: publish the status map by Thursday 23 October". Use "(done)", "(in progress)", "(to confirm)" honestly.
7. **Name people as the team does** (first names, from the house profile). Never include contract, staffing, commercial or personal matters in a channel recap; send those privately.
8. **Close with one short, friendly line** in the sender's own voice, then their name. Vary it:
   - "Thank you all, that was a useful hour."
   - "Corrections welcome until noon tomorrow; after that this is the record."
   - "Good progress today. Enjoy the evening."
   - "Many thanks, and speak on Tuesday."
9. **Link, don't paste:** the living dashboard or the decision paper, with one line saying what to look at.
10. **Check:** `kb_comms_check(text, "recap")` must show no warns.

## Template

```
[<Meeting> Recap, <day> <Month>]
Hello all, thank you for the time today. The outcome is below.

WHERE WE LANDED
- <the outcome, as a statement>
- <the second outcome>

DECISIONS
- <decision> (<who decided>; <DEC id if recorded>)

RISKS AND BLOCKERS
- <risk as cause → effect>; <owner> is on it, next check <date>

OPEN POINTS
- <question> - <who resolves it> by <date>

NEXT STEPS
- <Name>: <action> by <day date>
- <Name>: <action> (in progress)
- All: <shared action>

<one friendly closing line>
<sender's first name>
```

## Worked example (demo company, fictional)

```
[Design Review Recap, 7 October]
Hello all, thank you for the time today. The outcome is below.

WHERE WE LANDED
- The Clearance Tracker will show five states in plain words, not the 19 codes the customs authority sends.
- A code we do not know shows as "Being checked" and raises an alert. It never disappears from the page.

DECISIONS
- Go on the design of the status map, with one change: each code keeps the date from which it is valid (Nadia).

RISKS AND BLOCKERS
- The authority publishes a new code list in November. A code added after the freeze on Friday 28 November would show as "Being checked" until the map is updated. Mei is on it, next check Tuesday 11 November.

OPEN POINTS
- The exact wording of the five states in English and Dutch - Idris resolves it by Wednesday 22 October.

NEXT STEPS
- Idris: send the wording of the five states by Wednesday 22 October
- Mei: publish the status map for comment by Friday 24 October
- Clara: put the November code list on the calendar by Thursday 16 October
- All: add missing codes to the map by Tuesday 28 October

Corrections welcome until noon tomorrow; after that this is the record.
Nadia
```

The dates in the example belong to October and November 2025. `kb_comms_check` matches a weekday without a year against the year nearest to today, so write the year when a recap is about another one.

## Variants

- **Stand-up recap** (daily or twice-weekly): WHERE WE LANDED, BLOCKERS, NEXT STEPS; 6-10 lines.
- **Roadmap or weekly review:** add PRIORITIES WE HEARD (Now / Next / Later) and HOW THE ROADMAP SEQUENCES THIS; link the gantt or roadmap.
- **Steering committee recap** (to sponsors): more formal opening ("Thank you for your time today. Below is a summary of the decisions and actions."); DECISIONS first; sign off "Kind regards, <first name>"; no colloquial flourish.
- **Client or stakeholder interview** (for example usage discovery): WHAT WE HEARD, WHAT IT MEANS FOR THE PLATFORM, NEXT STEPS; quote people sparingly and only with their consent.
