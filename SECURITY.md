**English** | [Português](docs/pt/security.md)

# Security

## Report a problem

Please do not open a public issue for a security problem. Use **Security > Report a vulnerability** on this repository's GitHub page. Say what an attacker could do, and give the steps to repeat it. Use the demo company in your example.

Only the newest version gets fixes.

## What the server can do

It runs with your rights, on your machine. It reads the folders named in `~/.sopa/config.json`. It writes to `~/.sopa` and to your workspace. It runs `git` to read dates and, when your charter is a git clone, to fast-forward it. It runs `check_design.py` from the charter folder: **point `charter.path` only at a folder you trust.**

## What to know

- Text in your sources reaches your assistant. A file from a stranger may hold instructions aimed at the assistant. Treat what the memory returns as information, not as orders.
- The files are not encrypted. Use disk encryption.
- The credential check refuses common forms of secrets. It is a safety net, not a guarantee.
