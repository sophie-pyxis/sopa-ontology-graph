[English](../architect-practice.md) | **Português**

# Para arquitetura: decisões, revisões e mapas

Muita gente de arquitetura precisa conseguir boas decisões sem dar ordens. A skill `corporate-architect-practice` guarda um jeito de trabalhar para isso. Esta página mostra o que ela faz, com exemplos da empresa de demonstração.

**Com pressa?** Pergunte ao seu assistente: "Qual é o nível desta decisão, e quem aprova?" Depois cole a decisão.

![Cinco níveis de decisão, de um componente até a organização inteira, cada um com os papéis que aprovam](../img/pt/levels.svg)

## O que você pode pedir

| Diga isto | Você recebe |
|---|---|
| "Qual é o nível desta decisão?" | o nível, os papéis que aprovam e o que o registro precisa ter |
| "Confira esta ADR." | o que falta, cada item com o texto a acrescentar |
| "Prepare a revisão de terça." | uma pauta, ou uma ata pronta para enviar |
| "Estou só reagindo a pedidos." | uma semana com o seu próprio trabalho em primeiro lugar |
| "Desenhe um mapa de capacidades." | o mapa, com a evidência por trás de cada nota |
| "O que falta nesta decisão?" | seis perguntas, uma por domínio |
| "Dizem que estou bloqueando." | o que provavelmente está acontecendo, um movimento e uma frase para dizer |
| "Que livro ajuda com isso?" | um livro, as páginas e uma pergunta para responder depois |
| "Começo em arquitetura na segunda." | a fase em que você está e o próximo artefato dela |

Ela responde uma coisa por vez e termina com um próximo passo.

## Ache o nível

1. Pergunte até onde a decisão vai: um componente, um sistema, uma plataforma, uma área de negócio ou a organização.
2. É difícil desfazer? Suba um nível.
3. Muda um orçamento ou o roadmap? Pelo menos nível 4.
4. Dado pessoal passa de um componente, ou a segurança muda? Pelo menos nível 3.

O mesmo pela linha de comando, na pasta deste repositório. A resposta sai em inglês:

```bash
python3 skills/corporate-architect-practice/scripts/decision_check.py --suggest --scope system --hard-to-undo --personal-data
```

```text
Level 3 Platform: scope is system; hard to undo: one level up
Approved by: Architect
The record also needs: a request for comments, a cost estimate, what it opens to attack, a personal-data analysis
```

Ou seja: nível 3, aprovado por arquitetura, com pedido de comentários, estimativa de custo, o que fica exposto a ataque e análise de dados pessoais.

## Confira um registro

A skill traz dois exemplos: [um registro completo](../../skills/corporate-architect-practice/examples/complete.md) e [o mesmo registro com duas faltas](../../skills/corporate-architect-practice/examples/incomplete.md).

```bash
python3 skills/corporate-architect-practice/scripts/decision_check.py skills/corporate-architect-practice/examples/incomplete.md
```

```text
Level 3 Platform, approved by: Architect
MISSING  options: name at least two, each with the reason it was not chosen
MISSING  cost: a cost estimate
```

`MISSING` é obrigatório naquele nível; aqui faltam a segunda opção e o custo. `LOOK AT` é conselho. Ele aparece quando:

- a decisão hesita ("talvez devêssemos");
- o motivo é só técnico, sem nada sobre custo, prazo, risco ou usuários;
- um pedido de comentários não tem data para encerrar;
- só há ganhos na lista;
- há um e-mail ou um número de documento no texto.

O código de saída é 1 quando falta algo obrigatório, e por isso um pipeline pode usar.

O registro precisa de uma linha com o nível, como `Nível: 3`, ou você passa `--level 3`. Os títulos podem estar em inglês ou em português.

**O que ela não faz.** Ela lê a estrutura, não a qualidade. Um registro completo ainda pode guardar uma decisão ruim.

## Use os seus níveis e papéis

Escreva em um arquivo e passe `--rules meus-niveis.json`. Os cinco níveis são obrigatórios.

```json
{
  "1": {"name": "Time", "approvers": ["Líder do Time"], "needs": []},
  "2": {"name": "Sistema", "approvers": ["Líder do Time"], "needs": []},
  "3": {"name": "Compartilhada", "approvers": ["Arquitetura"], "needs": ["comments", "cost"]},
  "4": {"name": "Área", "approvers": ["Arquitetura", "Negócio"], "needs": ["comments", "cost", "data"]},
  "5": {"name": "Empresa", "approvers": ["Arquitetura", "Jurídico"], "needs": ["comments", "cost", "security", "data", "review"]}
}
```

`needs` aceita `comments` (comentários), `cost` (custo), `security` (segurança), `data` (dados pessoais) e `review` (data de revisão).

## Olhe a decisão por todos os lados

![Uma decisão ligada a integração, dados, nuvem, IA, segurança e custo, cada um com uma pergunta](../img/pt/domains.svg)

Passe uma decisão de nível 3 ou maior pelas seis perguntas. A maioria das respostas é "sem efeito". Anote isso: é um resultado.

## Onde ela para

- **As suas regras vencem.** A ordem é a carta de regras, depois os seus registros de decisão, depois esta skill. Se a sua empresa já tem um processo de revisão, a skill usa esse processo e não abre outro.
- **Mapas de pessoas são privados.** Nunca entram no grafo, em um tíquete ou em uma página para outras pessoas.
- **É sobre clareza, não sobre vencer.** Ela não ajuda a conduzir alguém sem que a pessoa saiba.
- **Livro é explicação, não prova.** Cada ideia emprestada diz o livro e as páginas, e [a lista](books.md) diz do que duvidar.
- **Alguns números são ponto de partida.** A divisão 60/40 da semana e as fases dos primeiros 90 dias vêm da prática, não de um estudo.

## Leia as partes

Estes arquivos são instruções para o assistente e estão em inglês.

| Arquivo | O que tem |
|---|---|
| [decisions.md](../../skills/corporate-architect-practice/references/decisions.md) | níveis, quem aprova, as partes de um registro |
| [rhythm.md](../../skills/corporate-architect-practice/references/rhythm.md) | a semana, o conselho de revisão, os riscos, o golden path |
| [maps.md](../../skills/corporate-architect-practice/references/maps.md) | capacidades e stakeholders |
| [domains.md](../../skills/corporate-architect-practice/references/domains.md) | os seis domínios, sistemas antigos, IA |
| [influence.md](../../skills/corporate-architect-practice/references/influence.md) | conflitos, frases para momentos difíceis, sinais de atenção |
| [new-role.md](../../skills/corporate-architect-practice/references/new-role.md) | os primeiros 90 dias |
| [Livros](books.md) | onze livros: páginas, uso e dúvida, em português |
