[English](README.md) | **Português**

![À noite, à beira de um porto, papéis caem numa panela acesa de sopa de letrinhas, e o vapor vira uma constelação de fatos ligados](docs/img/pt/hero.svg)

# SOPA: uma memória que sabe desde quando

Uma memória local e open source para assistentes de IA. Ela sabe dizer de onde veio um fato, desde quando ele vale e o que ele substituiu.

<!-- portfolio:top -->
[![Página interativa](https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/pagina-interativa.svg)](https://sophie-pyxis.github.io/sopa-ontology-graph/pt/)
[![In English](https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/in-english.svg)](https://sophie-pyxis.github.io/sopa-ontology-graph/)
[![Versão](https://img.shields.io/github/v/release/sophie-pyxis/sopa-ontology-graph?style=for-the-badge&label=vers%C3%A3o&labelColor=0b0a09&color=c2410c)](https://github.com/sophie-pyxis/sopa-ontology-graph/releases)
[![Licença MIT](https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/licenca-mit.svg)](LICENSE)

<img src="https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/divider.svg" width="100%" alt="">
<!-- /portfolio:top -->

> **Projeto open source** de Sophie Pyxis. A empresa da demonstração, Quillhaven Logistics, a plataforma TIDE e todas as pessoas são fictícias.

**[Abrir a página interativa](https://sophie-pyxis.github.io/sopa-ontology-graph/pt/)**, em português e em inglês: todas as figuras, e uma parte em que você escolhe um dia e vê o que a memória sabia naquela data.

## Em um minuto

Você pergunta a um assistente quando um projeto abre. Ele responde na hora: 24 de novembro. A data mudou há duas semanas, e a resposta veio de uma anotação antiga.

A anotação antiga não é o problema. No dia dela, estava certa. O problema é uma memória que guarda frases e perde as datas.

O SOPA guarda as duas coisas. Um fato novo encerra o antigo e não apaga nada. Assim, a pergunta de hoje recebe a resposta de hoje, e "o que a gente achava em 20 de setembro?" recebe a resposta daquele dia.

![Cinco assuntos, cada um com uma resposta antiga e uma nova; na pergunta sobre 20 de setembro, as cinco respostas são outras](docs/img/pt/history.svg)

O nome diz como: **S**hape-validated **O**ntology with **P**rovenance and **A**s-of facts.

| Letra | Em palavras simples |
|---|---|
| **S**hape-validated | A memória é conferida por regras, como "um fato atual por assunto". |
| **O**ntology | Pessoas, fontes e decisões têm tipo, e as relações entre elas têm nome. |
| **P**rovenance | Cada fato diz a sua fonte. Sem fonte, ele é recusado. |
| **A**s-of facts | Cada fato tem data, e um fato substituído continua legível. |

![Um fato ligado à fonte, à data, ao texto que ele substituiu e à checagem pela qual passou](docs/img/pt/anatomy.svg)

## Instalar

Você precisa do [uv](https://docs.astral.sh/uv/getting-started/installation/). Ele baixa o Python e as bibliotecas sozinho. Os geradores de páginas e um hook também usam `python3`, 3.11 ou mais novo.

```bash
npx plugins add sophie-pyxis/sopa-ontology-graph
```

Esse comando atende o Claude Code, o Codex e o VS Code. Um cliente por vez:

| Cliente | Comando | Testado no macOS, a partir deste endereço |
|---|---|---|
| Claude Code | `claude plugin install sopa-ontology-graph --marketplace sophie-pyxis/sopa-ontology-graph` | sim: instalou e conectou |
| Codex | `codex plugin marketplace add sophie-pyxis/sopa-ontology-graph && codex plugin add sopa-ontology-graph@sopa` | sim: instalou e apareceu na lista; nenhum chat foi rodado |
| Gemini CLI | `gemini extensions install https://github.com/sophie-pyxis/sopa-ontology-graph` | sim: instalou e conectou |
| VS Code | `npx plugins add sophie-pyxis/sopa-ontology-graph -t vscode` | não testado: ficou registrado, mas o VS Code não foi aberto |
| Qualquer outro cliente MCP | a configuração abaixo | com um cliente automático que chama todas as ferramentas |

<details>
<summary>Configuração para qualquer outro cliente MCP</summary>

Clone o repositório e coloque o seu caminho:

```json
{
  "mcpServers": {
    "sopa": {
      "command": "uv",
      "args": ["run", "--quiet", "--script", "/caminho/para/sopa-ontology-graph/server/kb.py", "serve"]
    }
  }
}
```

Isso dá acesso às ferramentas. As skills são pastas comuns em `skills/`: copie para onde o seu cliente procura skills.

</details>

O primeiro uso copia a demonstração para `~/.sopa/workspace` e baixa em segundo plano um modelo de embeddings de cerca de 220 MB. As respostas funcionam antes do fim. `SOPA_NO_EMBED=1` dispensa o modelo.

## Cinco minutos com a demonstração

A demonstração funciona como se hoje fosse 17 de outubro de 2025. Pergunte ao seu assistente, nesta ordem:

1. **"Quem constrói o Customs Gateway, e quem construía em 20 de setembro?"** Mei Tanaka agora, Owen Baptiste naquele dia.
2. **"Quando o piloto abre? E antes, qual era a data?"** 8 de dezembro de 2025. Era 24 de novembro, até a decisão DEC-005.
3. **"Por que as leituras de temperatura deixaram de ser um fluxo e viraram arquivos?"** A resposta cita a ADR-0004 e a nota de custo F011.
4. **"O que pode mudar a data de abertura?"** Uma inferência, marcada como inferência, com os fatos em que se apoia e confiança de 0,7.
5. **"Desenhe o mapa da iniciativa."** Uma figura interativa.
6. **"Confira a memória."** Nenhum erro, e todas as perguntas dela respondidas.
7. **"Confira o registro em `skills/corporate-architect-practice/examples/incomplete.md`."** Faltam duas coisas: a segunda opção e o custo.

Para começar a sua própria memória, rode isto duas vezes: na primeira, ele cria um arquivo para os seus nomes; na segunda, monta um espaço vazio.

```bash
uv run --script server/kb.py init --empty
```

## Como funciona

![Seus arquivos e a carta de regras alimentam o grafo e o índice no servidor SOPA; só as respostas saem do seu computador](docs/img/pt/parts.svg)

![Um fato novo é conferido, entra como uma linha e encerra o antigo](docs/img/pt/saving.svg)

![Pesos na ordenação, da carta de regras até as fontes brutas](docs/img/pt/authority.svg)

## Escrito também para quem lê ao pé da letra

Muito texto de trabalho esconde o sentido em indiretas. Algumas pessoas decifram sem esforço. Muitas não: quem lê ao pé da letra, quem trabalha em outra língua, quem está cansado.

Por isso, o SOPA diz o pedido primeiro, dá nome ao que é ambíguo, usa datas completas, dá um próximo passo e marca palpite como palpite. As [nove regras](docs/pt/neuroinclusive-design.md) estão escritas.

![Um pedido vago com três dúvidas ao lado de um literal, com o pedido, a data e o motivo](docs/img/pt/literal.svg)

## Para quem faz arquitetura: quem decide, e está escrito?

Muita gente de arquitetura precisa conseguir boas decisões sem dar ordens. Uma skill guarda um jeito de trabalhar para isso: quem aprova o quê, o que um registro de decisão precisa ter, como conduzir uma revisão, como mapear capacidades e o que dizer quando a conversa fica difícil.

![Cinco níveis de decisão, de um componente até a organização inteira, cada um com os papéis que aprovam](docs/img/pt/levels.svg)

Um programa pequeno lê um registro de decisão e lista o que ainda falta para o nível dele. Ele aceita títulos em português; a resposta sai em inglês:

```bash
python3 skills/corporate-architect-practice/scripts/decision_check.py skills/corporate-architect-practice/examples/incomplete.md
```

```text
Level 3 Platform, approved by: Architect
MISSING  options: name at least two, each with the reason it was not chosen
MISSING  cost: a cost estimate
```

Aqui faltam a segunda opção e a estimativa de custo. Os níveis e os papéis podem ser os seus. O [guia para arquitetura](docs/pt/architect-practice.md) tem o resto, com exemplos.

![Uma decisão ligada a integração, dados, nuvem, IA, segurança e custo, cada um com uma pergunta](docs/img/pt/domains.svg)

## Resultados

Medidos na demonstração por `python3 tools/build_site.py --measure`, que grava [docs/results.json](docs/results.json). `--check` compara esta tabela com aquele arquivo.

| Medida | Valor |
|---|---|
| Ferramentas que respondem via MCP | 39 |
| Tipos de figura que ele desenha | 45 |
| Skills | 14 |
| Fatos na demonstração, atuais e substituídos | 50 + 5 |
| Perguntas que a demonstração precisa responder, e responde | 22 / 22 |
| Erros na checagem da demonstração | 0 |
| Autoteste, checagens aprovadas | 24 / 24 |
| Checagem de decisões, testes dela aprovados | 23 / 23 |

Uma busca ordenada no grafo levou 0,46 ms, mediana de 110 buscas, em um computador Apple. A demonstração é pequena: leia isso como "rápido o bastante para perguntar sempre", e não como um benchmark.

## Limites

- Testado só no macOS. Windows e Linux não foram testados.
- As respostas vão para o seu assistente e, portanto, para a empresa que roda o modelo. Não guarde na memória o que ela não pode ver.
- A checagem de senhas pega as formas comuns, não todas, e os arquivos não são criptografados.
- A memória é tão boa quanto as fontes. Ela guarda uma anotação errada com a mesma fidelidade de uma certa.

## Para saber mais

Todos em português, com a versão em inglês no topo de cada página.

| Documento | Responde |
|---|---|
| [Ontologia](docs/pt/ontology.md) | Que tipos, relações, camadas e checagens existem? |
| [Formato dos dados](docs/pt/data-schema.md) | O que há em cada arquivo? |
| [Ferramentas](docs/pt/tools.md) | O que o servidor faz? |
| [Skills](docs/pt/skills.md) | O que fazem as 14 skills? |
| [Guia para arquitetura](docs/pt/architect-practice.md) | Quem aprova uma decisão, e o registro está completo? |
| [Livros de base](docs/pt/books.md) | Que livro, que páginas, e do que duvidar? |
| [Painéis](docs/pt/dashboard.md) e [páginas da demonstração](docs/pt/demo-pages.md) | Como monto as três páginas, e que dados elas leem? |
| [A carta](docs/pt/charter.md) | Que oito regras valem mais que todas as outras? |
| [Um podcast diário para uma página](docs/pt/podcast.md) | Como transformo uma página em uma aula para ouvir? |
| [Páginas com voz](skills/corporate-visuals/references/narration.md), em inglês | Como coloco voz em uma página? |
| [Design neuroinclusivo](docs/pt/neuroinclusive-design.md) | Por que ele escreve desse jeito? |
| [Privacidade](docs/pt/privacy.md) | O que sai do meu computador? |
| [Contribuir](docs/pt/contributing.md) e [segurança](docs/pt/security.md) | Como mudo algo ou relato um problema? |
| [Histórico de mudanças](docs/pt/changelog.md) | O que é novo? |

### A mesma ideia em outros repositórios

| Ideia | Aqui | Lá |
|---|---|---|
| Quando valeu não é quando foi escrito | [Dois relógios](docs/pt/data-schema.md#dois-relógios) | [ADR Hub: aprovação e efeito são duas datas](https://github.com/sophie-pyxis/adr_hub/blob/main/docs/pt-BR/adr/0008-two-dates.md) |
| Quem aprova depende do alcance | [Guia para arquitetura](docs/pt/architect-practice.md) | [ADR Hub: guia de decisão](https://github.com/sophie-pyxis/adr_hub/blob/main/docs/pt-BR/decision-guide.md) |
| Uma palavra, um sentido | [Princípio P3](docs/pt/charter.md#p3-uma-palavra-um-sentido) | [Azure: uma definição e uma cópia com data](https://github.com/sophie-pyxis/azure-architecture-reference/blob/main/docs/pt-BR/adr/0007-one-definition-and-a-dated-copy.md) |
| Guardar o mínimo de dados | [Princípio P4](docs/pt/charter.md#p4-colete-o-mínimo-de-dados-que-responde-à-pergunta) | [Escore de crédito: guardar o escore, não a pessoa](https://github.com/sophie-pyxis/case-ml-scoring-api/blob/main/docs/pt-BR/adr/0004-little-personal-data.md) |

O curso gratuito [Sopa Architecture Formation](https://sophie-pyxis.github.io/sopa-architecture-formation/pt/#casos) mostra as aulas que usam este projeto.

<!-- portfolio:bottom -->
<img src="https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/divider.svg" width="100%" alt="">

## Mais deste portfólio

<table><tr>
<td width="33%" valign="top"><a href="https://github.com/sophie-pyxis/adr_hub/blob/main/README.pt-BR.md"><img src="https://raw.githubusercontent.com/sophie-pyxis/adr_hub/main/docs/img/pt/hero.svg" width="100%" alt="À noite, um observatório ilumina a única ficha em vigor, acima de uma parede de gavetas"></a><br><b><a href="https://github.com/sophie-pyxis/adr_hub/blob/main/README.pt-BR.md">ADR Hub</a></b></td>
<td width="33%" valign="top"><a href="https://github.com/sophie-pyxis/sopa-architecture-formation/blob/main/README.pt-BR.md"><img src="https://raw.githubusercontent.com/sophie-pyxis/sopa-architecture-formation/main/assets/img/trilha-pt.svg" width="100%" alt="Um anel colorido com um arco para cada um dos nove degraus de carreira, e uma escada do Estágio à Diretoria"></a><br><b><a href="https://github.com/sophie-pyxis/sopa-architecture-formation/blob/main/README.pt-BR.md">Sopa Architecture Formation</a></b></td>
<td width="33%" valign="top"><a href="https://github.com/sophie-pyxis/case-review-rating-nlp/blob/main/README.pt-BR.md"><img src="https://raw.githubusercontent.com/sophie-pyxis/case-review-rating-nlp/main/docs/img/pt/hero.svg" width="100%" alt="Lanternas de papel sobem de uma feira noturna até cinco constelações, de uma a cinco estrelas"></a><br><b><a href="https://github.com/sophie-pyxis/case-review-rating-nlp/blob/main/README.pt-BR.md">Estrelas a partir do texto da avaliação</a></b></td>
</tr></table>

[Todos os projetos](https://github.com/sophie-pyxis/sophie-pyxis/blob/main/README.pt-BR.md#projetos-em-destaque) · [Site](https://sophie-pyxis.github.io/?lang=pt) · [LinkedIn](https://www.linkedin.com/in/sophie-pyxis/) · [Artigos](https://dev.to/sophie-pyxis)
<!-- /portfolio:bottom -->

## Licença e créditos

[MIT](LICENSE). Escrito por Sophie Pyxis. Ícones e marcas: [NOTICE](NOTICE). Os ícones da AWS não vêm junto; `python3 scripts/fetch_aws_icons.py` busca na AWS, se você quiser.
