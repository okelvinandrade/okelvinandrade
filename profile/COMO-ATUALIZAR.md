# Como atualizar o perfil

Tudo que aparece no perfil e gerado por script. Nao edite os SVGs nem os READMEs na mao.

| Quero mudar            | Edite                                  |
| ---------------------- | -------------------------------------- |
| Textos, produtos, links | `profile/data.yml` (PT e EN)           |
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
