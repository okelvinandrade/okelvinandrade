# Como atualizar o perfil

Tudo que aparece no perfil e gerado por script. Nao edite os SVGs nem os READMEs na mao.

| Quero mudar            | Edite                                  |
| ---------------------- | -------------------------------------- |
| Textos, produtos, links | `profile/data.yml` (PT, EN e ES de Espana) |
| Cores, fontes, medidas  | `profile/theme.py`                     |
| Layout de um bloco      | `profile/gen_assets.py`                |
| Calendario de atividade | `profile/gen_stats.py`                 |

## Rodar localmente

```bash
python -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python profile/gen_stats.py    # usa GITHUB_TOKEN, GH_TOKEN ou `gh auth token`
.venv/bin/python profile/gen_assets.py
```

## Automacao

`.github/workflows/profile.yml` roda todo dia (03:17 BRT), em cada push que altere
conteudo/marca e manualmente (Actions > Atualizar perfil > Run workflow).
Usa so o `GITHUB_TOKEN` padrao, com permissao de escrita em `contents`.
Publica apenas numeros agregados (`profile/stats.json`), nunca nomes de repositorios privados.

## Calendario de atividade

So aparece quando o total de contribuicoes dos ultimos 12 meses passar de
`show_activity_min` em `data.yml`. Para o calendario refletir o trabalho real:

1. GitHub > Settings > Public profile > ative "Include private contributions on my profile".
2. Faca commits com um e-mail vinculado a conta (por exemplo o `...@users.noreply.github.com`).
   Commits com e-mail desconhecido (como `root@servidor`) nao contam.

## Fontes

Inter e JetBrains Mono (licenca OFL, ver `profile/fonts/`). O texto dos SVGs e convertido
em contornos, por isso cada imagem tem `alt` no README.

## Motion

Animacoes sao CSS `@keyframes` dentro de cada SVG (tokens em `profile/theme.py`, helpers em
`profile/svgkit.py`). Todas ficam dentro de `@media (prefers-reduced-motion: no-preference)`; com
movimento reduzido o perfil e estatico (o verbo rotativo vira uma linha com todos os verbos).

| Bloco     | Movimento                                                             |
| --------- | --------------------------------------------------------------------- |
| header    | X entra deslizando, titulo em fade-up, brilho respira, verbo rotativo |
| facts     | numeros contam de 0 ate o valor                                       |
| produtos  | linha de luz na borda superior (defasada entre cards)                 |
| registro  | loop de 9 s: lead e resposta entram no mesmo frame, notas em sequencia |
| contato   | brilho atravessa o X                                                  |
| atividade | onda de opacidade coluna a coluna (so aparece com dados suficientes)  |

Limite do formato: SVG em `<img>` anima ao carregar, nao ao rolar. Por isso o que fica abaixo da
dobra e loop, nao entrada unica. O verbo rotativo mora em `header.verbs` no `data.yml`.
