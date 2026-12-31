# What makes the audio good, and faster each time

Read this before writing or recording. Two aims: a listener who learns something at every figure, and a recorder that never does the same work twice.

## 1. A class, never an empty description
The test for each sentence: *would someone who can already see the page learn anything from it?* If not, cut it or teach.

| Empty | A class |
|---|---|
| "This is a bar chart. There are five blue bars. The first says week one, thirty-two hours. The second says..." | "Three weeks ask for more hours than you have. The worst asks for fifty-one, and you have thirty-four. It is tempting to say you will work faster. Queues do not allow it: near full use, the wait explodes. So the question for Monday is which job moves, and who should hear it first." |
| "Here we have a diagram with seven boxes joined by arrows, from left to right." | "Follow one invoice. It is born in the billing system, and by the third stop it has lost its customer name. That is on purpose: from there on, nobody needs to know who it was. If one day a report asks for the name, the answer is not to open that door, it is to ask why." |

### How to teach a visual (2 to 5 minutes each)
1. **The question** it answers, in one sentence.
2. **The claim**, with its number.
3. **How to read it**: where to start, what the axis or the arrow means. Only what the listener needs for the claim.
4. **Why it is so**: the mechanism, the cause, the rule behind it.
5. **One idea with a name** (author, year) that explains it. Only what you are sure of.
6. **An example** from the listener's own work, or one you say is invented.
7. **Where it misleads**: what is missing, small numbers, an old date.
8. **What to do** because of it, and a question to think about, with a pause.

Not every figure needs the eight. The claim, the why and the what to do are never left out.

### By kind of visual
| Visual | Teach | Leave out |
|---|---|---|
| Flow, architecture | follow one thing from start to end; at each stop, what changes and what would break without it | the list of boxes |
| Decision | what was given up, and what would make you choose again | reading the options aloud |
| Timeline, plan | the one date that moves all the others | every date |
| Bars, trend | the comparison that matters, the turning point, the cause | value by value |
| Matrix, quadrant | the item that moved, the item on the border | cell by cell |
| Map of people | who decides, who is waiting for whom | judging anyone |
| Table | the pattern, the exception | row by row |

## 2. Long, and worth it
- Length comes from depth: why, example, limit, practice. Never from repeating, reading labels or summing up twice.
- Every 5 to 7 minutes something changes: a story, a question, another voice, a pause.
- Say where we are: "that was the load; now, the dates". Open each part with its question and close it with one sentence to keep.
- Sentences of 8 to 20 words. A sentence of two or three words often comes out badly: join it to the next.

## 3. Sound
- One voice per role. Never change language inside a sentence: write the foreign word as it sounds (`respell`).
- **Quality first, size second.** Record at the voice's own rate (44.1 kHz) and at 96 kbps or more; at 24 kbps the treble disappears and the voice sounds muffled (heard and rejected by a listener). Use the full-precision model: 8-bit copies are smaller and rougher. Give every sentence the same loudness, keep the whole word ending, and fade the cuts by a few milliseconds.
- About 0.4 s between sentences, 1 s between paragraphs. Cut the silence a model leaves at the start and end of each sentence.
- Numbers, dates, times, currencies and acronyms are written in words for the voice. An open voice reads digits badly in languages other than English: in our test "982" and "1955" came out as something else, and in words every one was right.

## 4. Faster every time: reuse before you record
In this order:
1. **Same sentence, same recording.** The recorder looks in the cache first. Never empty it. On a disk that does not last, copy the cache folder somewhere that does.
2. **Write so that sentences survive.** Keep what changes (dates, numbers, names) in short sentences of its own; keep what lasts (the concept, the reason, how to read the figure) in others. Tomorrow only the short ones are recorded again. "The queue grows faster than the work." lasts a year. "On 12 March the queue has 14 items." lasts a day.
3. **Keep a library of explanations.** One text per concept and per kind of figure, word for word the same in every episode that needs it. Do not reword a good explanation: rewording records it again. A listener who hears it often gets a shorter version, also kept.
4. **Keep the tested spellings**, with the ones that failed. A word is tested once in its life.
5. **Correct only what is wrong.** A new spelling records only the sentences that hold the word.
6. **Count before recording**: `--count` gives the minutes; the recorder prints how many sentences are new. If a routine day asks for most of them again, the script was reworded without need: fix the script.

7. **Keep the engine warm and near the work.** Loading the models costs more than a sentence. If you put this behind an MCP server, let the server only write orders to a queue and read their state, and let one separate worker hold the models: a server over stdio starts again with every session. Return a job id at once, keep the state in a file, and let the status call wait up to 25 seconds, so that the assistant asks once and not ten times.

## 5. Check without ears
1. Cut each sentence out of the finished file and let a speech recogniser write it down. Compare with the script.
2. Read the differences. Numbers as digits and names with another spelling are fine. A word that became another word is an error.
3. Fix the spelling, test it in four sentences, record again, and check those sentences again.
4. `check` for the page, then publish. Then ask the listener: a recogniser says whether the words are right, and only a person says whether the voice is pleasant.
