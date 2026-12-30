[English](../privacy.md) | **Português**

# Privacidade

**A sua memória fica no seu computador.** O servidor lê e grava arquivos em `~/.sopa` e no seu espaço de trabalho. Não tem conta, telemetria nem serviço de rede: ele conversa com o seu cliente pela entrada e saída padrão.

## O que pode sair do seu computador

| Quando | O quê | Para onde | Como evitar |
|---|---|---|---|
| sempre, por projeto | as respostas das ferramentas | o seu assistente e, portanto, a empresa que roda o modelo | não guarde na memória o que essa empresa não pode ver |
| primeiro uso | um pedido do modelo de embeddings | o servidor de modelos usado pelo fastembed (Hugging Face ou Google Cloud Storage) | `SOPA_NO_EMBED=1` |
| primeiro uso | pedidos do Python e das bibliotecas | os servidores que o uv usa, entre eles o PyPI | instale antes |
| só se a sua carta de regras for um clone git | `git fetch` | o seu próprio servidor git | use uma pasta comum |
| só se você rodar | `scripts/fetch_aws_icons.py` | aws.amazon.com | não rode |

Uma página aberta no navegador não pede nenhum recurso externo. As fontes são as do seu sistema.

## O que a memória recusa

Um fato, ou uma nota de relação, que pareça senha, token ou chave privada é recusado. `kb_check` avisa sobre palavras que sugerem dados de saúde. Essas checagens pegam os casos comuns. Não pegam tudo: não cole segredos.

## Pessoal e compartilhado

Arquivos em `context/personal/` e `sources/personal/`, e fatos cuja chave começa com `personal` ou `panel`, são marcados como **pessoais**. As skills nunca os usam em texto para outras pessoas. A marca é uma regra para o assistente, não uma tranca: quem consegue ler os seus arquivos consegue lê-los.

## Pessoas que não são você

A memória pode guardar fatos sobre colegas. Fique no que fazem no trabalho e no que disseram lá. Nada de saúde, de vida privada nem de palpites sobre caráter. O espelho do painel guarda notas datadas do que colegas citados disseram e fizeram, com uma leitura de cada uma. Mantenha essa página privada e escreva só o que você defenderia diante da pessoa.

Veja o que o seu empregador e a sua lei permitem antes de guardar aqui dados do trabalho.

## Apagar

Apague `~/.sopa` e o seu espaço de trabalho, e tudo neste computador se vai.

Tirar **uma** coisa exige mais cuidado, porque a memória guarda cópias de propósito. Feche o assistente antes. Depois procure o texto em todos estes lugares:

| Onde | O que guarda |
|---|---|
| `_graph/facts.jsonl`, `history.jsonl`, `log.jsonl` | o fato, as versões antigas e o registro da gravação |
| `_graph/nodes.jsonl`, `edges.jsonl` | nomes, definições e notas de relações |
| `_graph/backup/` e `_graph/export/`, se existirem | cópias de visões antigas |
| `analysis/current-facts.md` | a visão; é escrita de novo a partir do grafo |
| `sources/`, `context/`, `artifacts/`, `~/.sopa/notes/` | o arquivo de onde veio o fato, e cópias de páginas |
| `~/.sopa/index-*.sqlite` | o índice de busca; apague o arquivo, ele é refeito |

Isto acha a maior parte: `grep -rl "o texto" ~/.sopa seu-espaco`. Apague o índice de qualquer forma: a busca por significado pode guardar um rastro que o grep não acha.

Três lugares ficam fora desta lista: o histórico do git, se você guarda o espaço lá; os seus próprios backups; e as conversas em que o assistente já leu o texto.
