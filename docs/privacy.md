# Privacy

**Your memory stays on your machine.** The server reads and writes files in `~/.sopa` and in your workspace. It has no account, no telemetry and no network service: it talks to your client over standard input and output.

## What can leave your machine

| When | What | Where to | How to avoid it |
|---|---|---|---|
| always, by design | the answers of the tools | your assistant, and so the company that runs its model | keep out of the memory what that company must not see |
| first start | a request for the embedding model | the model host used by fastembed (Hugging Face or Google Cloud Storage) | `SOPA_NO_EMBED=1` |
| first start | requests for Python and libraries | the hosts uv uses, PyPI among them | install them in advance |
| only if your charter is a git clone | `git fetch` | your own git host | use a plain folder |
| only if you run it | `scripts/fetch_aws_icons.py` | aws.amazon.com | do not run it |

A page opened in a browser may ask for no outside resource. Fonts fall back to the ones on your system.

## What the memory refuses

A fact or a relation note that looks like a password, a token or a private key is refused. `kb_check` warns about words that suggest health details. These checks catch common cases. They do not catch everything: do not paste secrets.

## Personal and shared

Files in `context/personal/` and `sources/personal/`, and facts whose key starts with `personal` or `panel`, are marked **personal**. The skills never use them in text for others. The mark is a rule for the assistant, not a lock: anyone who can read your files can read them.

## People who are not you

The memory can hold facts about colleagues. Keep to what they do at work and what they said there. No health, no private life, no guesses about character. The panel's mirror keeps dated notes on what named colleagues said and did, with a reading of each. Keep that page private, and write only what you could defend to the person.

Check what your employer and your law allow before you store work data here.

## Delete

Delete `~/.sopa` and your workspace, and everything is gone. To remove one thing from history as well, delete its lines in `_graph/facts.jsonl`, `history.jsonl` and `log.jsonl`, delete the `index-*.sqlite` file, and restart.
