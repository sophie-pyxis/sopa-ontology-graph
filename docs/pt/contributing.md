[English](../../CONTRIBUTING.md) | **Português**

# Como contribuir

Obrigada pela ajuda. Mudanças pequenas e claras são as mais fáceis de aceitar.

## Antes de escrever código

Abra uma issue que diga o que você fez, o que esperava e o que aconteceu. Use a empresa da demonstração em todos os exemplos. **Nunca cole dados reais de trabalho**: nada de nomes, chamados, links ou mensagens de verdade.

## Confira a sua mudança

```bash
python3 server/selftest.py
```

Uma rodada, 5 segundos no máximo. Ela precisa dizer que todas as checagens passaram.

```bash
python3 server/mcp_smoke.py
```

Este comando liga o servidor de verdade em uma pasta descartável e chama cada ferramenta uma vez.

Se você mudou os níveis de decisão, rode `python3 skills/corporate-architect-practice/scripts/decision_check.py --selftest`.

Se você mudou a descrição de uma ferramenta ou o cabeçalho de uma skill, rode `python3 scripts/build_docs.py`. Se mudou os fatos da demonstração, rode `python3 demo/build_demo.py`; ele precisa informar 0 erros.

A página pública e as figuras também são geradas: `python3 tools/build_site.py` (Python 3.12 ou mais novo), e `--check` diz se estão em dia. Cada frase de lá precisa do par em português, ou a geração para.

Se você mudou uma figura, abra a página no navegador e rode `window.SOPAQA()` no console. Ele lista sobreposições, texto pequeno e contraste fraco.

Se você mudou um documento, mude também o par na outra língua: `docs/pt/` tem a versão em português de cada guia. `docs/pt/tools.md` é escrito à mão.

## Regras da casa

- Nenhum nome de empresa, pessoa ou produto seu no código. Os nomes vêm de `server/house.default.json`.
- O servidor tem três dependências: `mcp`, `fastembed` e `numpy`. O grafo, as páginas e os scripts usam só a biblioteca padrão. Mantenha assim.
- Inglês britânico, frases curtas, datas absolutas. Veja [Design neuroinclusivo](neuroinclusive-design.md).
- Diga o que você testou, e diga o que não testou.

Ao contribuir, você concorda que o seu trabalho seja publicado com a licença MIT.
