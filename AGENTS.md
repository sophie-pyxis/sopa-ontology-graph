# SOPA Ontology Graph: notes for an assistant

This plugin gives you a local memory (`kb_*` tools, MCP server `sopa`) and 13 skills in `skills/`.

## Using it

1. When a request touches the user's work, call `kb_context(topic)` or `kb_graph(question)` before you answer.
2. Cite the id behind a statement: `FT-045`, `DEC-005`, `ADR-0004`.
3. Mark an inference as an inference, with its confidence. Name what is ambiguous. Give one next step. Use absolute dates.
4. Write a fact only when the user confirmed it: `kb_fact_put(key, text, refs)`. Never store secrets or health details.
5. Names come from `kb_house`. When it says `demo: true`, the company and its people are fictional: say so.
6. Results marked personal are for the user only.

## Changing it

- `server/`: the engine. `kb.py` is the MCP server, `graph.py` the knowledge graph, `diagram*.py` the figures, `house.py` the names.
- `dashboard/`: the page builders. `demo/`: the fictional company. `templates/`: an empty start. `charter/`: the rules.
- `skills/corporate-architect-practice/`: the decision levels are in `references/decisions.md` and in `scripts/decision_check.py`; change both together.
- Tests: `python3 server/selftest.py` (5 seconds at most) and `python3 server/mcp_smoke.py`.
- After a change to a tool description or a skill's front matter: `python3 scripts/build_docs.py`.
- Never write a real company, person, ticket or link into this repository.
