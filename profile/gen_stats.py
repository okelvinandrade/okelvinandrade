#!/usr/bin/env python3
"""Busca o calendario de contribuicoes e gera o bloco de atividade.

    python profile/gen_stats.py

- Usa a API GraphQL do GitHub com GITHUB_TOKEN/GH_TOKEN (ou `gh auth token`
  em maquina local). No Action basta o GITHUB_TOKEN padrao: ele so le o que e
  publico no perfil. Contribuicoes privadas aparecem (agregadas, sem nomes de
  repositorio) se "Include private contributions on my profile" estiver ativo.
- Grava profile/stats.json (so numeros agregados) e profile/{lang}/{theme}/activity.svg.
- O README so mostra a secao quando o total passa de `show_activity_min`
  (ver data.yml). Isso evita exibir um calendario vazio.
- Sempre atualiza `updated`, o que gera um commit diario e mantem o workflow
  agendado ativo (o GitHub desativa cron apos 60 dias sem atividade).
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))

from svgkit import Canvas, anim, kf, mono, sans  # noqa: E402
from theme import EASE_IO, GREEN, LOOP_WAVE, THEMES, W_MED, W_REG, WIDTH  # noqa: E402

ROOT = Path(__file__).resolve().parent
LOGIN = os.environ.get("PROFILE_LOGIN", "okelvinandrade")

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


def token() -> str:
    for var in ("GITHUB_TOKEN", "GH_TOKEN"):
        if os.environ.get(var):
            return os.environ[var]
    try:
        return subprocess.check_output(["gh", "auth", "token"], text=True).strip()
    except (OSError, subprocess.CalledProcessError):
        sys.exit("Sem token: defina GITHUB_TOKEN ou rode `gh auth login`.")


def fetch() -> dict:
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"Bearer {token()}", "User-Agent": "okelvinandrade-profile"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        payload = json.load(r)
    if "errors" in payload:
        sys.exit(f"GraphQL: {payload['errors']}")
    cal = payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days = [d["contributionCount"] for w in cal["weeks"] for d in w["contributionDays"]]
    return {"total": cal["totalContributions"], "days": days}


def blend(fg: str, bg: str, a: float) -> str:
    f = [int(fg[i : i + 2], 16) for i in (1, 3, 5)]
    b = [int(bg[i : i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * a + y * (1 - a)):02x}" for x, y in zip(f, b))


def level(n: int, mx: int) -> int:
    if n <= 0 or mx <= 0:
        return 0
    r = n / mx
    return 1 if r <= 0.25 else 2 if r <= 0.5 else 3 if r <= 0.75 else 4


def activity_svg(L: dict, t: dict, stats: dict) -> Canvas:
    days = stats["days"]
    weeks = [days[i : i + 7] for i in range(0, len(days), 7)]
    gap = 3
    cell = round((WIDTH - (len(weeks) - 1) * gap) / len(weeks), 2)  # preenche a largura toda
    grid_w = WIDTH
    H = round(7 * (cell + gap) - gap + 76)
    c = Canvas(WIDTH, H, t, title=f"{L['alt_prefix']} {stats['total']}.")

    base = "#1C2327" if t["name"] == "dark" else "#EAEEEF"
    scale = [base] + [blend(GREEN, base, a) for a in (0.30, 0.55, 0.80, 1.0)]
    mx = max(days) if days else 0

    nw = c.text(str(stats["total"]), 0, 34, mono(30, W_MED, -0.05), t["green_text"])
    c.text(L["label"], nw + 14, 32, mono(10.5, W_REG, 0.2, upper=True), t["text3"])
    c.text(f"{stats['updated']}", WIDTH, 32, mono(10.5, W_REG, 0.2, upper=True), t["text3"], anchor="end")

    x0 = 0
    y0 = 58
    for wi, wk in enumerate(weeks):
        c.open_g("wk", f' style="animation-delay:{wi * 0.07:.2f}s"')   # onda coluna a coluna
        for di, n in enumerate(wk):
            c.rect(round(x0 + wi * (cell + gap), 2), round(y0 + di * (cell + gap), 2), cell, cell, fill=scale[level(n, mx)], rx=3)
        c.close_g()
    c.motion(
        kf("wv", "0%,32%,100%{opacity:1}16%{opacity:.35}")
        + anim(".wk", "wv", LOOP_WAVE, 0.0, ease=EASE_IO, loop=True, fill="none")
    )
    return c


def main() -> None:
    data = yaml.safe_load((ROOT / "data.yml").read_text(encoding="utf-8"))
    s = fetch()
    stats = {
        "total": s["total"],
        "days": s["days"],
        "updated": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
    }
    (ROOT / "stats.json").write_text(json.dumps(stats, separators=(",", ":")) + "\n")
    for lang in ("pt", "en", "es"):
        for tname, theme in THEMES.items():
            out = ROOT / lang / tname
            out.mkdir(parents=True, exist_ok=True)
            (out / "activity.svg").write_text(activity_svg(data[lang]["activity"], theme, stats).svg(), encoding="utf-8")
    shown = "sera exibida" if stats["total"] >= data["show_activity_min"] else "oculta (abaixo do minimo)"
    print(f"contribuicoes (12 meses): {stats['total']} · secao de atividade {shown}")


if __name__ == "__main__":
    main()
