# SOPA Ontology Graph

**A local memory for your work that can say where a fact came from, since when it holds, and what it replaced.**

SOPA stands for **S**hape-validated **O**ntology with **P**rovenance and **A**s-of facts:

| Letter | What it means | What you get |
|---|---|---|
| **S**hape-validated | the graph is checked against rules, such as "one current role per person" | mistakes are listed, not hidden |
| **O**ntology | people, sources, decisions and rules have types and typed relations | "who builds this?" is a lookup, not a guess |
| **P**rovenance | every fact names its source | you can open the meeting or record behind an answer |
| **A**s-of facts | every fact has a date, and a replaced fact stays as history | "what did we believe on 20 September?" has an answer |

It runs on your machine as an MCP server. It also brings a visual engine (45 kinds of figure), builders for a daily panel, a weekly brief and a leadership agenda, and 12 skills.

> **The demo company is fictional.** Quillhaven Logistics, its platform TIDE, the people and all events are invented.

```mermaid
flowchart LR
  subgraph W[Your workspace: plain files]
    S[Sources<br/>meetings, messages, notes]
    D[Decisions, ADRs, designs]
  end
  C[Charter<br/>the rules that win]
  subgraph M[SOPA server, on your machine]
    G[Knowledge graph<br/>facts, relations, history]
    I[Search index<br/>words and meaning]
    X[Ontology<br/>types, shapes, questions]
  end
  L[Your assistant<br/>any MCP client]
  P[Panel, weekly brief,<br/>diagrams]
  S --> I
  D --> I
  C --> I
  X -- checks --> G
  L -- asks --> G
  L -- asks --> I
  L -- writes a fact with its source --> G
  G --> P
```

## Install

You need [uv](https://docs.astral.sh/uv/getting-started/installation/) on your PATH. It fetches Python and the libraries by itself. The page builders and the closed-artifact hook also use `python3` (3.11 or newer).

| Client | Command | Status |
|---|---|---|
| Any tool the Agent Plugins CLI finds (Claude Code, Codex, VS Code and others) | `npx plugins add sophie-pyxis/sopa-ontology-graph` | **tested** for Claude Code and Codex. VS Code: the plugin was registered, VS Code itself was not opened |
| Claude Code | `claude plugin install sopa-ontology-graph --marketplace sophie-pyxis/sopa-ontology-graph` | **tested**: the server connected |
| Codex | `codex plugin marketplace add sophie-pyxis/sopa-ontology-graph && codex plugin add sopa-ontology-graph@sopa` | **tested**: installed and the server listed; no chat was run |
| Gemini CLI | `gemini extensions install https://github.com/sophie-pyxis/sopa-ontology-graph` | **tested**: the server connected, 12 skills listed |
| Any other MCP client | the configuration below | **tested** with a scripted MCP client that calls all 39 tools; no other app was tried |

"Tested" means: installed on macOS from a local copy of this repository, with Claude Code 2.1.358, Codex 0.180.0, Gemini CLI 0.74.1 and the `plugins` CLI 1.3.10. **Not tested:** Windows, Linux, and the desktop apps of these clients.

**Any other MCP client.** Clone the repository, then add this server. Put your own path in:

```json
{
  "mcpServers": {
    "sopa": {
      "command": "uv",
      "args": ["run", "--quiet", "--script", "/path/to/sopa-ontology-graph/server/kb.py", "serve"]
    }
  }
}
```

This gives you the tools. The skills are plain folders in `skills/`: copy them to where your client looks for skills.

**First start.** The server copies the demo to `~/.sopa/workspace` and downloads an embedding model of about 220 MB in the background. Answers work before the download ends; search by meaning joins when it is ready. Set `SOPA_NO_EMBED=1` to skip the model.

## Five minutes with the demo

The demo reads as if today were Friday 17 October 2025. Ask your assistant these, in order:

1. **"Who builds Customs Gateway, and who built it on 20 September?"** Mei Tanaka today, Owen Baptiste then. The old relation was ended, not deleted.
2. **"When does the pilot open? What was it before?"** 8 December 2025. It was 24 November, until decision DEC-005.
3. **"Why did the reefer readings change from a stream to files?"** The answer cites ADR-0004 and the cost note F011.
4. **"What could move the opening date?"** You get an inference, marked INFERRED, with the facts it rests on and a confidence of 0.7.
5. **"Draw the initiative map."** `kb_diagram` renders it as an interactive page.
6. **"Check the memory."** `kb_check` reports 0 errors, then answers its own list of questions.

## Start your own memory

```bash
uv run --script server/kb.py init --empty
```

The first run writes `~/.sopa/house.json`. Put your names in it: company, platform, people, sources. Run the same command again and it builds an empty workspace. Then restart your client. Nothing that exists is written over, and the demo stays where it is.

## Read more

| Page | Answers |
|---|---|
| [Ontology](docs/ontology.md) | What types, relations, layers and shapes are there? |
| [Data schema](docs/data-schema.md) | What is in each file? |
| [Tools](docs/tools.md) | What can the server do? |
| [Skills](docs/skills.md) | What do the 12 skills do? |
| [Neuroinclusive design](docs/neuroinclusive-design.md) | Why does it write the way it does? |
| [Privacy](docs/privacy.md) | What leaves my machine? |
| [Contributing](CONTRIBUTING.md) | How do I change it? |
| [Security](SECURITY.md) | How do I report a problem? |

## Licence

MIT for the code and text: [LICENSE](LICENSE). Icons and trademarks: [NOTICE](NOTICE). AWS icons are not included; `python3 scripts/fetch_aws_icons.py` gets them from AWS if you want them.
