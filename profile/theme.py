"""Tokens da marca Kelvin Andrade / Flunx.

Fonte unica da verdade para cores, tipografia e medidas usadas nos SVGs.
Os valores vem de `branding-pessoal/kelvin-andrade-curriculo.html`
(temas "escuro" e "papel"). Quando a marca mudar, mude aqui.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parent
FONT_DIR = ROOT / "fonts"
FONT_INTER = FONT_DIR / "Inter.ttf"
FONT_MONO = FONT_DIR / "JetBrainsMono.ttf"

WIDTH = 720          # largura base: ~ coluna do README no desktop, o texto escala menos no celular
RADIUS = 14          # raio dos cartoes
PAD = 36             # respiro interno

# Verde da marca (igual nos dois temas, so o verde de TEXTO muda no papel)
GREEN = "#0BAA84"

DARK = {
    "name": "dark",
    "bg": "#0F1214",
    "bg2": "#161B1E",
    "bg3": "#24333A",
    "text": "#ECEFEF",
    "text2": "#A7B2B6",
    # ligeiramente mais claro que o #6F7C82 do curriculo: passa 4.5:1 no fundo escuro
    "text3": "#7D8A90",
    "line": "#232B2F",
    "line_strong": "#2F3A3F",
    "green": GREEN,
    "green_text": GREEN,
    "border": "#232B2F",
    "glow": True,
}

PAPER = {
    "name": "light",
    "bg": "#FFFFFF",
    "bg2": "#FFFFFF",
    "bg3": "#FFFFFF",
    "text": "#0F1214",
    "text2": "#3F4A4F",
    # #7A868B do curriculo da 3.6:1 no branco; este passa 4.5:1
    "text3": "#66727A",
    "line": "#E3E7E8",
    "line_strong": "#CBD2D4",
    "green": GREEN,
    "green_text": "#078566",
    "border": "#E3E7E8",
    "glow": False,
}

THEMES = {"dark": DARK, "light": PAPER}

# Escala tipografica do curriculo (razao ~1.25)
SIZE = {"micro": 9.5, "label": 11, "small": 12.5, "body": 14.5, "h3": 18, "h2": 30, "h1": 46}

# Pesos
W_REG, W_MED, W_BOLD, W_XBOLD = 400, 500, 700, 800
