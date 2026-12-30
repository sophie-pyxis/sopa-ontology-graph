[English](../../dashboard/README.md) | **Português**

# Painéis: três páginas a partir de arquivos de dados

| Página | Para quem | Montada por |
|---|---|---|
| Painel | só a pessoa dona: o que fazer hoje, datas, carga, fontes, pessoas, o espelho | `make_data.py`, depois `build_panel.py` |
| Página semanal | quem gerencia o projeto: um relatório para copiar e um guia simples do projeto | `build_weekly.py` |
| Pauta de liderança | a revisão com a liderança: uma página, a semana mais nova em cima | `build_leadership.py` |

Cada página é um arquivo HTML com os dados ao lado. Python 3.11 ou mais novo, só a biblioteca padrão. O gancho (`guard.py`) também roda no Python 3.9. Os nomes vêm do perfil da casa (`server/house.default.json`, com o seu `~/.sopa/house.json` por cima).

Para ver as três com dados inventados, siga [As páginas da demonstração](demo-pages.md).

## Arquivos

| Arquivo, em `dashboard/` | O que faz |
|---|---|
| `refresh.py` | Um comando para o painel e a página semanal: monta o que pode ser escrito hoje e confere se as páginas e os chamados concordam |
| `make_data.py` | Junta os resultados do dia (chamados, agenda e notas) com o último `data.json` |
| `build_panel.py`, `panel_template.html` | O painel |
| `build_weekly.py`, `weekly_template.html` | A página semanal |
| `build_leadership.py` | A pauta de liderança, com o modelo dentro |
| `mirror.py`, `mirror.css`, `mirror.js` | O espelho: as partes pessoais que abrem o painel |
| `oxkit.py`, `oxkit_assets/` | Visão geral, próximos passos, progresso, histórico; desenhos e ícones |
| `pgskin.py` | Ícones, cor por significado, cartões. Não acrescenta palavras |
| `guard.py`, `artifacts.json` | Que artefatos podem ser escritos, e quando; o gancho que pergunta antes |
| `common.py` | Nomes, datas e como um chamado é lido |

## Princípios de desenho

Valem em todas as páginas, para todo mundo.

- Um próximo passo na frente. Cada ação diz por que importa e o que fazer nos dois primeiros minutos.
- Datas absolutas, com o mês por extenso.
- O que é contado leva a marca **fact** (fato). O que é interpretado leva **reading** (leitura), com a confiança.
- Toda leitura de uma pessoa ou do trabalho diz o que a mudaria.
- As figuras têm um título que diz o resultado, uma linha de "como ler" e uma fonte.
- O movimento pode ser desligado na página, e para quando o sistema pede movimento reduzido.
- O **Meeting mode** (modo reunião) esconde todas as partes pessoais antes de compartilhar a tela.

Mantenha o painel privado. Ele tem anotações sobre colegas: escreva só o que você poderia defender diante da pessoa, com data e com as palavras exatas.

## Que artefatos podem ser escritos

O `artifacts.json` daqui é uma demonstração. Ponha o seu em `~/.sopa/artifacts.json`: os `items` dele substituem os da demonstração.

```json
{"items": [{"id": "panel", "slug": "your-slug-or-uuid", "title": "My panel", "state": "live", "why": "daily", "since": "2025-09-15"}]}
```

| Estado | Quem pode escrever |
|---|---|
| `live` | qualquer rotina |
| `weekly` | uma rotina no `weekday` dele (0 = segunda-feira; o padrão é `weekly.weekday`, no perfil da casa), ou a pedido |
| `on_request` | só quando a pessoa dona pede. É também o estado de tudo que não está na lista |
| `closed` | só quando a pessoa dona pede, e o gancho pede confirmação |

`refresh.py` procura os ids `panel`, `weekly` e `board`. O gancho lê só o arquivo, então um artefato fechado precisa estar nele; um estado definido nas notas do painel muda a página e o `refresh.py`, não o gancho. O gancho roda em clientes que aceitam os ganchos do Claude Code.

## A pasta do dia do `refresh.py`

| Arquivo | Conteúdo |
|---|---|
| `mine.json`, `all.json` | chamados abertos da pessoa dona; cartões abertos da iniciativa (pode incluir épicos) |
| `done.json`, `mine_done.json` | cartões fechados nos últimos dias; chamados fechados da pessoa dona, com `resolutiondate` |
| `cal.json` | lista de `{subject, start: {dateTime}, end: {dateTime}, isCancelled?, calendarOwnerResponse?}` |
| `panel_prev.json`, `weekly_prev.json`, `board_status_prev.json` | os arquivos de dados como foram publicados da última vez |
| `mirror.json` | cópia opcional do espelho, usada quando `panel_prev.json` perdeu o registro |
| `notes.json`, `weekly_patch.json`, `new_report.json`, `board_news.json` | opcionais: só o que mudou |

Um arquivo de chamados é `{"issues": [{"key", "fields": {"summary", "status": {"name", "statusCategory": {"key"}}, "duedate", "issuetype": {"name"}, "labels", "assignee": {"displayName"}, "resolutiondate"}}]}`. Um cartão conta para a iniciativa quando tem a etiqueta `initiative.label`. Um épico cita a fonte dele no fim do título: `Platform / Initiative / Source`.

Na primeira vez, use `make_data.py` sem `--prev`, com `--board` (`{"cards": [{"k", "h", "start", "end", "ep", "st", "owner", "t"}]}`) e `--notes`.

## Dados do painel (`data.json`)

Escrito por `make_data.py`. As datas são `AAAA-MM-DD`. Os nomes das chaves e os valores ficam em inglês, como o programa espera.

| Chave | Formato |
|---|---|
| `as_of`, `updated`, `tz`, `sources`, `stale` | o dia, a hora mostrada, o fuso, o que foi lido, o que não deu para ler |
| `me` | `{hours_per_week, time_off: [[from, to]], holidays: [date]}` |
| `issues` | `[{key, summary, status: prog ou todo, due, type: task ou epic, hours, start, end, board}]` |
| `epics` | `{chave do épico: nome da fonte}` |
| `cards` | `{key: {hours, start, end, ep, st, owner, t, design?}}`; `st` é uma etapa do plano, `owner` é um primeiro nome em minúsculas, `design` é `a` ou `b` |
| `initiative` | `{cards, hours, by_owner: {name: [cards, hours]}, in_progress, done}` |
| `sources_progress`, `source_done`, `steps` | progresso por fonte; cartões feitos por fonte; as etapas |
| `waiting_on_me` | `[{who, what, why, how, since, link?}]`; `how` são os dois primeiros minutos |
| `waiting_on_others` | `[{who, what, since, due?}]` |
| `agenda` | `[{date, start, end, title}]` |
| `milestones` | `[{date, label}]` |
| `people` | `[{name, role, ask, ring}]`; anel 1 decide, anel 2 constrói ou apoia |
| `changes` | `[text]` |
| `completed` | `{cards: [{key, summary, date, kind, note}], kind: {key: delivered, before ou reorg}, note: {key: text}, numbers: [text], outside: [text], design_a: [n, of], design_b: [n, of]}` |
| `sections` | `[{id, title, lead, priv?, blocks: [{h, p: [], ul: [], ol: [], dl: [[term, text]], table: {head, rows}, lane: chave do épico, note}]}]` |
| `meetings` | `[{date, title, summary, decided: [], for_me: [], for_others: [], tone, reading, outcome_for_me}]`, as seis últimas |
| `people_reading` | `{title, lead, how_to_read, people: [...], extra: [blocks]}` |
| `log`, `mirror`, `artifacts_reg`, `days` | veja abaixo; `days` é o histórico, um bloco por dia |
| `themes`, `takeaways` | opcionais: `[{name, words}]` para agrupar cartões; `{id da figura: text}` para trocar a linha embaixo de uma figura |

Ids das seções: `summary`, `me`, `todo`, `scripts`, `weekly`, `deadlines_txt`, `week_txt`, `load_txt`, `plan`, `sources_txt`, `kpis`, `politics`, `questions`, `decisions`, `risks`, `artifacts`, `glossary`, `rules`, `how`. `meetings`, `room` e `people_txt` são montadas a partir dos dados.

Uma pessoa em `people_reading`: `{name, role, for_you, power, wants, asks, stance, confidence, moved, trust, how, care, pending, change, log: [{date, where, fact, tone, reading}]}`. `confidence` é `low`, `medium`, `medium to high` ou `high`. `stance` é texto livre; estas palavras põem a pessoa na escala: against, critical, undecided, neutral, leaning, at times, growing, support.

### Chaves de `notes.json`

Toda chave acima que uma pessoa escreve (`waiting_on_me`, `milestones`, `sections` e outras) troca o valor antigo; `sections` e `completed` são somadas. Estas acrescentam ao que existe:

| Chave | Acrescenta |
|---|---|
| `cards_new` | cartões, no formato de `cards` |
| `meetings_new` | reuniões |
| `readings_new` | entradas do registro, com `name` no lugar de `who`; vão para o registro e para a pessoa |
| `stances` | `{name: {stance, confidence, moved, ...}}`, só onde a evidência mudou algo |
| `log`, `mirror`, `artifacts_reg` | entradas, listas e estados |

### O registro e o espelho

Entrada do registro: `{id, date, who, where, fact, tone, reading, act, sought, to_me, person?, quote?}`. O registro nunca é cortado.

- `tone`: de -2 a +2. `to_me`: 1 quando foi dirigido à pessoa dona.
- `act`: `decides` (entrega uma decisão a você), `praises`, `supports`, `seeks`, `negotiates`, `limits`, `context`.
- `sought`: `decision`, `review`, `plan`, `text`, `clarity`, ou vazio.
- As palavras exatas vão em `fact`, entre aspas duplas.

| Chave do espelho | Formato |
|---|---|
| `verdict` | `{t, s, why, confidence, would_change}` |
| `now` | `{t, s, steps: [[what, detail, minutes]]}` |
| `ladder` (cresce), `ladder_next`, `scale` | `[{d, n, t, f, q}]`: data, degrau de 1 a 6, título, fato, citação; `{n, t, f}`; seis nomes de degraus (opcional) |
| `voice` (cresce) | `[{d, r, p, n, o}]`: data, reunião, a sua parte das palavras em %, pessoas que falaram, nota |
| `decisions` (cresce) | `[{d, t, v}]`; `v` é `yes`, `no`, `not yet` ou `rule` |
| `vault` (cresce) | `[{d, t, text, proof, kind}]`; `text` não cita cliente nem pessoa |
| `milestones_done` (cresce) | `[[date, text]]` |
| `live` | `{v, of, s, rows: [[date, text, tag]]}` |
| `lenses` (somadas por id) | `[{id, ic, name, q, v, level: 1 a 5, confidence, for: [], against: [], txt: [], step, min2, change}]`; `ic` é um ícone de `oxkit_assets/icons.svg` |
| `anchors` | cinco nomes para os níveis (opcional) |
| `balance` | `{title, for: [[title, text]], against: [[title, text]]}` |
| `window` | `{open: [text], unheard: [[text, where]], unseen: [[text, where]], unsaid: [{who, when, what, ask, note}]}` |
| `texts` | textos longos da gaveta, por figura: `ladder`, `heat`, `mat`, `flow`, `rule`, `voice`, `mural`, `bal`, `life`, `m-step`, `m-tone` |

`verdict`, `now`, `ladder`, `voice`, `lenses`, `balance`, `window` e `vault` são obrigatórias quando `log` e `mirror` existem. Sem elas, deixe os dois de fora: o painel é montado sem o espelho.

## Dados da semana

| Chave | Formato |
|---|---|
| `as_of`, `updated`, `state` | `state`: `preview`, `draft`, `confirmed` ou `sent` |
| `report` | `{week_of, week_label, status, kind, glance, target, attention, coming: [{when, what}], this_week: [], watch: [{label, text, src}], ahead: [], target_date ou targets: [{when, what}], plain}`. `glance`, `attention` e as linhas são `{text, src}`; `src` aparece quando alguém pede e nunca é copiado. De 180 a 300 palavras no total |
| `history` | relatórios anteriores, o mais novo primeiro, cada um com `sent` |
| `sources_done` | `{fonte: cartões feitos}` |
| `jira` | calculado de `all.json`: `cards`, `in_progress`, `to_do`, `no_owner`, `owners`, `per_source`, `done` |
| `milestones`, `epics`, `initiative_key` | `[{date, label}]`; `[{k, n}]`; a chave da iniciativa |
| `status_why` | `{answer, why: [], turns_at_risk: [], who}`; `{cards}`, `{in_progress}` e `{done}` são preenchidos |
| `with_you` | `[{state, what, detail, from}]`; estado: `open`, `in progress`, `to confirm`, `every week` ou `done` |
| `questions` | `[{q, background, also, say}]` |
| `sources` | `[{name, what, who, now, next, tracker}]` |
| `uses` | `[{name, short, what, sources}]` |
| `glossary` | `[{term, means, write}]` |
| `people` | `[{name, role, group: decides, builds ou supports, looks_after, now, tracker}]`; `tracker: true` conta os cartões da pessoa |
| `roles_matrix` | `{rows, cols, cells: {"row\|col": word}, values: {}}`; palavras: `owns`, `does`, `owns and does`, `consulted`, `informed` |
| `steps_about`, `title_example`, `tracker_changes`, `cadence`, `about` | textos opcionais |

## Dados da liderança

Uma pasta com `data.json` e `weeks/<data>.json`. Nunca reescreva uma semana depois que a revisão dela aconteceu.

`data.json`: `title`, `what`, `as_of`, `updated`, `milestones: [{date, label, note}]`, `milestones_source`, `steps` (padrão: as etapas da casa), `rag_criteria: [[g, a ou r, name, text]]`, `roles`, `kpis: [{id, name, measures, from}]`, `kpi_stages: [{id, label, note}]`.

Uma semana: `date`, `state` (`agenda` ou `held`), `rag` (`green`, `amber`, `red`), `why`, `title`, `headline`, `brief: {progress, problem, ask}`, `tiles: [{v, l, n}]`, `wins: [{t, so, who, stream}]`, `started: [{t, next, who}]`, `kept: [{what, by, state: done, on course ou moved, note}]`, `people: [{name, role, did, made}]`, `pace: {label, from, to, done, of, title}`, `sources: [{name, done, doing, rag, note, next}]`, `lowlights`, `risks: [{label, l, i, top, cause, event, effect, owner, plan, review}]` (`l` e `i` de 1 a 3), `asks: [{who, what, by}]`, `topics: [{t, why, position}]`, `plans: [{what, who, by}]`, `kpis: {title, here, values}`.

A geração para quando a página tem um link de reunião ou um código de acesso, e também quando encontra a palavra "design" sozinha: a liderança lê "architecture design".
