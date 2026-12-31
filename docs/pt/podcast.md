[English](../podcast.md) | **Português**

# Um podcast diário para uma página

Algumas pessoas pensam melhor ouvindo. Este guia transforma uma página que você já tem, como um painel diário, em uma aula para ouvir.

## O que você ganha

- Uma gravação contínua, em várias partes, com um tocador na página.
- A página rola até cada figura enquanto a voz explica. O texto de cada frase fica na tela.
- Velocidade, partes, transcrição, e ele continua de onde você parou.
- Um episódio por dia. Os antigos ficam guardados.
- Vozes de um modelo aberto, no seu computador. Sem conta e sem limite.

## Teste em cinco minutos

Você precisa de Python 3.10 ou mais novo e do ffmpeg. A primeira vez baixa cerca de 350 MB (Kokoro). Um arquivo de voz com Supertonic baixa mais uns 500 MB (o modelo completo).

```bash
S=skills/corporate-podcast
mkdir -p site
echo '<!DOCTYPE html><title>Demo</title><body><h1>Load</h1><p id="load">One week asks for 50 hours. You have 34.</p></body>' > site/index.html
python3 $S/scripts/episode.py record $S/examples/demo.md site/ep/2026-01-15 --id 2026-01-15 --title "Demo" --say $S/examples/say.json
python3 $S/scripts/episode.py add site/index.html --after h1 --lang pt-BR
python3 $S/scripts/episode.py index site
python3 -m http.server -d site 8000
```

Abra `http://localhost:8000` e toque em **Ouvir tudo**. O exemplo é em inglês britânico, com uma frase em português.

## Com o seu assistente

Diga: "Faça o episódio de hoje do meu painel." Ele escreve o roteiro, conta quantos minutos tem, grava e confere. As regras que ele segue estão na [skill](../../skills/corporate-podcast/SKILL.md), em inglês.

## O que faz um áudio ser bom

- **Ele ensina, não descreve.** Em cada figura: a pergunta, a afirmação, por que é assim, um exemplo, onde engana, o que fazer. Nunca uma lista de caixas e cores.
  - Vazio: "Este é um gráfico de barras. A primeira semana tem 32 horas. A segunda tem 51."
  - Aula: "Três semanas pedem mais horas do que você tem. Perto do limite, a espera explode. Então a pergunta é qual trabalho muda de data."
- **Ele fica mais rápido a cada dia.** Cada frase é gravada uma vez e guardada. O que muda (datas, números, nomes) fica em frases curtas separadas, e amanhã só elas são gravadas. Uma boa explicação é guardada palavra por palavra e usada de novo.
- **Longo por ter profundidade.** Motivo, exemplo, limite e prática. Nunca repetição.
- **É conferido sem ouvidos.** Um transcritor escreve o que ouviu e você compara. Se a voz é agradável, só uma pessoa diz.

As regras completas, com exemplos e uma tabela por tipo de figura, estão em inglês: [good-audio.md](../../skills/corporate-podcast/references/good-audio.md).

## Para gravar em português

Use os exemplos prontos: [say.pt-BR.json](../../skills/corporate-podcast/examples/say.pt-BR.json) e [demo.pt-BR.md](../../skills/corporate-podcast/examples/demo.pt-BR.md). O português sai com o Supertonic 3 (`{"supertonic": 3}`) e as frases inteiras em inglês, com a Emma, do Kokoro (`[["bf_emma", 1]]`).

A regra: nunca trocar de idioma no meio da frase. Cada troca deixa um buraco no som. Escreva a palavra inglesa do jeito que ela soa, em `respell`: `"merge": "mârge"`. Assim a frase sai de uma vez. Só coloque ali o que sai errado: muitas palavras já saem certas.

## Página e áudio nunca discordam

`episode.py sign` guarda o que cada figura dizia no dia da gravação. `episode.py check` compara de novo antes de você publicar. Se uma figura mudou, ele diz qual e para. A página também avisa quem ouve.

## O que ele não faz

- **Ele não se ouve.** Um nome pode sair errado. Escreva no arquivo de voz como deve soar e grave de novo: só as frases que mudaram são gravadas.
- **É rápido em chips da Apple e mais lento nos outros.** Em um M4, a voz em português fez 52,7 minutos de fala em 172 segundos, no Neural Engine. Nos outros computadores, uma hora de áudio leva de vinte minutos a mais de uma hora.
- **Não é uma pessoa.** Ouça um trecho curto em várias vozes antes de escolher.

Modelos de voz: [Kokoro](https://github.com/hexgrad/kokoro), Apache 2.0, por meio do [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx), MIT; [Supertonic 3](https://huggingface.co/Supertone/supertonic-3), OpenRAIL-M, por meio do [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx), Apache 2.0. A licença OpenRAIL-M lista usos que não são permitidos: leia antes de publicar.
