[English](../skills.md) | **Português**

# As skills

Uma skill é um conjunto de instruções que o seu assistente carrega quando o pedido combina com ela. Você também pode chamar uma pelo nome. Todas leem os nomes do perfil da casa.

Não precisa decorar os nomes. Diga o que você quer, como na coluna do meio.

## Lembrar

| Skill | Diga, por exemplo | Ferramentas principais |
|---|---|---|
| `corporate-memory`: responde primeiro pela memória e guarda o que foi confirmado | "Quem constrói o Customs Gateway?" | `kb_context`, `kb_graph`, `kb_fact_put` |
| `corporate-ontology`: amplia o vocabulário e o mantém válido | "A memória precisa de um tipo para contratos." | `kb_ontology`, `kb_check` |

## Decidir

| Skill | Diga, por exemplo | Ferramentas principais |
|---|---|---|
| `corporate-architect-practice`: níveis e aprovadores de uma decisão, comitê, mapas, conflitos, papel novo. [Guia](architect-practice.md) | "Qual é o nível desta decisão, e quem aprova?" | `decision_check.py`, `kb_people` |
| `corporate-standards`: confere um desenho, um chamado ou código com a carta e com os registros | "Este desenho segue as nossas regras?" | `kb_charter_check`, `kb_charter_rule` |

## Desenhar e publicar

| Skill | Diga, por exemplo | Ferramentas principais |
|---|---|---|
| `corporate-visuals`: escolhe a figura certa para uma pergunta e confere no navegador. Também tem o [guia de páginas que dá para ouvir](../../skills/corporate-visuals/references/narration.md), em inglês | "Mostre em que pé está o piloto." | `kb_visual_pick`, `kb_diagram`, `kb_icons` |
| `corporate-podcast`: escreve uma aula sobre uma página, grava com vozes abertas no seu computador e guarda um episódio por dia. [Guia](podcast.md) | "Faça o episódio de hoje do meu painel." | `episode.py` |
| `corporate-architecture-diagrams`: desenha arquitetura com posição, cores e nomes claros | "Desenhe como um manifesto chega ao quadro." | `kb_diagram` |
| `corporate-artifact-standard`: dá a uma página ou apresentação a aparência e a ordem da casa | "Deixe esta página mais fácil de ler." | `kb_view_set` |
| `corporate-artifact-to-repo`: transforma uma página de desenho em pasta para um pull request | "Ponha este desenho no repositório." | scripts que vêm junto |

## Escrever e ler pessoas

| Skill | Diga, por exemplo | Ferramentas principais |
|---|---|---|
| `corporate-exec-comms`: mensagens, resumos, documentos e escalações em inglês britânico de negócios | "Escreva o resumo da revisão de hoje." | `kb_comms_check` |
| `corporate-jira`: dá nome a épicos e cartões com uma só gramática | "Dê um nome a este chamado." | `kb_title_check` |
| `corporate-people-reading`: o que foi dito, o que é provável, o que não dá para saber | "O que quiseram dizer com isto?" | nenhuma |

## Acompanhar o trabalho

| Skill | Diga, por exemplo | Ferramentas principais |
|---|---|---|
| `corporate-panel`: uma página diária e privada com o que fazer, prazos, carga e o espelho | "Monte o meu painel de hoje." | scripts de `dashboard/` |
| `corporate-weekly`: o resumo semanal e a pauta de liderança | "Escreva o resumo desta semana." | scripts de `dashboard/` |

Nenhuma skill manda mensagem, muda chamado ou envia código por conta própria. Cada uma prepara, e você decide.

O texto completo que ativa cada skill está em [server/corpus/skills-catalog.md](../../server/corpus/skills-catalog.md), em inglês. As instruções das skills também estão em inglês, porque quem as lê é o assistente. Você pode falar com ele em português.
