**English** | [Português](README.pt-BR.md)

![At night by a harbour, papers fall into a glowing pot of letter soup, and the steam becomes a constellation of linked facts](docs/img/hero.svg)

# SOPA: a memory that knows since when

A local, open-source memory for AI assistants. It can say where a fact came from, since when it holds, and what it replaced.

<!-- portfolio:top -->
[![Interactive page](https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/interactive-page.svg)](https://sophie-pyxis.github.io/sopa-ontology-graph/)
[![Em português](https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/em-portugues.svg)](https://sophie-pyxis.github.io/sopa-ontology-graph/pt/)
[![Version](https://img.shields.io/github/v/release/sophie-pyxis/sopa-ontology-graph?style=for-the-badge&label=version&labelColor=0b0a09&color=c2410c)](https://github.com/sophie-pyxis/sopa-ontology-graph/releases)
[![MIT licence](https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/mit-licence.svg)](LICENSE)

<img src="https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/divider.svg" width="100%" alt="">
<!-- /portfolio:top -->

> **Open-source project** by Sophie Pyxis. The company in the demo, Quillhaven Logistics, its platform TIDE and all its people are fictional.

**[Open the interactive page](https://sophie-pyxis.github.io/sopa-ontology-graph/)**, in English and in Portuguese: every figure, and a part where you pick a day and see what the memory knew then.

## In one minute

You ask an assistant when a project opens. It answers at once: 24 November. The date moved two weeks ago, and the answer came from an old note.

The old note is not the problem. It was right on its day. The problem is a memory that keeps sentences and loses their dates.

SOPA keeps both. A new fact closes the old one and deletes nothing. So today's question gets today's answer, and "what did we believe on 20 September?" gets the answer of that day.

![Five topics, each with an older and a newer answer; asked about 20 September, all five answers are different](docs/img/history.svg)

The name says how: **S**hape-validated **O**ntology with **P**rovenance and **A**s-of facts.

| Letter | In plain words |
|---|---|
| **S**hape-validated | The memory is checked against rules, such as "one current fact per topic". |
| **O**ntology | People, sources and decisions have types, and their relations have names. |
| **P**rovenance | Every fact names its source. Without one, it is refused. |
| **A**s-of facts | Every fact has a date, and a replaced fact stays readable. |

![One fact linked to its source, its date, the text it replaced and the check it passed](docs/img/anatomy.svg)

## Install

You need [uv](https://docs.astral.sh/uv/getting-started/installation/). It fetches Python and the libraries by itself. The page builders and one hook also use `python3`, 3.11 or newer.

```bash
npx plugins add sophie-pyxis/sopa-ontology-graph
```

That command serves Claude Code, Codex and VS Code. One client at a time:

| Client | Command | Tested on macOS, from this address |
|---|---|---|
| Claude Code | `claude plugin install sopa-ontology-graph --marketplace sophie-pyxis/sopa-ontology-graph` | yes: installed and connected |
| Codex | `codex plugin marketplace add sophie-pyxis/sopa-ontology-graph && codex plugin add sopa-ontology-graph@sopa` | yes: installed and listed; no chat was run |
| Gemini CLI | `gemini extensions install https://github.com/sophie-pyxis/sopa-ontology-graph` | yes: installed and connected |
| VS Code | `npx plugins add sophie-pyxis/sopa-ontology-graph -t vscode` | not tested: registered, VS Code was not opened |
| Any other MCP client | the configuration below | with a scripted client that calls every tool |

<details>
<summary>Configuration for any other MCP client</summary>

Clone the repository and put your own path in:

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

</details>

The first start copies the demo to `~/.sopa/workspace` and downloads an embedding model of about 220 MB in the background. Answers work before it ends. `SOPA_NO_EMBED=1` skips the model.

## Five minutes with the demo

The demo reads as if today were 17 October 2025. Ask your assistant, in this order:

1. **"Who builds Customs Gateway, and who built it on 20 September?"** Mei Tanaka now, Owen Baptiste then.
2. **"When does the pilot open? What was it before?"** 8 December 2025. It was 24 November, until decision DEC-005.
3. **"Why did the temperature readings change from a stream to files?"** The answer cites ADR-0004 and the cost note F011.
4. **"What could move the opening date?"** An inference, marked as one, with the facts it rests on and a confidence of 0.7.
5. **"Draw the initiative map."** An interactive figure.
6. **"Check the memory."** No errors, and every one of its own questions answered.
7. **"Check the record in `skills/corporate-architect-practice/examples/incomplete.md`."** Two things are missing: a second option and the cost.

To start your own memory, run this twice: the first time it writes a file for your names, the second time it builds an empty workspace.

```bash
uv run --script server/kb.py init --empty
```

## How it works

![Your files and the charter feed the graph and the index inside the SOPA server; only the answers leave your computer](docs/img/parts.svg)

![A new fact is checked, added as one line, and closes the old one](docs/img/saving.svg)

![Weights in the ranking, from the charter down to raw sources](docs/img/authority.svg)

## Written for literal readers too

Much workplace writing hides its meaning in hints. Some readers decode them without effort. Many do not: people who read literally, people working in a second language, people who are tired.

So SOPA says the request first, names what is ambiguous, uses full dates, gives one next step and marks a guess as a guess. The [nine rules](docs/neuroinclusive-design.md) are written down.

![A vague request with three open questions beside a literal one with the request, the date and the reason](docs/img/literal.svg)

## For architects: who decides, and is it written down?

Many architects must get good decisions made without giving orders. One skill holds a way of working for that: who approves what, what a decision record must hold, how to run a review, how to map capabilities, and what to say when a talk gets hard.

![Five levels of decision, from one component to the whole organisation, each with the roles that approve it](docs/img/levels.svg)

A small program reads a decision record and lists what its level still needs:

```bash
python3 skills/corporate-architect-practice/scripts/decision_check.py skills/corporate-architect-practice/examples/incomplete.md
```

```text
Level 3 Platform, approved by: Architect
MISSING  options: name at least two, each with the reason it was not chosen
MISSING  cost: a cost estimate
```

The levels and the roles can be your own. The [guide for architects](docs/architect-practice.md) has the rest, with examples.

![One decision linked to integration, data, cloud, AI, security and cost, each with one question](docs/img/domains.svg)

## Results

Measured on the demo by `python3 tools/build_site.py --measure`, which writes [docs/results.json](docs/results.json). `--check` compares this table with that file.

| Measure | Value |
|---|---|
| Tools that answer over MCP | 39 |
| Kinds of figure it can draw | 45 |
| Skills | 14 |
| Facts in the demo, current and replaced | 50 + 5 |
| Questions the demo must answer, and does | 22 / 22 |
| Errors in the check of the demo | 0 |
| Self-test, checks passed | 24 / 24 |
| Decision check, its own tests passed | 23 / 23 |

A ranked search in the graph took 0.46 ms, median of 110 searches, on an Apple computer. The demo is small, so read that as "fast enough to ask often", not as a benchmark.

## Limits

- Tested on macOS only. Windows and Linux are not tested.
- The answers go to your assistant, and so to the company that runs its model. Keep out of the memory what that company must not see.
- The check for passwords catches common forms, not all of them, and the files are not encrypted.
- The memory is only as good as its sources. It keeps a wrong note as faithfully as a right one.

## Read more

Each page has a Portuguese version, linked at its top.

| Document | Answers |
|---|---|
| [Ontology](docs/ontology.md) | Which types, relations, layers and checks are there? |
| [Data schema](docs/data-schema.md) | What is in each file? |
| [Tools](docs/tools.md) | What can the server do? |
| [Skills](docs/skills.md) | What do the 14 skills do? |
| [Guide for architects](docs/architect-practice.md) | Who approves a decision, and is its record complete? |
| [Base books](skills/corporate-architect-practice/references/books.md) | Which book, which pages, and what to doubt? |
| [Dashboards](dashboard/README.md) and [demo pages](demo/dashboard/README.md) | How do I build the three pages, and what do they read? |
| [The charter](charter/README.md) | Which eight rules outrank all others? |
| [A daily podcast for a page](docs/podcast.md) | How do I turn a page into a class I can hear? |
| [Pages that can be heard](skills/corporate-visuals/references/narration.md) | How do I add a voice to a page? |
| [Neuroinclusive design](docs/neuroinclusive-design.md) | Why does it write the way it does? |
| [Privacy](docs/privacy.md) | What leaves my computer? |
| [Contributing](CONTRIBUTING.md) and [security](SECURITY.md) | How do I change it, or report a problem? |
| [Changelog](CHANGELOG.md) | What is new? |

### The same idea in other repositories

| Idea | Here | There |
|---|---|---|
| When it held is not when it was written | [Two clocks](docs/data-schema.md#two-clocks) | [ADR Hub: approval and effect are two dates](https://github.com/sophie-pyxis/adr_hub/blob/main/docs/adr/0008-two-dates.md) |
| The approver depends on the reach | [Guide for architects](docs/architect-practice.md) | [ADR Hub: decision guide](https://github.com/sophie-pyxis/adr_hub/blob/main/docs/decision-guide.md) |
| One word, one meaning | [Principle P3](charter/principles/P3-one-meaning.md) | [Azure: one definition and a dated copy](https://github.com/sophie-pyxis/azure-architecture-reference/blob/main/docs/adr/0007-one-definition-and-a-dated-copy.md) |
| Keep the least data | [Principle P4](charter/principles/P4-least-data.md) | [Credit score: store the score, not the person](https://github.com/sophie-pyxis/case-ml-scoring-api/blob/main/docs/adr/0004-little-personal-data.md) |

The free course [Sopa Architecture Formation](https://sophie-pyxis.github.io/sopa-architecture-formation/#casos) lists the lessons that use this project.

<!-- portfolio:bottom -->
<img src="https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/divider.svg" width="100%" alt="">

## More from this portfolio

<table><tr>
<td width="33%" valign="top"><a href="https://github.com/sophie-pyxis/adr_hub"><img src="https://raw.githubusercontent.com/sophie-pyxis/adr_hub/main/docs/img/hero.svg" width="100%" alt="At night, an observatory lights the one card that is in force, above a wall of card drawers"></a><br><b><a href="https://github.com/sophie-pyxis/adr_hub">ADR Hub</a></b></td>
<td width="33%" valign="top"><a href="https://github.com/sophie-pyxis/sopa-architecture-formation"><img src="https://raw.githubusercontent.com/sophie-pyxis/sopa-architecture-formation/main/assets/img/trilha.svg" width="100%" alt="A coloured ring with one arc for each of nine career steps, and a staircase from Intern to Director"></a><br><b><a href="https://github.com/sophie-pyxis/sopa-architecture-formation">Sopa Architecture Formation</a></b></td>
<td width="33%" valign="top"><a href="https://github.com/sophie-pyxis/case-review-rating-nlp"><img src="https://raw.githubusercontent.com/sophie-pyxis/case-review-rating-nlp/main/docs/img/hero.svg" width="100%" alt="Paper lanterns rise from a night market into five constellations, from one star to five"></a><br><b><a href="https://github.com/sophie-pyxis/case-review-rating-nlp">Star rating from review text</a></b></td>
</tr></table>

[All projects](https://github.com/sophie-pyxis#featured-projects) · [Website](https://sophie-pyxis.github.io/) · [LinkedIn](https://www.linkedin.com/in/sophie-pyxis/) · [Articles](https://dev.to/sophie-pyxis)
<!-- /portfolio:bottom -->

## Licence and credits

[MIT](LICENSE). Written by Sophie Pyxis. Icons and trademarks: [NOTICE](NOTICE). AWS icons are not included; `python3 scripts/fetch_aws_icons.py` gets them from AWS if you want them.
