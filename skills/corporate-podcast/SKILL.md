---
name: corporate-podcast
description: Use when the user wants a page they can hear - a daily panel, a report, a lesson, a meeting preparation - as one continuous recording, or asks for "the podcast", "the audio", "today's episode", "read this page to me as a class", "o podcast do painel", "a aula do dia", or to update a page that already has a recording. Writes a class about the page (what each figure claims, why, where it misleads, what to do next), records it with open voices on this computer, checks that sound and page say the same, and keeps one episode per day.
---

# A page that teaches: one episode a day

The page stays complete without sound. The episode goes deeper than the page: it is a class about it, and never a list of what is on screen. Sound and page are one delivery: when one changes, both are published.

## Shape
Ninety minutes is a good daily limit: it fits in a working day. Four blocks:

| Block | Min | What it does |
|---|---|---|
| Opening | 25 | the day, what changed, the figures that matter, one sentence per point of view |
| Coach | 20 | the listener: people, energy, focus, how to take a place in the room |
| Class of the day | 30 | one subject in depth, with a beginning, a middle and an end |
| Language or practice | 15 | speaking aloud: sentences for the next meeting, with pauses to repeat |

Rotate the class: Monday engineering, Tuesday leadership, Wednesday architecture, Thursday product and project, Friday a guest. What changes daily is daily; what changes slowly is weekly and deep. For one meeting, make a separate recording of at most thirty minutes: how it should go, the lines to say, the likely questions, what to do after.

## Writing for the ear
**Read `references/good-audio.md` first**: an empty description next to a real class, eight moves to teach a visual, what to teach for each kind of figure, and how to write so that tomorrow records less.
1. At a figure, teach four things: what it claims, why it is true, where it can mislead, what to do differently. Never describe colours, never read labels one by one. A diagram read box by box is noise.
2. One concept at a time, with its author and year, applied to a dated fact of the listener's work. Cite only what you are sure of. Say when an example is invented.
3. Every voice works for the listener. What is missing comes with the next step.
4. Facts come from the page's data of the day. An interpretation says that it is one. A quote is exact words from a record; never put invented words in a real person's mouth.
5. Short sentences, one idea per paragraph. Two or three pauses per class to think or repeat.
6. Leave out health, private life, credentials, meeting links and anything the listener did not put on the page.
7. Open every day with what changed. Reuse a class only after its facts are up to date.

## Script
```
# opening | Good morning | host
@ #fig-load
The chart says three weeks pass the hours you have. Fifty-one hours do not fit in thirty-four.

guest> A queue does not grow in a straight line. Near full use, the wait explodes.

{{pause:10}}

In Portuguese you would say: [[a fila não cresce em linha reta]].
```
`# id | title | voice` opens a part. `@ <CSS selector>` makes the page scroll to that figure. `voice> text` changes the voice for one paragraph. `[[...]]` goes to the second language. A full example: `examples/demo.md`, with its voices in `examples/say.json`.

## Record, sign, check, publish
```bash
S=skills/corporate-podcast/scripts/episode.py
python3 $S record script.md site/ep/2026-01-15 --id 2026-01-15 --title "Today" --say say.json --count      # minutes first
python3 $S record script.md site/ep/2026-01-15 --id 2026-01-15 --title "Today" --say say.json --min 85
python3 $S add site/index.html --after "h1" --name "My panel"                                              # once per page
python3 $S index site && python3 $S sign site 2026-01-15 && python3 $S check site 2026-01-15
```
- **`check` before every publish.** It fails when a figure changed after the recording. Then rewrite what speaks of it and record again: only new sentences are recorded.
- Needs Python 3.10 or newer, ffmpeg, and Playwright for `sign` and `check`. The first run downloads the open models that the say file uses: about 350 MB for Kokoro, about 500 MB for Supertonic (full model). After that, nothing leaves the computer.
- Ninety minutes take from half an hour to two hours to record, by processor. It continues where it stopped.
- Never delete old `ep/` folders without asking: they are the archive. About 43 MB per hour at 96 kbps.
- Recorder down: keep yesterday's page with yesterday's sound, and say so.
- You cannot hear the result. Ask the listener for words that came out wrong, and fix them in the say file (`respell` for Supertonic; `replace` and `keep` for Kokoro).

## Voices
`say.json` sets the languages, speeds and voices. Two open engines, chosen voice by voice, both on this computer, with no account and no quota:

| Engine | In the say file | Best for |
|---|---|---|
| Kokoro (Apache 2.0) | a blend: `[["bf_emma", 0.6], ["bf_isabella", 0.4]]` | British and American English |
| Supertonic 3 (OpenRAIL-M) | a speaker, 0 to 9: `{"supertonic": 3}` | Portuguese and 30 other languages |

- **Never change language inside a sentence.** Two recordings joined in the middle leave a gap the ear notices. A foreign word stays in the sentence and is written as it sounds, in `respell`: `"merge": "mârge"`. Up to three words in `[[...]]` do the same by themselves; a full sentence changes voice.
- Put in `respell` only what comes out wrong. Test each spelling in four different sentences and let a speech recogniser (Whisper, for example) write what it heard: a spelling can be right in one sentence and turn into another word, even a rude one, in the next. Many words need nothing.
- **Generate nothing twice.** Every recorded sentence stays in the cache folder (`~/.cache/corporate-podcast/clips`): keep it, and pass another place with `--cache` if that disk is not permanent. Keep the tested spellings in the say file, with a note of the ones that failed.
- Portuguese with English terms: start from `examples/say.pt-BR.json` and `examples/demo.pt-BR.md`.
- Ask which voices the listener likes before the first episode, with the same short passage in each. A good score from a recogniser does not mean a pleasant voice.
- A voice live in the page: the Supertonic files are also JavaScript modules on npm, so a page can load them (145 MB, once per browser) and speak without a recording. Use it for short text the reader types; a long class stays recorded.

More on sound and on the page: `corporate-visuals/references/narration.md`.
