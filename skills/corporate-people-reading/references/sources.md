# Research base

## Frameworks used
- **Four-sides model of a message** (Schulz von Thun, 1981): fact, self-disclosure, relationship, appeal. Used for tone and subtext. https://en.wikipedia.org/wiki/Four-sides_model
- **Emotion in email** (Byron, 2008, Academy of Management Review): receivers tend to read work emails as more negative or more neutral than intended; stronger with high-status senders. Used for the calibration rule. DOI 10.5465/AMR.2008.31193163
- **Egocentrism over e-mail** (Kruger, Epley, Parker, Ng, 2005): writers overestimate how well tone travels in text.
- **Integrative model of organizational trust** (Mayer, Davis, Schoorman, 1995): trustworthiness = ability, benevolence, integrity; trust = willingness to be vulnerable. Used for the trust check. https://www.jstor.org/stable/258792
- **Trust x agreement matrix** (Peter Block, The Empowered Manager): allies, opponents, bedfellows, fence-sitters, adversaries. Used for stance.
- **Political skills model** (Baddeley and James, 1987): reading the organisation x acting with integrity vs playing games; owl, fox, sheep, donkey; everyone uses all four. Used for episode style.
- **Workplace incivility** (Andersson and Pearson, 1999): low-intensity deviant behaviour with ambiguous intent. **Bullying** as a recurring pattern; **Negative Acts Questionnaire-Revised** (Einarsen, Hoel, Notelaers, 2009): work-related, person-related, physically intimidating. Used for the severity ladder.
- **Power bases** (French and Raven, 1959) and stakeholder power x interest mapping (Mendelow). Used for the power line.
- **SCARF** (Rock, 2008): status, certainty, autonomy, relatedness, fairness. Used for the motive lens.
- **Double empathy problem** (Milton, 2012): misreading between people with different communication styles runs both ways. Reason the skill reads both sides, including how the user's own messages land.
- **Attribution research**: people over-attribute others' behaviour to character and under-weight the situation. Reason the mundane hypothesis comes first.
- **The Culture Map** (Meyer, 2014): direct vs indirect negative feedback, low- vs high-context communication. Reason for the language and culture calibration.
- **Managing your boss** (Gabarro and Kotter, 1980, Harvard Business Review): the relationship upward is managed with information and reliability. Used for the unclear-request steps and the push-back format.

## Open-source projects that gave ideas
Their rules, prompts and heuristics were read; only ideas were taken and written again in this skill's own words. No code and no text was copied.

| Repository (licence) | What it is | Taken as ideas | Left out |
|---|---|---|---|
| tlennon-ie/neurodock (AGPL-3.0-or-later) | Local MCP servers for neurodivergent professionals: message decoding, tone check, rewrite, meeting brief, plus detectors for repeated questions and over-agreement | separate modes for read, pre-send check, rewrite and meeting brief; three tone axes for drafts; quotes must exist in the source or the item is dropped; named kinds of ambiguity; one next action from a closed list; the premise-upgraded-to-commitment pattern; do not raise pressure beyond the source; absolute dates; the repeated-question signal with exits and no blocking; the agreement and praise self-check | the servers, browser extension, memory graph and numeric scores; word lists as such |
| giannimassi/comm-skill (MIT) | Claude skill that calibrates a message to a named recipient before drafting | one stated goal before any draft; the register block; dated person cards with a freshness rule; the live reading overrides the card; steps for an unclear request from above; push back or absorb | DISC and attachment-style typing of people (this skill does not type personalities) |
| ayghri/i-have-adhd (MIT) | Output rules for assistants: action first, bounded steps | lists capped at five; a time estimate in minutes on the next step; plain statement of errors and of what worked; no closing recap | install hooks and plugins |
| empunkt/nd-attune (MIT) | Reply style with four dials | the short commands that change the shape of an answer | the always-on output style |
| jwynia/agent-skills, task-breakdown (no licence file seen) | Task decomposition for executive-function load | the first two-minute action when a step is hard to start | the rest: outside this skill's scope |

These projects design for specific readers. The rules taken from them (say the ask, name the ambiguity, one next step, absolute dates) help every reader, which is how this skill uses them.

## Related tools
- **NeuroDock browser extension**: the same four actions on selected text in the browser, with a local model or a cloud key. It reads the content of mail and chat sites, so on a work machine it needs the employer's approval first.
- **Goblin Tools - Judge and Formalizer** (goblin.tools): Judge reads the tone of one pasted message, Formalizer rewrites tone. Good for a quick single-message check; has no knowledge of the people, history or stakes. Paste no names or client data.
- **Community skills for stakeholder mapping and influence**: built for winning support for product initiatives, not for reading subtext or protecting the reader. Ideas reused here: power dimensions, support spectrum, a plan per blocker.

## What the model itself gets wrong
- **Sharma et al. (ICLR 2024)**, "Towards Understanding Sycophancy in Language Models", arXiv 2310.13548: assistants often concede wrongly when the user pushes back, tilt feedback toward the user's view and repeat the user's errors. Reason for the opposite-reading check, the self-check on agreement and praise, and "same evidence, same reading".
- **Xiong et al. (ICLR 2024)**, "Can LLMs Express Their Uncertainty?", arXiv 2306.13063: stated confidence is usually too high and clusters at 80-100%. Reason confidence here is defined by counted evidence, not by a stated percentage.
- **Budescu et al. (2014)**, Nature Climate Change, doi 10.1038/nclimate2194: people read the same likelihood word very differently. Reason every confidence label has a written criterion.

## Limits
Tone read from text is probabilistic. Phrase meanings vary with person, culture and context: baseline beats the table. Nothing here is legal or clinical advice.
