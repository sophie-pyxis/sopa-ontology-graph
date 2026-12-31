**English** | [Português](docs/pt/changelog.md)

# Changelog

This project follows [Semantic Versioning](https://semver.org).

## Unreleased

- `corporate-podcast`: a second open voice engine, Supertonic 3, for Portuguese and 30 other languages. English terms are said inside a Portuguese sentence with no gap (`respell`). Portuguese examples: `say.pt-BR.json`, `demo.pt-BR.md`.
- `corporate-podcast`: rules for audio that teaches and gets faster (`references/good-audio.md`): eight moves for a visual, what to teach for each kind of figure, sentences written to be reused, a check with a speech recogniser.
- `corporate-podcast`: sound at 44.1 kHz and 96 kbps, the full Supertonic model, one loudness for every sentence. The first version (24 kHz, 24 kbps) sounded muffled.
- `corporate-podcast`: on Apple chips the Portuguese voice runs on the Neural Engine (`neural_engine.py`): 52.7 minutes of speech in 172 seconds on an M4. Other computers use the CPU, with the same model.
- New skill `corporate-podcast`: a page becomes a class you can hear, with one episode per day. Open voices, recorded on your computer; the page follows the voice; a check refuses a page whose sound is behind it. Guide in [English](docs/podcast.md) and [Portuguese](docs/pt/podcast.md).
- New skill `corporate-architect-practice`: decision levels and approvers, decision records, review board, weekly rhythm, capability and stakeholder maps, a cross-domain check, influence without authority, the first 90 days.
- `decision_check.py`: checks a decision record against its level, or suggests a level. English and Portuguese headings; levels and roles can be replaced with your own.
- `decision_check.py` also advises: a decision that hedges, a reason with no business side, a request for comments without a closing date, personal data in the text. `--security` raises the suggested level.
- Eleven base books with pages, use and doubt, cited by the architect skill (`references/books.md`), and in Portuguese (`docs/pt/books.md`).
- `corporate-ontology`: one word with two meanings. `corporate-exec-comms`: ranges, baselines, targets and few scenarios.
- Privacy: the full list of places that keep a copy, for removing one thing. The earlier text missed the backups, the notes and the sources.
- Every guide in English and in Portuguese: ontology, data schema, tools, skills, neuroinclusive design, dashboards, charter, security, contributing and this changelog, in `docs/pt/`.
- Links between SOPA and the other repositories that show the same idea.
- Guide for architects ([docs/architect-practice.md](docs/architect-practice.md)), two example records and two figures, on the public page and in both READMEs.
- Skills reference grouped by purpose, with a sentence to say for each skill.
- `corporate-visuals`: a guide for pages that can also be heard (`references/narration.md`).
- Public page in English and Portuguese, with animated figures and a part where you pick a day.
- README with figures, and its Portuguese version.
- Demo: the change of builder on 30 September cites its right source, F008.

## 1.0.0

First public version.

- Memory server with 39 tools: a knowledge graph with an ontology, provenance, as-of answers and history; search by words and by meaning.
- Checks: shapes, competency questions, a design check, a check for UK business English and one for ticket titles.
- Visual engine with 45 kinds of figure, ten templates and a browser check.
- Builders for a daily panel with the mirror, a weekly brief and a leadership agenda.
- 12 skills.
- A fictional demo company, an empty workspace and a small charter.
- Manifests for the Agent Plugins standard, Claude Code, Codex and Gemini CLI.
