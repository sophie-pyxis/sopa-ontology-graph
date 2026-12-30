[English](../../charter/README.md) | **Português**

# A carta

Um conjunto pequeno de regras para desenhar trabalho com dados. Vem com o SOPA como exemplo que funciona e como ponto de partida sensato. Troque pela sua: aponte `charter.path`, no perfil da casa, ou `SOPA_CHARTER` para qualquer pasta com as mesmas três partes.

| Parte | O que guarda |
|---|---|
| `principles/` | Oito regras curtas. Valem mais do que qualquer outra coisa na memória. |
| `reference/` | Como aplicar: a página de desenho, palavras para dados, exceções. |
| `check_design.py` | Uma checagem de que a página de desenho tem o que quem revisa precisa. |

Ordem quando dois textos discordam: a carta, depois os registros de decisão aceitos (ADRs) e os padrões da plataforma, depois as regras da casa. Uma regra só pode ser quebrada por uma exceção registrada.

Esta página reúne a carta inteira em português. A memória usa os arquivos em inglês, da pasta [`charter/`](../../charter).

## Os oito princípios

### P1. Todo conjunto de dados tem uma pessoa responsável

**Por quê.** Um conjunto sem responsável se estraga: ninguém percebe quando está errado.

1. Dê nome a um papel que responde por cada conjunto. Um grupo pode ajudar; um papel responde.
2. Escreva o responsável no desenho e no catálogo, com as mesmas palavras.
3. Quando a pessoa sair do papel, dê nome à próxima antes de a passagem terminar.

**Pergunte: quem seria avisado primeiro se esta tabela estivesse errada hoje à noite?**

### P2. Guarde o que chegou, do jeito que chegou

**Por quê.** Só dá para explicar um número se for possível voltar ao que a origem mandou.

1. Guarde os dados que chegam antes de mudar qualquer coisa.
2. Corrija erros em um passo posterior, nunca no original guardado.
3. Registre quando cada lote chegou e de onde.

**Pergunte: conseguiríamos refazer o relatório de ontem com o que guardamos?**

### P3. Uma palavra, um sentido

**Por quê.** Dois times que usam uma palavra para duas coisas terão razão os dois, e mesmo assim vão discordar.

1. Defina um termo uma vez, em um lugar, e aponte para ele.
2. Se uma palavra já tem dois sentidos, mude o nome de um deles.
3. Ponha a unidade e o fuso horário no nome ou no tipo.

**Pergunte: uma pessoa nova no time leria o nome desta coluna como nós lemos?**

### P4. Colete o mínimo de dados que responde à pergunta

**Por quê.** Dado que não existe não vaza e não custa nada para guardar.

1. Diga a pergunta antes de pedir o campo.
2. Deixe os campos pessoais de fora, a não ser que a pergunta precise deles.
3. Dê a cada conjunto uma data de fim, ou um motivo para não ter.

**Pergunte: que pergunta fica sem resposta se tirarmos este campo?**

### P5. Mostre a idade dos dados

**Por quê.** Um número velho que parece novo é pior do que uma lacuna.

1. Mostre o horário da última carga boa ao lado do resultado.
2. Combine com quem lê a idade aceitável, em horas.
3. Quando o dado passar dessa idade, diga isso na página.

**Pergunte: como quem lê perceberia que a carga de ontem à noite falhou?**

### P6. Prefira a mudança que dá para desfazer

**Por quê.** O primeiro desenho é um palpite. Faça com que seja barato corrigir.

1. Entregue em passos que funcionem cada um sozinho.
2. Escreva o caminho de volta antes do caminho de ida.
3. Trate um passo sem volta como uma decisão: registre.

**Pergunte: o que fazemos às nove da noite se isto der errado?**

### P7. Decida por escrito

**Por quê.** Uma decisão que ninguém encontra será tomada de novo, de outro jeito.

1. Escreva a escolha, o motivo e as opções que perderam.
2. Ponha uma data e o papel que decidiu.
3. Quando ela mudar, escreva um registro novo e aponte o antigo para ele. Não edite o antigo.

**Pergunte: quem chegar no ano que vem conseguiria aprender o porquê?**

### P8. Escreva o que você quer dizer

**Por quê.** Indiretas custam tempo a todo mundo, e falham com muita gente.

1. Diga o pedido na primeira frase.
2. Use datas completas, papéis com nome e uma palavra por ideia.
3. Marque o que se sabe, o que é suposição e o que não se sabe.

**Pergunte: isto continuaria claro para quem lê cada palavra ao pé da letra?**

## Palavras para o cuidado com dados

| Palavra | Sentido aqui |
|---|---|
| dado pessoal (*personal data*) | tudo o que aponta para uma pessoa viva: nome, telefone, e-mail, número de crachá |
| mascarar (*mask*) | trocar um valor para que quem lê não consiga recuperar, sempre do mesmo jeito |
| restringir (*restrict*) | manter o valor e limitar quem pode ler |
| prazo de guarda (*keep period*) | quanto tempo o dado fica antes de ser apagado, contado da chegada |
| atualidade (*freshness*) | a idade da última carga boa no momento em que alguém olha |

Diga qual delas vale para cada conjunto. "Tratado com segurança" não é resposta: não dá nome a nenhuma ação.

## A página de desenho

Um arquivo markdown por desenho. Ele está completo quando alguém que não estava na sala consegue aprovar, recusar ou construir.

O cabeçalho tem `title`, `status` (`draft`, `review`, `accepted` ou `retired`), `owner` (um papel, não uma pessoa), `version` (número inteiro) e `updated` (AAAA-MM-DD). As seções vêm nesta ordem, com os títulos em inglês, porque a checagem procura por eles:

1. **Purpose** (finalidade): a pergunta que o desenho responde, em uma ou duas frases.
2. **Scope** (escopo): o que entra e o que fica fora.
3. **Context** (contexto): o que existe hoje e o que obriga a mudar.
4. **Design** (desenho): as partes, o que cada uma faz e uma figura.
5. **Data handling** (cuidado com dados): dados pessoais, acesso, prazo de guarda, atualidade.
6. **Alternatives** (alternativas): o que mais foi considerado e por que perdeu.
7. **Risks** (riscos): o que pode dar errado, como seria notado, o que acontece então.
8. **Rollout** (entrega): os passos, e o caminho de volta de cada um.
9. **Open questions** (perguntas abertas): cada uma com um papel e uma data.
10. **Changelog** (histórico): uma linha por versão, a mais nova em cima: `- v2 (2025-10-14): o que mudou`.

Para mudar uma página, aumente `version` em um, ajuste `updated` e acrescente uma linha ao histórico. Uma página aceita muda por revisão, como uma nova.

`python3 charter/check_design.py meu-desenho.md` lista erros (é preciso corrigir) e avisos (leia e decida). Um resultado limpo significa que a página está completa. Não significa que o desenho está certo: isso quem decide é uma pessoa.

## Exceções

Uma regra que ninguém pode quebrar nunca será quebrada em silêncio. Por isso a exceção é permitida, e é escrita.

Uma exceção dá nome a cinco coisas: a regra, o que será feito no lugar, o motivo, o papel que permitiu e a data em que termina. Ela fica na página de desenho, em Risks, em uma linha que começa com `Exception:`.

Uma exceção sem data de fim é uma mudança da regra. Nesse caso, proponha a mudança.
