[English](../ontology.md) | **Português**

# Ontologia

A ontologia é o vocabulário da memória: que tipos de coisa existem, como elas podem se relacionar e o que precisa ser verdade. Ela fica em `_graph/ontology.json`, no seu espaço de trabalho. Um espaço novo recebe uma cópia de `server/ontology.default.json`, com os seus nomes preenchidos a partir do perfil da casa.

## Camadas: de onde vem um fato

A camada é lida das fontes do fato. Ninguém precisa escolher.

| Camada | Guarda | Exemplo na demonstração |
|---|---|---|
| source (fonte) | o que diz um documento, um chamado ou uma reunião | o Berth Planner manda um arquivo por hora |
| input (entrada) | o que a pessoa dona da memória afirmou ou decidiu | escrever as datas por extenso |
| research (pesquisa) | o que foi lido fora do projeto | a ISO 6346 define o dígito verificador |
| rules (regras) | a carta, os registros de decisão, as regras fixas | todos os horários são guardados em UTC |
| work (trabalho) | chamados, situação e ritmo | o Customs Gateway está em Land |
| inference (inferência) | uma conclusão, com os fatos em que se apoia e uma confiança | o Reefer Telemetry é o que mais pode mudar a data |
| personal (pessoal) | só para a pessoa dona; nunca em texto para outros | deixar as manhãs de terça livres |

## Tipos de entidade

Os tipos ficam em seis grupos: **agente** (pessoa, time, empresa, unidade de negócio), **ativo de dados** (sistema, fonte de dados), **trabalho** (épico, iniciativa, chamado, caso de uso), **lugar** (plataforma, ambiente, camada), **conhecimento** (regra, conceito, documento, ferramenta e outros) e **evidência** (episódio, achado, documento). O papel de uma pessoa é uma relação, `has_role`. Assim o papel pode mudar e a história fica.

## Relações

Só é guardado o que alguém afirmou: `builds`, `designs`, `part_of`, `tracked_by`, `decides`, `feeds`, `depends_on`, `governed_by` e outras. Cada relação tem uma direção, tipos permitidos nas duas pontas e, quando cabe, "só uma por vez".

Três relações são **deduzidas na leitura** e nunca guardadas:

- `within`: estar dentro de algo, em qualquer profundidade;
- `works_on`: o épico da fonte que uma pessoa constrói;
- `decides_by_role`: o que uma pessoa decide pelo papel que tem hoje.

## Formas: o que precisa ser verdade

`kb_check` confere o grafo com as formas. Um **erro** precisa ser corrigido; um **aviso** pede o olhar de uma pessoa. Exemplos: todo fato tem data e fonte; há um só fato atual por chave; uma pessoa tem um só papel atual; toda fonte da iniciativa tem quem constrói, quem desenha e um épico; um fato de situação com mais de sete dias está velho; nada de credencial nem de dado de saúde.

## Perguntas de competência

São perguntas que a memória precisa saber responder, como "Que papel dá o sim ou o não de um desenho?". `kb_check` faz todas. Em um espaço novo elas são opcionais, então uma memória vazia não tem erros. Tire `"optional": true` de uma pergunta quando a sua memória já tiver de responder a ela sempre.

## Ela aprende, à vista de todos

Quando uma gravação precisa de uma relação ou de um tipo que não existe, a ontologia acrescenta, marca como aprendido, põe a data e registra. Ela nunca muda o que uma pessoa definiu e não remove nada. Ponha `evolution.auto` em `false` para desligar isso.
