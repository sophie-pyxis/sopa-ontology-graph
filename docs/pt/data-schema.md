[English](../data-schema.md) | **Português**

# Formato dos dados

Tudo é arquivo de texto. Dá para ler, copiar e guardar com controle de versão.

## Pastas

```
~/.sopa/                      seus dados (SOPA_HOME muda o lugar)
  house.json                  seus nomes; aplicado sobre server/house.default.json
  config.json                 o que entra no índice
  index-<id>.sqlite           o índice de busca, um por espaço; pode apagar, ele é refeito
  notes/                      escrito por kb_note
  models/                     o modelo de busca por sentido
  icons/custom/               seus arquivos SVG, usados como custom/<nome>
  workspace/                  a demonstração, ou a sua pasta (SOPA_WORKSPACE ou house.json define)
    workspace.json            nome, marca de demonstração e um "hoje" fixo para ela
    sources/                  F001_titulo-AAAA-MM-DD.md
    context/                  como as coisas estão; context/personal/ é marcado como pessoal
    analysis/current-facts.md uma visão escrita pelo grafo
    analysis/decisions/       DEC-001_titulo.md
    roadmap/                  plano, resumos, mensagens enviadas
    artifacts/                cópias de páginas vivas, com _registry.json
    platform-repo/            docs/adr/, platform-standards/, docs/designs/
    _graph/                   o grafo de conhecimento
```

## O grafo: um objeto JSON por linha

Os arquivos só crescem. Uma mudança é uma linha nova com o mesmo id; a última linha de um id é o estado dele. `kb_consolidate` leva as linhas antigas para `history.jsonl`.

**facts.jsonl**

| Campo | Significado |
|---|---|
| `id` | `FT-001` em diante |
| `key` | o assunto, como `pilot.open-date`; um só fato atual por chave |
| `text` | o fato, em uma linha |
| `refs` | de onde vem; pelo menos uma fonte |
| `as_of` | o dia em que passou a ser verdade |
| `at` | o momento exato, quando se sabe |
| `recorded_at` | o momento em que foi escrito |
| `status` | `current` (atual) ou `superseded` (substituído) |
| `was` | o texto que ele substituiu |
| `valid_from`, `valid_to` | os dias entre os quais valeu |
| `superseded_by` | o fato que o substituiu |
| `priority` | 1 regra fixa, 2 normal, 3 pano de fundo |
| `derived_from`, `confidence` | só para uma inferência |

**nodes.jsonl**: `name`, `entityType`, `aliases`, `about`, `recorded_at`; `auto: true` quando uma referência criou o nó.

**edges.jsonl**: `from`, `relationType`, `to`, `valid_from`, `valid_to`, `source`, `note`, `recorded_at`.

**log.jsonl**: uma linha por gravação: a ação, os argumentos, quando e por quem.

**ontology.json**: veja [Ontologia](ontology.md).

## Dois relógios

`as_of` diz quando algo passou a ser verdade. `recorded_at` diz quando foi escrito. Um fato que chega atrasado não substitui um mais novo: a ordem é a do momento em que as coisas aconteceram.

## A visão dos fatos

`analysis/current-facts.md` mostra os fatos atuais, um por linha:

```
- FT-045 [pilot.open-date] pilot opens to shippers on 2025-12-08 @2025-10-14 <DEC-005> ~was: pilot opens to shippers on 2025-11-24 (to 2025-10-14)
```

Se você editar esse arquivo à mão, a mudança entra como uma versão nova do fato. Uma cópia do arquivo editado fica em `_graph/backup/`.

## Perfil da casa

`server/house.default.json` é o único lugar onde ficam nomes. O seu `~/.sopa/house.json` é aplicado sobre ele, chave por chave. Uma lista troca a lista padrão inteira. Um espaço `[[platform.name]]` em um modelo ou na ontologia é preenchido a partir dele.

## Variáveis de ambiente

| Variável | Define |
|---|---|
| `SOPA_HOME` | a pasta de dados; padrão `~/.sopa` |
| `SOPA_HOUSE` | o arquivo do perfil da casa |
| `SOPA_WORKSPACE` | a pasta do espaço de trabalho |
| `SOPA_CHARTER` | a pasta da carta |
| `SOPA_NO_EMBED` | `1` desliga a busca por sentido; nada é baixado |
| `SOPA_SERVER` | a pasta do servidor usada por quem monta as páginas |

## Páginas

O painel, a página semanal e a pauta de liderança leem um arquivo JSON cada. Os campos estão em [Painéis](dashboard.md).
