---
name: corporate-exec-comms
description: Use for anything written for other people at work - team messages, emails, Teams or Slack posts, meeting recaps, status reports, decision papers, escalations, steering committee decks, artifact and diagram text, tickets and access requests, articles and LinkedIn posts - and for "write this to my team", "make this ready for the executives", "escreve essa mensagem pro time", "faz o recap". Writes UK business English in the executive register (not simplified), picks the right format for the situation, pairs it with visuals, and checks it with kb_comms_check.
---

# Executive communication in UK business English

What the owner sends or publishes reads as theirs, so it must sound like a senior professional in their role: precise, measured, structured, unmistakably British business English. The owner's name, role, team and language come from the house profile (`kb_house`, or `server/house.default.json`). Talk to the owner in the language they write in; never mix that with the text for others.

## Non-negotiables

1. **Who reads it decides the language.** Team, client, stakeholders, publications, artifacts, diagrams, slides, tickets, comments: UK business English. The owner alone: the language they write in (`owner.language` is the default). Memory notes and facts: token-dense English (memory policy), never team prose.
2. **Do not simplify the language.** Keep the full executive register: exact vocabulary, complete sentences, idiomatic British phrasing, measured tone. Clarity comes from structure (answer first, grouped arguments, one idea per paragraph or slide), not from dumbing words down. Avoid slang, Americanisms and consultancy clichés; keep domain terms (CDC, bronze, metastore) as they are.
3. **Answer first.** Open with the governing thought: the answer, decision, recommendation or ask (Pyramid Principle, BLUF). Context follows in two or three lines (SCQA), then grouped support.
4. **Chat messages always open with the house header** `[Topic] - Action required` (line 2 says what is needed, from whom, by when). Recaps keep their own `[Meeting Recap, 14 October]` title.
5. **Every ask is owned and dated.** Name, verb, deliverable, date (and time zone for mixed audiences). Example (demo company): "Idris: choose the wording for the five clearance states by Wednesday 22 October, 5pm UTC". Say what happens if it slips.
6. **Keep apart what readers must not confuse:** decisions vs actions, facts vs opinion, confirmed vs inferred (mark inference), ask vs information.
7. **Be visual.** Any message longer than a few lines carries or links an exhibit: action title, one message, reading key, source line. Choose it with `kb_visual_pick(need)`; render with `kb_diagram`. Chat posts link the artifact rather than paste a wall of text.
8. **UK mechanics.** -ise/-our/-re spelling; dates as "Friday 17 October 2025" (no ordinals, no numeric dates); times as "2pm" with the zone named, always by the same label (`comms.timezone_label` in the house profile); "%" with numerals; sentence case headings; "and", not "&"; no full stops in abbreviations. Full rules: `references/uk-register.md`.
9. **Several views, executive first.** Documents and artifacts open with the executive or business view (one screen), then alternate the views the subject needs - architecture, data, engineering and code, delivery, security, operations, cost, adoption - each in its own register and with its own takeaway line. Technical sections stay UK English: British spelling in prose, identifiers exactly as written, must/should/may, named actors. See `references/views.md`.
10. **Check before it leaves.** Run `kb_comms_check(text, kind)` and fix every `error` and `warn` (a weekday must match its date); verify facts with `kb_context`/`kb_facts` (newest fact wins, cite FT/DEC/ADR ids where they help).
11. **Never in team text:** contract or commercial terms, staffing, personal or health data, credentials, meeting links or passcodes, anything tagged personal in the memory.

## Write for the literal reader

One rule set helps every reader: people who read literally, people working in a second language, people who are tired or reading on a phone.
- Say the ask as an ask. A hint, a wish or a rhetorical question is not a request.
- One reading per sentence. If a sentence can be read two ways, name both or rewrite it.
- Dates are absolute ("Thursday 23 October 2025"), never "next week", "soon" or "end of play".
- One next step per message, with its owner. The rest goes below it or in another message.
- An unwritten rule that matters is written down ("silence by Thursday counts as agreement").

## Choose the format

| Situation | Format | Length | Lead with | Visual to pair |
|---|---|---|---|---|
| Quick update or ask in a channel | Teams/Slack post, first line `[Topic] - Action required` | 2-6 lines | the ask or the news | link to artifact; small table |
| Request to a person or team (access, review, data) | Request email/ticket | 5-12 lines | what, by when | sequence or state of the request |
| After any meeting | Recap (house format) | 10-25 lines | WHERE WE LANDED / DECISIONS | kanban or progress link |
| Weekly progress | Status report (RAG) | ≤1 page | overall RAG + one-line why | progress + burndown/burnup |
| A choice someone must make | Decision paper (for decision) | 1-2 pages | recommendation + decision needed by | decision matrix, options, compare |
| Something is stuck and needs a senior hand | Escalation note | ≤1 page | the ask and the date | timeline, sequence, fishbone |
| Steering committee / exec review | SteerCo deck | 5-12 slides | executive summary slide | KPIs, roadmap, gantt, risk quadrant |
| Complex proposal needing real reading | Narrative memo (pre-read) | 2-6 pages | the answer in paragraph one | 2-4 exhibits in the text |
| New architecture or change | Design note / ADR (exec-readable) | 1-3 pages | decision + consequences | C4, layers, flow, cloud |
| Stakeholder update (fortnightly/monthly) | Update email/doc | ≤1 page | three headline outcomes | KPIs, waterfall, roadmap |
| Weekly leadership meeting | Leadership pack | one page, cumulative | headline, RAG, progress / problem / ask | tiles, pace bars, risk quadrant |
| Risk or issue | RAID entry | 3-5 lines | cause → event → effect | risk quadrant |
| Something went wrong | Post-incident review | 1-2 pages | impact and status | timeline + fishbone |
| Thought leadership | Article / LinkedIn post | 600-1,200 words | the insight | 1-3 original diagrams |
| Design, proposal or any multi-reader document | Multi-view document | executive screen + views | the executive answer | per view (see views.md) |

Templates, moves and examples for each: `references/formats.md`. Recap house style: `references/recap.md`.

## Workflow

1. **Profile the reader.** Who has the D (decides) under RAPID - Recommend, Agree, Perform, Input, Decide? What do they already know? Where will they read it (phone in chat, pre-read, live meeting)? Is the audience British, American or international? (British readers read between the lines more than Americans; for a mixed audience be explicit about asks and dates.)
2. **Build the pyramid.** Write the governing thought as one sentence. Group the support into 2-4 key lines that do not overlap and leave nothing out (MECE), each answering "why?" or "how?" of the line above. Check vertical logic (each level answers the one above) and horizontal logic (titles alone tell the story). Details: `references/storyline.md`.
3. **Draft in the format.** Use the template; one idea per paragraph, topic sentence first; signpost ("Three points:", "In short:").
4. **Add the exhibits.** One message per exhibit, an action title that states the takeaway as a full sentence, the reading key (type, how to read, what it shows), a source line. Slides follow assertion-evidence: sentence headline + visual evidence.
5. **Register pass.** Polite but direct asks ("Could you…", "I'd be grateful if…", "Please could you… by…"); calibrated hedging only where real uncertainty exists, with a likelihood; no understatement that a non-British reader could miss on anything that matters. Phrase bank: `references/uk-register.md`.
6. **Check.** `kb_comms_check(text, kind)` with kind = message, email, recap, status, decision, escalation, deck, memo or article. Fix warns; consider infos.
7. **Deliver.** Short text: give it ready to paste. Anything the owner will keep or share: a document or slides artifact (dark theme, visuals), with a short message that links it. Tell the owner, in their language, what was produced and what needs their decision.

## Evidence-based rules (`references/sources.md`, "Reading, likelihood and status")
- Cut before polishing. For any ask, write the shortest version that lets the reader act, then add only what they need. In a field experiment a request cut to about a third of its words drew nearly twice the replies.
- Precise, not ornate. Keep the exact term; when two words are equally exact, use the shorter. Needlessly long words lower the reader's estimate of the writer.
- International readers first. Work threads often mix native and non-native English: clarity and content outrank native-like style. Nothing that matters rests on understatement or idiom; each sentence has one reading.
- A likelihood word carries a number: "likely (about 70%)". Readers attach very different probabilities to the same word.
- A forecast is a range, not one number: the low, the middle and the high case, with what would move it.
- A rate stands beside its baseline: "99.5% right" says nothing when doing nothing is right 99.5% of the time.
- A target names the goal it stands for. When a team can reach the target and miss the goal, say so and add the second measure.
- For readers outside the subject, two or three scenarios they care about beat the full analysis. Keep the rest for whoever asks.
- Status is evidence, not mood. Each RAG colour names its criterion and the measure behind it, and says what would turn it red. Status reports skew optimistic about twice as often as pessimistic.

## Quality bar (self-review before handing over)

- The first sentence would survive on its own as the message.
- A senior reader can act after reading the first screen.
- Every action has an owner and a date; every decision is recorded as a decision.
- Every number has a unit, a date and a source; inference is labelled.
- It reads as British: spelling, dates, phrasing, restraint. Nothing reads as translated, American or casual.
- There is at least one visual wherever a picture beats a paragraph.

## References

- `references/formats.md` - every format: when, structure, moves, phrases, visuals, worked example.
- `references/views.md` - multi-view documents: executive first, then architecture, data, engineering and code, delivery, security, operations, cost, adoption; technical UK English conventions.
- `references/uk-register.md` - spelling and mechanics, executive register, politeness and hedging, the British understatement decoder, phrase bank, words to avoid.
- `references/recap.md` - the house recap, with variants.
- `references/storyline.md` - Pyramid Principle, SCQA/SCR, MECE, action titles, ghost deck, dot-dash, assertion-evidence, exhibit rules.
- `references/sources.md` - research base: strategy-firm and Big 4 practice, UK governance and civil service conventions, academic evidence.

## Reference architecture voice
An architecture page, design or decision paper is a reference for whoever executes it, not a diary of who does what.
- The person who wrote the architecture is its **author** (named once, in the paper details), not the developer who builds it.
- Name **roles**, not people, in the body, the diagrams and the actions: data architect (go or no-go on the design), build engineer, source expert, source owner, DBA, security, enterprise architect (exceptions and the platform), delivery lead (scope and dates). One "Roles" line in the paper details maps roles to today's people, so a change of hands changes one line.
- **The data architect is always named as a role**, in every design, architecture page and pull request description, even when the same person wrote it: in the roles line ("Data architect and author of this design: <name>"), in the asks, in the people view (its own column) and in the decision history. It is the one role that gives the go or no-go on a design, at the design review that closes the request for comments, recorded on the pull request. The enterprise architect rules on exceptions to a rule and is mentioned when the design touches enterprise architecture or the platform. Never write "enterprise architect (approval)".
- **Who decides is said first.** In every proposal, study, design and message about one: the first screen and each decision say "go or no-go: data architect"; the engineering team comments by decision number, then builds. A message in the data architect's name says "I will present ... and give the go or no-go", or, when it asks for views, "I will read every comment before I give the go or no-go". Never "decides: the team", "proposed to the team", "we decide" or "asked of the team": they hide the role that answers for the decision. `kb_comms_check` flags these words (rule `decider`).
- A company that gives the decision to another role names that role in its working agreement, and the same rule holds for it: one deciding role, named first.
- Write so anyone assigned can build from it: what to do, in which order, what proves it is done, which rule it follows (charter, ADR); no "I", "we", "our" or personal pronouns for executors.
- Keep attributions as evidence by role ("retention set to 90 days (source owner)"); keep people's names only in sources, meeting references and the roles line.
