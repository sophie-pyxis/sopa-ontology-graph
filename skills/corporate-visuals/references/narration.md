# Narration: a page that can also be heard

Use it for a lesson, a long explanation or an onboarding page, when the reader may prefer to listen. The text on the page stays complete: sound is a second way in, never the only one.

## Text first
1. Write for the ear: short sentences, no code, tables, links or formatting marks. Say what a figure shows.
2. One paragraph per idea, a blank line between paragraphs.
3. Read product names and acronyms once by ear. Keep a small file of pronunciations and add to it when a word comes out wrong.
4. Split a sentence longer than about 380 characters at a semicolon, a colon or a comma.

## Settings that work for speech
| Item | Value |
|---|---|
| Speed | 1.0 when recorded; the reader changes it on the page |
| Pauses | 0.18 s between sentences, 0.55 s between paragraphs |
| Loudness | mean about -20 dB, peak no higher than -1 dB, the same in every recording |
| Source | 24,000 Hz, mono |
| File | Opus, 16 kbps, voice mode, inside `.mp4`: about 1.1 MB for 10 minutes |
| Older devices | `.m4a` at 48 kbps |
| Marks | a `.json` with the start of each sentence, so the page can highlight the text |

Safari on some systems opens Opus in MP4 and not in WebM. Test on the devices your readers use.

One voice for lessons. A second voice only for the other speaker of a dialogue.

## On the page
- A play button with a text label, pause, speed, and the spoken sentence highlighted. It works with the keyboard.
- Never plays by itself. Highlighting respects reduced motion.
- Size of the recording shown before it loads.

## A model that runs on your own computer
Kokoro-82M (Apache 2.0) records British and American English locally, with no cost per use. One support program it often uses, espeak-ng, is under the GPL: this does not reach the recordings, but it does apply if you distribute that program. This plugin ships neither.

Supertonic 3 (OpenRAIL-M) records 31 languages, Brazilian Portuguese included, and does not use espeak-ng. Do not join two languages inside one sentence: write the foreign word as it sounds and record the sentence whole (`corporate-podcast`, `respell`).

## Honesty
The voice is synthetic: say so where it is published, with the model and its licence. Never present it as a real person, and never imitate someone's voice.
