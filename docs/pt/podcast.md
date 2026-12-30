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

Você precisa de Python 3.10 ou mais novo e do ffmpeg. A primeira vez baixa cerca de 350 MB.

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

## Para gravar em português

Troque as línguas no arquivo de voz: `"main": "pt-br"` e `"second": "en-gb"`. Em `voices`, use `pf_dora` como voz principal e `bf_emma` em `second`. As palavras inglesas do seu trabalho, como "merge", entram em `keep`: a voz brasileira passa a falar cada uma com o som do inglês.

## Página e áudio nunca discordam

`episode.py sign` guarda o que cada figura dizia no dia da gravação. `episode.py check` compara de novo antes de você publicar. Se uma figura mudou, ele diz qual e para. A página também avisa quem ouve.

## O que ele não faz

- **Ele não se ouve.** Um nome pode sair errado. Escreva no arquivo de voz como deve soar e grave de novo: só as frases que mudaram são gravadas.
- **Não é rápido em todo computador.** Uma hora de áudio leva de vinte minutos a mais de uma hora.
- **Não é uma pessoa.** A voz em português é mais simples do que as britânicas.

Modelo de voz: [Kokoro](https://github.com/hexgrad/kokoro), Apache 2.0, por meio do [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx), MIT.
