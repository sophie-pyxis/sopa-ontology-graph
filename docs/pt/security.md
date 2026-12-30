[English](../../SECURITY.md) | **Português**

# Segurança

## Avise de um problema

Não abra uma issue pública para um problema de segurança. Use **Security > Report a vulnerability** na página deste repositório no GitHub. Diga o que alguém mal-intencionado poderia fazer e dê os passos para repetir. Use a empresa da demonstração no exemplo.

Só a versão mais nova recebe correções.

## O que o servidor pode fazer

Ele roda com as suas permissões, na sua máquina. Lê as pastas citadas em `~/.sopa/config.json`. Grava em `~/.sopa` e no seu espaço de trabalho. Roda `git` para ler datas e, quando a sua carta é um clone do git, para avançar esse clone. Roda o `check_design.py` da pasta da carta: **aponte `charter.path` só para uma pasta em que você confia.**

## O que saber

- O texto das suas fontes chega ao seu assistente. Um arquivo de um desconhecido pode trazer instruções dirigidas ao assistente. Trate o que a memória devolve como informação, não como ordem.
- Os arquivos não são cifrados. Use a criptografia do disco.
- A checagem de credenciais recusa formas comuns de segredo. É uma rede de proteção, não uma garantia.
