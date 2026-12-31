[English](../../CHANGELOG.md) | **Português**

# Histórico de mudanças

Este projeto segue o [Versionamento Semântico](https://semver.org/lang/pt-BR/).

## Ainda sem versão

- `corporate-podcast`: um segundo motor de voz aberto, o Supertonic 3, para português e mais 30 idiomas. Termos em inglês saem dentro da frase em português, sem buraco no som (`respell`). Exemplos em português: `say.pt-BR.json` e `demo.pt-BR.md`.
- `corporate-podcast`: regras para um áudio que ensina e fica mais rápido (`references/good-audio.md`): oito passos para uma figura, o que ensinar em cada tipo, frases escritas para serem reaproveitadas, conferência com um transcritor.
- `corporate-podcast`: som em 44,1 kHz e 96 kbps, modelo Supertonic completo e o mesmo volume em todas as frases. A primeira versão (24 kHz, 24 kbps) soava abafada.
- `corporate-podcast`: em chips da Apple, a voz em português roda no Neural Engine (`neural_engine.py`): 52,7 minutos de fala em 172 segundos em um M4. Outros computadores usam a CPU, com o mesmo modelo.
- Skill nova `corporate-podcast`: uma página vira uma aula para ouvir, com um episódio por dia. Vozes abertas, gravadas no seu computador; a página acompanha a voz; uma checagem recusa a página que tem o áudio atrasado. Guia em [português](podcast.md) e em [inglês](../podcast.md).
- Skill nova `corporate-architect-practice`: níveis de decisão e quem aprova, registros de decisão, comitê de revisão, ritmo da semana, mapas de capacidades e de pessoas interessadas, uma checagem entre domínios, influência sem autoridade, os primeiros 90 dias.
- `decision_check.py`: confere um registro de decisão com o nível dele, ou sugere um nível. Aceita títulos em inglês e em português; níveis e papéis podem ser trocados pelos seus.
- `decision_check.py` também aconselha: uma decisão que não se compromete, um motivo sem lado de negócio, um pedido de comentários sem data de encerramento, dados pessoais no texto. `--security` sobe o nível sugerido.
- Onze livros de base com páginas, uso e dúvida, citados pela skill de arquitetura (`references/books.md`), e em português (`docs/pt/books.md`).
- `corporate-ontology`: uma palavra com dois sentidos. `corporate-exec-comms`: faixas, linhas de base, metas e poucos cenários.
- Privacidade: a lista completa dos lugares que guardam cópia, para remover uma coisa. O texto anterior esquecia as cópias de segurança, as notas e as fontes.
- Todos os guias em inglês e em português: ontologia, formato dos dados, ferramentas, skills, design neuroinclusivo, painéis, carta, segurança, como contribuir e este histórico, em `docs/pt/`.
- Links entre o SOPA e os outros repositórios que mostram a mesma ideia.
- Guia para arquitetura ([docs/pt/architect-practice.md](architect-practice.md)), dois registros de exemplo e duas figuras, na página pública e nos dois READMEs.
- Lista de skills agrupada por finalidade, com uma frase para dizer em cada uma.
- `corporate-visuals`: um guia para páginas que também podem ser ouvidas (`references/narration.md`).
- Página pública em inglês e português, com figuras animadas e uma parte em que você escolhe um dia.
- README com figuras, e a versão em português.
- Demonstração: a troca de quem constrói, em 30 de setembro, cita a fonte certa, F008.

## 1.0.0

Primeira versão pública.

- Servidor de memória com 39 ferramentas: um grafo de conhecimento com ontologia, origem, respostas "na data de" e história; busca por palavras e por sentido.
- Checagens: formas, perguntas de competência, uma para desenhos, uma para inglês britânico de negócios e uma para títulos de chamados.
- Motor de figuras com 45 tipos, dez modelos e uma checagem no navegador.
- Scripts que montam o painel diário com o espelho, o resumo semanal e a pauta de liderança.
- 12 skills.
- Uma empresa fictícia de demonstração, um espaço de trabalho vazio e uma carta pequena.
- Manifestos para o padrão Agent Plugins, Claude Code, Codex e Gemini CLI.
