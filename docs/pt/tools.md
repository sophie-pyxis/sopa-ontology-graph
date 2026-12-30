[English](../tools.md) | **Português**

# As ferramentas

O servidor tem 39 ferramentas. Esta página explica cada uma para pessoas. A [versão em inglês](../tools.md) traz o texto exato que o assistente lê, com todos os detalhes.

Um argumento com `=` é opcional e mostra o valor padrão. Você não precisa chamar as ferramentas: peça em português, e o assistente escolhe.

## Perguntar

Ler a memória.

### `kb_context(topic, budget=1800, history=False)`

Comece por aqui. Um resumo do assunto, com limite de tamanho: primeiro os fatos atuais, depois as regras (carta, ADRs, repositório), depois os melhores trechos. Cada item traz data, autoridade e situação. O que já foi substituído só aparece com `history=true` ou em uma pergunta sobre o passado.

### `kb_graph(query='', k=8, budget=700, history=False, at='', layer='')`

A resposta mais rápida, tirada do grafo em memória: as entidades citadas na pergunta, com as relações delas, e depois os melhores fatos. A ordem considera proximidade no grafo, autoridade, data, situação e prioridade. Funciona em inglês e em português. Uma pergunta como "o que mudou" abre com as mudanças. `at="AAAA-MM-DD"` responde como estava naquele dia. Sem pergunta, mostra os nós mais ligados, as regras fixas e os fatos mais novos.

### `kb_facts(query='', topic='', k=12, history=False)`

Os fatos atuais, um por linha; o mais novo vale. `query` ordena por relevância; `topic` filtra pelo começo da chave (por exemplo `design`, `pilot`, `env`, `role`); `history=true` mostra o que cada fato substituiu.

### `kb_search(query, k=8, tags=None, sources=None, include_personal=True, history=False)`

Busca por palavras e por sentido nos documentos, ordenada por relevância, autoridade, data e situação. `tags` filtra pelo tipo de documento; `sources`, pela origem: `workspace`, `platform-repo`, `charter`, `artifacts`, `skills`, `notes`.

### `kb_get(ref, section=None, max_chars=12000)`

O texto de um documento, pelo caminho, por parte do nome ou pelo id (F003, DEC-004, ADR-0004, ART-01). `section` traz só os títulos que combinam: prefira isso ao arquivo inteiro.

### `kb_card(name, history=False, at='')`

Tudo o que o grafo tem sobre uma entidade: tipo, outros nomes, relações e os melhores fatos. Para uma pessoa, também o papel e a empresa. `history=true` acrescenta as relações encerradas, com datas; `at` mostra um dia.

### `kb_people()`

Quem é quem, lido do grafo e nunca de texto corrido: uma linha por pessoa, com papel, empresa, o que constrói, desenha, conhece e decide, a quem responde e em que épicos trabalha. Em texto para o time, cite o papel, não a pessoa.

### `kb_path(a, b)`

Como duas entidades estão ligadas: o caminho mais curto pelas relações, com até 4 passos.

### `kb_entity(name)`

A ficha de uma entidade, sistema, ambiente, pessoa ou id: outros nomes, documento que a define, menções mais novas, entidades que aparecem junto e fatos atuais.

### `kb_related(ref)`

Os vizinhos de um documento ou id: o que ele cita, quem o cita e o que aponta para ele.

### `kb_order(a, b)`

Qual de dois fatos é mais novo, e por qual relógio: o momento em que cada um aconteceu ou, quando isso não dá para saber, o momento em que foi escrito. Use antes de confiar em um de dois fatos que discordam.

## Acompanhar mudanças

O que é novo, e o que foi substituído.

### `kb_recent(days=7)`

O que mudou nos últimos dias: os arquivos, com a contagem de linhas e a primeira linha alterada, e depois as gravações no grafo.

### `kb_history(ref)`

As versões de um arquivo vivo (documento, cópia de artefato, decisão), com diferenças curtas e os trechos que uma versão mais nova substituiu.

### `kb_layers()`

As camadas da memória e como elas se ligam: fatos por camada, os nós em que se apoiam, entidades em comum, grupos de entidades que andam juntas e o que a ontologia aprendeu com o uso.

## Gravar

Toda gravação é conferida com a ontologia e registrada. Nada é apagado.

### `kb_fact_put(key, text, refs, as_of='', section='', supersedes='', priority=0, layer='', derived_from=[], confidence=0.0)`

Guarda um fato que a pessoa dona confirmou.

- `key` é o assunto, `text` é o fato e `refs` diz de onde vem. Sem fonte, a gravação é recusada. O que parece uma credencial também.
- O fato atual com a mesma chave é encerrado e vira história.
- `as_of` é quando aconteceu, com hora e fuso quando se sabe. Um fato que aconteceu antes do atual entra na história e não o substitui, a menos que você use `supersedes`.
- `priority`: 1 é regra fixa, 3 é pano de fundo.
- A camada é lida das fontes. Uma reunião, regra ou chamado citado vira um nó do grafo.
- A resposta mostra fatos parecidos em outras chaves: leia e encerre o que não vale mais.
- Uma conclusão sua leva `derived_from` (os fatos em que se apoia) e `confidence`. Ela é sempre mostrada como inferência.

Nunca guarde segredos nem dados de saúde. Um fato marcado como pessoal é só para a pessoa dona.

### `kb_fact_close(fact_id, why, replaced_by='')`

Encerra um fato que não vale mais e não tem substituto na mesma chave. Ele fica na história, com o motivo. Para trocar um fato, use `kb_fact_put` na mesma chave.

### `kb_fact_when(fact_id, as_of, source)`

Acerta o momento em que um fato aconteceu, a partir da fonte que informa a hora: uma mensagem, o fim de uma reunião, um merge, um comentário. O texto e o momento da escrita não mudam. Um fato que aconteceu em outro dia é um fato novo.

### `kb_fact_pin(fact_id, priority)`

Define quão cedo um fato aparece: 1 regra fixa, 2 normal, 3 pano de fundo. Não muda texto nenhum.

### `kb_link(source, relation, target, ref='', as_of='', end=False, note='')`

Liga duas entidades com um tipo de relação da ontologia, como `has_role`, `builds`, `part_of` ou `depends_on`. Uma relação de valor único encerra a anterior; uma que se encadeia recusa círculos. `end=true` encerra a relação, que fica na história. Guarde só o que alguém afirmou: o resto é deduzido na leitura.

### `kb_entity_put(name, entity_type, aliases=None, about='')`

Cria uma entidade de um tipo conhecido, ou acrescenta outros nomes ou uma definição. O papel de uma pessoa é uma relação, não parte da definição.

### `kb_note(text, topic='general')`

Guarda uma conclusão duradoura e confirmada, como nota. Nunca segredos nem dados pessoais.

### `kb_artifact_put(ref, markdown, version='', title='', status='', url='', kind='')`

Guarda uma cópia nova de um artefato vivo, em markdown, por exemplo depois de ler ou editar um documento ou uma apresentação. A versão anterior fica na história.

## Cuidar da memória

Checagens e manutenção.

### `kb_check()`

Confere o grafo com a ontologia: fatos sem data ou fonte, dois fatos atuais na mesma chave, relações do tipo errado, círculos, uma pessoa com dois papéis, uma fonte da iniciativa sem quem constrói, sem arquitetura de dados ou sem épico, fatos velhos, palavras aposentadas ou sensíveis, credenciais, um nome que serve para duas entidades. Depois faz as perguntas de competência. Corrija todos os erros.

### `kb_ontology(section='')`

Mostra a ontologia, inteira ou uma parte. Ela evolui sozinha: um tipo de relação ou de entidade que uma gravação precisa é aprendido, datado e registrado. O que foi definido à mão não é mudado pela máquina, e nada é removido.

### `kb_consolidate()`

Manutenção para a hora calma: deixa uma linha por id em cada arquivo, leva as versões antigas para `history.jsonl` e confere o resultado. Não muda nenhum fato.

### `kb_bench()`

A velocidade do grafo: milissegundos por busca ordenada e por recarga.

### `kb_status()`

A saúde do índice: documentos por origem e situação, trechos, fatos, história, versão dos repositórios e última atualização.

### `kb_reindex(full=False)`

Atualiza o índice agora. Por padrão lê só o que mudou; `full` lê tudo de novo.

## Desenhar

Escolher uma figura e desenhar.

### `kb_visual_pick(need, k=3)`

Que figura responde a esta necessidade, e por quê. Descreva com palavras simples, em inglês ou português: "progresso do sprint", "comparar opções". A resposta diz quando usar, quando evitar, os dados necessários e um modelo.

### `kb_view_set(kind='architecture')`

As figuras que uma página costuma precisar, para usar o catálogo inteiro e não só caixas e setas. `kind`: `architecture`, `status`, `decision` ou `panel`. Só pule uma figura quando os fatos dela não existirem.

### `kb_diagram(template='', spec='', target='page')`

Desenha a figura. `template` é um dos modelos de `kb_diagram(target="list")`; `spec` é um JSON com título, nós, ligações e notas, aplicado sobre o modelo. São 45 tipos, de C4 e sequência a gantt, cascata e matriz de decisão. `target` diz onde ela vai: página interativa, quadro com várias figuras, SVG, documento, slides ou Mermaid. Toda figura leva a chave de leitura.

### `kb_icons(query='', limit=40)`

Procura no conjunto de ícones: marcas, ícones de interface e os seus arquivos. Cada resultado traz a origem e a licença.

## Escrever para outras pessoas

Checagens de texto e de títulos.

### `kb_comms_check(text, kind='message')`

Confere um texto em inglês com o estilo da casa, inglês britânico de negócios, antes de enviar ou publicar. Aponta grafia e datas americanas, falta de mensagem principal, ações sem responsável ou data, palavras ambíguas, clichês, frases longas demais e um dia da semana que não combina com a data. Dá uma nota de 0 a 100 e uma lista de achados.

### `kb_title_check(title, kind='card', labels=None)`

Confere o título de um chamado com o padrão de nomes da casa. `kind`: `card`, `epic` ou `initiative`. Devolve os problemas e uma sugestão, que só faz os consertos mecânicos.

### `kb_artifacts()`

Lista os artefatos vivos: situação, tipo, título, versão, data da cópia e link.

## Regras e nomes

A carta e o perfil da casa.

### `kb_charter_rule(name, section='', max_chars=6000)`

O texto atual de um princípio ou de uma página da carta, pelo nome do arquivo ou pelo id (P3, `data-handling`, `design-page`). Leia a regra aqui antes de aplicar.

### `kb_charter_check(text='', path='')`

Roda a checagem de desenhos da carta em um markdown, por texto ou caminho. `ran=false` quer dizer que a checagem não rodou: diga isso, e nunca conte como aprovada.

### `kb_charter_sync()`

Atualiza uma carta que fica em um clone próprio do git e diz em que commit ela está. Só avança, na `main`, com a pasta limpa. A carta que vem com o plugin é uma pasta comum: não há o que atualizar.

### `kb_house()`

O perfil da casa: empresa, plataforma, iniciativa, pessoa dona, pessoas, fontes, chamados e listas de nomes. Os nomes são lidos daqui, nunca de memória. `demo = true` enquanto a demonstração estiver carregada.
