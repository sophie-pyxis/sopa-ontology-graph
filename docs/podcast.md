**English** | [Português](pt/podcast.md)

# A daily podcast for a page

Some people think better when they listen. This guide turns a page you already have, such as a daily panel, into a class you can hear.

## What you get

- One continuous recording, in several parts, with a player on the page.
- The page scrolls to each figure as the voice explains it. The text of each sentence is on screen.
- Speed, parts, transcript, and it continues where you stopped.
- One episode per day. The old ones stay.
- Voices made by an open model, on your computer. No account and no limit.

## Try it in five minutes

You need Python 3.10 or newer and ffmpeg. The first run downloads about 350 MB (Kokoro). A say file with a Supertonic voice adds about 500 MB (the full model).

```bash
S=skills/corporate-podcast
mkdir -p site
echo '<!DOCTYPE html><title>Demo</title><body><h1>Load</h1><p id="load">One week asks for 50 hours. You have 34.</p></body>' > site/index.html
python3 $S/scripts/episode.py record $S/examples/demo.md site/ep/2026-01-15 --id 2026-01-15 --title "Demo" --say $S/examples/say.json
python3 $S/scripts/episode.py add site/index.html --after h1
python3 $S/scripts/episode.py index site
python3 -m http.server -d site 8000
```

Open `http://localhost:8000` and press **Listen to all**.

## With your assistant

Say: "Make today's episode of my panel." It writes the script, tells you how many minutes it has, records it and checks it. The rules it follows are in [the skill](../skills/corporate-podcast/SKILL.md).

## What makes it good

- **It teaches, it does not describe.** At each figure: the question, the claim, why it is so, an example, where it misleads, what to do. Never a list of boxes and colours.
- **It gets faster.** A sentence is recorded once and kept. Facts that change go in short sentences of their own, so tomorrow only those are recorded. Good explanations are kept word for word and used again.
- **It is checked without ears.** A speech recogniser writes down what it heard, and you compare.

The full rules, with examples: [good-audio.md](../skills/corporate-podcast/references/good-audio.md).

## Two engines, one rule

Kokoro is best for British English. Supertonic 3 is best for Portuguese, and speaks 31 languages. You choose voice by voice in the say file: `[["bf_emma", 1]]` or `{"supertonic": 3}`.

The rule: never change language in the middle of a sentence. Each change leaves a gap. Write the foreign word as it sounds instead, in `respell`, and the sentence comes out in one breath. For Portuguese with English terms, use [say.pt-BR.json](../skills/corporate-podcast/examples/say.pt-BR.json) and [demo.pt-BR.md](../skills/corporate-podcast/examples/demo.pt-BR.md).

## Page and sound never disagree

`episode.py sign` stores what each figure said on the day of the recording. `episode.py check` compares again before you publish. When a figure changed, it names it and stops. The page also tells the listener.

## What it cannot do

- **It cannot hear itself.** A name may come out wrong. Write how it should sound in the say file and record again: only the sentences that changed are recorded.
- **It is fast on Apple chips, and slower elsewhere.** On an M4 the Portuguese voice made 52.7 minutes of speech in 172 seconds, on the Neural Engine. On other computers an hour of sound takes from twenty minutes to more than an hour.
- **It is not a person.** Listen to a short passage in several voices before you choose.

Speech models: [Kokoro](https://github.com/hexgrad/kokoro), Apache 2.0, through [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx), MIT; [Supertonic 3](https://huggingface.co/Supertone/supertonic-3), OpenRAIL-M, through [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx), Apache 2.0. The OpenRAIL-M licence lists uses that are not allowed: read it before you publish.
