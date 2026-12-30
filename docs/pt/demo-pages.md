[English](../../demo/dashboard/README.md) | **Português**

# As páginas da demonstração

Tudo aqui é inventado: a empresa, as pessoas, as falas e os números. O dia é sexta-feira, 17 de outubro de 2025.

| Caminho, dentro de `demo/dashboard/` | O que é |
|---|---|
| `day-2025-10-17/` | a pasta do dia do painel e da página semanal |
| `leadership/` | a pauta de liderança, com duas semanas registradas |
| `leadership_outcome_2025-10-15.json` | o que a revisão de 15 de outubro decidiu |
| `leadership_week_2025-10-22.json` | a pauta da próxima revisão |

## Monte as três páginas

Rode na pasta do plugin, com Python 3.11 ou mais novo. Aponte `OUT` para uma pasta vazia da sua escolha.

```bash
OUT=~/sopa-demo
mkdir -p "$OUT"
cp -R demo/dashboard/day-2025-10-17 "$OUT/day"
cp -R demo/dashboard/leadership "$OUT/leadership"

# o painel e a página semanal
python3 dashboard/refresh.py --dir "$OUT/day" --as-of 2025-10-17 --updated "17 Oct 08:00" --state draft --asked weekly

# a pauta de liderança: primeiro o resultado da última revisão, depois a semana nova
python3 dashboard/build_leadership.py "$OUT/leadership" --outcome demo/dashboard/leadership_outcome_2025-10-15.json
python3 dashboard/build_leadership.py "$OUT/leadership" --add demo/dashboard/leadership_week_2025-10-22.json --as-of 2025-10-17 --updated "17 Oct 08:00"
```

A execução de `refresh.py` termina com `drift : none`. `--asked weekly` está ali porque a página semanal tem um dia próprio, terça-feira. Sem ele, só o painel é montado.

Abra estes arquivos no navegador:

- `$OUT/day/out/panel/index.html`
- `$OUT/day/out/weekly/index.html`
- `$OUT/leadership/index.html`

A demonstração usa o perfil da casa padrão. Se você já tem `~/.sopa/house.json` ou `~/.sopa/artifacts.json`, ponha `SOPA_HOME=$(mktemp -d)` na frente de cada `python3`.

O que cada arquivo contém está em [Painéis](dashboard.md).
