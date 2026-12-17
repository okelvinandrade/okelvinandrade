#!/usr/bin/env python3
"""Gera os SVGs do perfil (PT/EN x claro/escuro) e os READMEs.

    python profile/gen_assets.py

Entrada : profile/data.yml, profile/theme.py, profile/stats.json (opcional)
Saida   : profile/{pt,en}/{dark,light}/*.svg, README.md, README.en.md
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))

import textpath as tp  # noqa: E402
from svgkit import Canvas, mono, sans  # noqa: E402
from theme import (  # noqa: E402
    PAD, SIZE, THEMES, W_BOLD, W_MED, W_REG, W_XBOLD, WIDTH,
)

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
LANGS = ("pt", "en")


# --------------------------------------------------------------------------
# Blocos
# --------------------------------------------------------------------------
def header(d: dict, t: dict) -> Canvas:
    h = d["header"]
    lede_st = sans(14.5)
    lede_lines = tp.wrap(h["lede"], lede_st, WIDTH - 2 * PAD)
    H = 236 + 22 * len(lede_lines) + 30
    c = Canvas(WIDTH, H, t, title=h["alt"])
    c.card_bg()
    c.x_mark(WIDTH - 250, -120, 360)

    # eyebrow: NOME / POSICAO
    st = mono(11, W_REG, 0.24, upper=True)
    x = PAD
    x += c.text(h["eyebrow_name"], x, 56, mono(11, W_MED, 0.24, upper=True), t["text"]) + 16
    x += c.text("/", x, 56, st, t["text3"]) + 16
    c.text(h["eyebrow_rest"], x, 56, st, t["text3"])

    # titulo
    big = sans(40, W_XBOLD, -0.04)
    c.text(h["line1"], PAD, 140, big, t["text"])
    c.text(h["line2"], PAD, 188, big, t["green_text"])

    y = 236
    for ln in lede_lines:
        c.text(ln, PAD, y, lede_st, t["text2"])
        y += 22
    c.card_border()
    return c


def facts(d: dict, t: dict) -> Canvas:
    f = d["facts"]
    colw = WIDTH / 3
    nlines = max(len(tp.wrap(it["label"], sans(12.5), colw - 48)) for it in f["items"])
    H = 88 + 17 * nlines + 16
    c = Canvas(WIDTH, H, t, title=f["alt"])
    c.line(0, 0.5, WIDTH, 0.5)
    c.line(0, H - 0.5, WIDTH, H - 0.5)
    for i, it in enumerate(f["items"]):
        x = i * colw + (0 if i == 0 else 22)
        if i:
            c.line(i * colw, 0, i * colw, H)
        color = t["green_text"] if it.get("accent") else t["text"]
        w = c.text(it["n"], x, 62, mono(40, W_MED, -0.05), color)
        c.text(it["unit"], x + w + 8, 62, mono(13, W_REG), t["text3"])
        c.paragraph(it["label"], x, 88, sans(12.5), t["text2"], colw - 48, 17)
    return c


def section_title(d: dict, t: dict, key: str, index: str) -> Canvas:
    s = d["sections"][key]
    H = 56
    c = Canvas(WIDTH, H, t, title=f'{index} {s["title"]}')
    base = 34
    w1 = c.text(index, 0, base, mono(11, W_MED, 0.24), t["green_text"])
    w2 = c.text(s["title"], w1 + 18, base, mono(11, W_MED, 0.24, upper=True), t["text"])
    c.line(w1 + 18 + w2 + 20, base - 4, WIDTH, base - 4)
    return c


PRODUCT_W = WIDTH // 2 - 10   # largura do cartao (cada SVG tem +10 de margem a direita)
PRODUCT_PAD = 24


def product_height(d: dict) -> int:
    """Altura unica para todos os cartoes (maior numero de linhas do texto)."""
    lines = max(len(tp.wrap(p["text"], sans(13), PRODUCT_W - 2 * PRODUCT_PAD)) for p in d["products"])
    return 98 + 20 * (lines - 1) + 34 + 24


def product_card(d: dict, t: dict, p: dict, right: bool = False) -> Canvas:
    CH = product_height(d)
    W, H, CW = WIDTH // 2, CH + 12, PRODUCT_W
    c = Canvas(W, H, t, title=f'{p["name"]}: {p["text"]}')
    c.card_bg(glow=False, flat=True, w=CW, h=CH)
    pad = PRODUCT_PAD
    c.text(p["tag"], pad, 40, mono(9.5, W_REG, 0.2, upper=True), t["text3"])
    c.text(p["name"], pad, 70, sans(20, W_BOLD, -0.025), t["text"])
    c.paragraph(p["text"], pad, 98, sans(13), t["text2"], CW - 2 * pad, 20)
    cta_color = t["green_text"] if p.get("url") else t["text3"]
    label = p["cta"] + ("  →" if p.get("url") else "")
    c.text(label, pad, CH - 24, mono(11, W_MED, 0.06), cta_color)
    c.card_border()
    if right:  # cartao da direita encosta na borda direita; a folga fica entre os dois
        c.body = ['<g transform="translate(10 0)">'] + c.body + ["</g>"]
    return c


def registro(d: dict, t: dict) -> Canvas:
    r = d["registro"]
    colw = (WIDTH - 2 * PAD - 2 * 20) / 3
    note = mono(12.5, W_REG)
    note_b = mono(12.5, W_MED)

    def nlines(n):
        return (len(tp.wrap(n["dim"], note, colw)) if n["dim"] else 0) + (len(tp.wrap(n["bright"], note_b, colw)) if n["bright"] else 0)

    H = 358 + 19 * max(nlines(n) for n in r["notes"]) + 20
    c = Canvas(WIDTH, H, t, title=r["alt"])
    c.card_bg()

    c.text(r["head"], PAD, 52, mono(11, W_MED, 0.24, upper=True), t["text"])
    c.text(r["badge"], WIDTH - PAD, 52, mono(11, W_REG, 0.24, upper=True), t["text3"], anchor="end")

    c.text(r["title"], PAD, 102, sans(22, W_MED, -0.02), t["text"])
    c.text(r["subtitle"], PAD, 130, sans(18, W_REG, -0.015), t["text3"])

    big = mono(72, W_REG, -0.04)
    c.text(r["lead_label"], PAD, 188, mono(11, W_REG, 0.24, upper=True), t["text3"])
    c.text(r["time"], PAD, 262, big, t["text"])
    x2 = PAD + 270
    c.circle(x2 + 3.5, 184, 3.5, t["green"])
    c.text(r["reply_label"], x2 + 16, 188, mono(11, W_REG, 0.24, upper=True), t["green_text"])
    c.text(r["time"], x2, 262, big, t["green_text"])

    c.line(PAD, 298, WIDTH - PAD, 298, t["line"])
    for i, n in enumerate(r["notes"]):
        x = PAD + i * (colw + 20)
        y = 330
        if n["dim"]:
            y = c.paragraph(n["dim"], x, y, note, t["text2"], colw, 19)
        if n["bright"]:
            y = c.paragraph(n["bright"], x, y, note_b, t["text"], colw, 19)
    c.card_border()
    return c


def stack(d: dict, t: dict) -> Canvas:
    s = d["stack"]
    c = Canvas(WIDTH, 400, t, title=s["alt"])
    gap = 32
    cols = 2
    colw = (WIDTH - (cols - 1) * gap) / cols
    item = sans(13)
    row_y = 0
    bottom = 0
    for r0 in range(0, len(s["groups"]), cols):
        row_bottom = 0
        for ci, g in enumerate(s["groups"][r0 : r0 + cols]):
            x = ci * (colw + gap)
            c.text(g["title"], x, row_y + 18, sans(15, W_BOLD, -0.01), t["text"])
            c.text(g["k"], x + colw, row_y + 18, mono(10, W_REG, 0.1), t["green_text"], anchor="end")
            c.line(x, row_y + 30, x + colw, row_y + 30)
            y = row_y + 54
            for it in g["items"]:
                y = c.paragraph(it, x, y, item, t["text2"], colw, 19) + 5
            row_bottom = max(row_bottom, y)
        row_y = row_bottom + 14
        bottom = row_bottom

    y = bottom + 16
    c.text(s["tools_label"], 0, y, mono(9.5, W_REG, 0.24, upper=True), t["text3"])
    y += 14
    pill = sans(12, W_REG)
    x = 0
    for tool in s["tools"]:
        w = tp.measure(tool, pill) + 26
        if x + w > WIDTH:
            x = 0
            y += 34
        c.rect(x + 0.5, y + 0.5, w - 1, 25, stroke=t["line_strong"], rx=12.5)
        c.text(tool, x + 13, y + 17, pill, t["text2"])
        x += w + 8
    c.h = y + 34
    return c


def principles(d: dict, t: dict) -> Canvas:
    p = d["principles"]
    c = Canvas(WIDTH, 110, t, title=p["alt"])
    gap = 20
    colw = (WIDTH - 2 * gap) / 3
    bottom = 0
    for i, it in enumerate(p["items"]):
        x = i * (colw + gap)
        c.line(x, 0.5, x + colw, 0.5, t["line_strong"])
        c.text(it["t"], x, 30, sans(14, W_BOLD, -0.01), t["text"])
        y = c.paragraph(it["d"], x, 54, sans(12.5), t["text2"], colw, 18)
        bottom = max(bottom, y)
    c.h = bottom + 8
    return c


def contact(d: dict, t: dict) -> Canvas:
    k = d["contact"]
    H = 184
    c = Canvas(WIDTH, H, t, title=k["alt"])
    c.card_bg()
    c.x_mark(WIDTH - 300, -30, 380)
    big = sans(40, W_XBOLD, -0.035)
    c.text(k["phrase1"], PAD, 76, big, t["text"])
    c.text(k["phrase2"], PAD, 122, big, t["green_text"])
    c.text(k["note"], PAD, 156, sans(13.5), t["text2"])
    c.card_border()
    return c


BLOCKS = {
    "header": lambda d, t: header(d, t),
    "facts": lambda d, t: facts(d, t),
    "registro": lambda d, t: registro(d, t),
    "stack": lambda d, t: stack(d, t),
    "principles": lambda d, t: principles(d, t),
    "contact": lambda d, t: contact(d, t),
}


# --------------------------------------------------------------------------
# README
# --------------------------------------------------------------------------
def pic(lang: str, name: str, alt: str, width: str = "100%", href: str | None = None) -> str:
    base = f"profile/{lang}"
    img = (
        "<picture>"
        f'<source media="(prefers-color-scheme: dark)" srcset="{base}/dark/{name}.svg">'
        f'<img alt="{alt}" src="{base}/light/{name}.svg" width="{width}">'
        "</picture>"
    )
    return f'<a href="{href}">{img}</a>' if href else img


def section_order(include_activity: bool) -> list[str]:
    order = ["products", "registro", "stack", "principles"]
    if include_activity:
        order.append("activity")
    order.append("contact")
    return order


def alt_for(text: str) -> str:
    return text.replace('"', "&quot;")


def has_activity(activity: dict | None, min_activity: int) -> bool:
    return bool(activity and activity.get("total", 0) >= min_activity)


def build_readme(lang: str, d: dict, links: dict, activity: dict | None, min_activity: int) -> str:
    L = d[lang]
    out: list[str] = []
    out.append(f"<sub>{L['readme_lang_switch']}</sub>\n")
    out.append(pic(lang, "header", alt_for(L["header"]["alt"])) + "\n")
    out.append(pic(lang, "facts", alt_for(L["facts"]["alt"])) + "\n")

    out.append(pic(lang, "title-products", L["sections"]["products"]["title"]))
    prods = L["products"]
    for i in range(0, len(prods), 2):
        row = []
        for p in prods[i : i + 2]:
            row.append(pic(lang, f"product-{p['id']}", alt_for(f"{p['name']}. {p['text']}"), "49.5%", p.get("url")))
        out.append("".join(row))
    out.append("")

    out.append(pic(lang, "title-registro", L["sections"]["registro"]["title"]))
    out.append(pic(lang, "registro", alt_for(L["registro"]["alt"])) + "\n")

    out.append(pic(lang, "title-stack", L["sections"]["stack"]["title"]))
    out.append(pic(lang, "stack", alt_for(L["stack"]["alt"])) + "\n")

    out.append(pic(lang, "title-principles", L["sections"]["principles"]["title"]))
    out.append(pic(lang, "principles", alt_for(L["principles"]["alt"])) + "\n")

    if has_activity(activity, min_activity):
        out.append(pic(lang, "title-activity", L["sections"]["activity"]["title"]))
        alt = f"{L['activity']['alt_prefix']} {activity['total']}."
        out.append(pic(lang, "activity", alt) + "\n")

    out.append(pic(lang, "title-contact", L["sections"]["contact"]["title"]))
    out.append(pic(lang, "contact", alt_for(L["contact"]["alt"])) + "\n")

    c = L["contact"]
    cv_primary = links["cv_pt_paper"]
    row = [
        f"[{c['links']['whatsapp']}]({links['whatsapp']})",
        f"[{c['links']['linkedin']}]({links['linkedin']})",
        f"[{c['links']['instagram']}]({links['instagram']})",
        f"[{c['links']['site']}]({links['site']})",
        f"[{c['links']['cv']}]({cv_primary})",
    ]
    if lang == "pt":
        row.append(f"[{c['links']['cv_es']}]({links['cv_es_paper']})")
    out.append("&nbsp;&nbsp;·&nbsp;&nbsp;".join(row) + "\n")
    return "\n".join(out)


# --------------------------------------------------------------------------
def main() -> None:
    data = yaml.safe_load((ROOT / "data.yml").read_text(encoding="utf-8"))
    stats_path = ROOT / "stats.json"
    activity = json.loads(stats_path.read_text()) if stats_path.exists() else None
    written = 0

    for lang in LANGS:
        d = data[lang]
        for tname, theme in THEMES.items():
            out_dir = ROOT / lang / tname
            out_dir.mkdir(parents=True, exist_ok=True)
            jobs: dict[str, Canvas] = {name: fn(d, theme) for name, fn in BLOCKS.items()}
            order = section_order(has_activity(activity, data["show_activity_min"]))
            for n, key in enumerate(order, start=1):
                jobs[f"title-{key}"] = section_title(d, theme, key, f"{n:02d}")
            if "activity" not in order:
                (out_dir / "title-activity.svg").unlink(missing_ok=True)
            for n, p in enumerate(d["products"]):
                jobs[f"product-{p['id']}"] = product_card(d, theme, p, right=n % 2 == 1)
            for name, canvas in jobs.items():
                (out_dir / f"{name}.svg").write_text(canvas.svg(), encoding="utf-8")
                written += 1

    for lang, fname in (("pt", "README.md"), ("en", "README.en.md")):
        md = build_readme(lang, data, data["links"], activity, data["show_activity_min"])
        (REPO / fname).write_text(md, encoding="utf-8")
    print(f"{written} SVGs + 2 READMEs gerados")


if __name__ == "__main__":
    main()
