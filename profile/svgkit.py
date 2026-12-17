"""Pecas de desenho compartilhadas pelos geradores de SVG."""

from __future__ import annotations

from html import escape

import textpath as tp
from textpath import Style
from theme import EASE_OUT, GREEN, RADIUS, SIZE, W_BOLD, W_MED, W_REG, W_XBOLD

SANS = "sans"
MONO = "mono"


def sans(size=SIZE["body"], weight=W_REG, tracking=0.0, upper=False) -> Style:
    return Style(SANS, size, weight, tracking, upper)


def mono(size=SIZE["label"], weight=W_REG, tracking=0.0, upper=False) -> Style:
    return Style(MONO, size, weight, tracking, upper)


class Canvas:
    def __init__(self, width: float, height: float, theme: dict, title: str = ""):
        self.w = width
        self.h = height
        self.t = theme
        self.title = title
        self.defs: list[str] = []
        self.body: list[str] = []
        self._glyph_ids: dict[str, str] = {}
        self._glyph_defs: list[str] = []
        self.css_base: list[str] = []    # sempre ativo (estado estatico / fallback)
        self.css_motion: list[str] = []  # so com prefers-reduced-motion: no-preference

    # ---- primitivas -------------------------------------------------------
    def add(self, s: str) -> None:
        self.body.append(s)

    def rect(self, x, y, w, h, fill="none", stroke=None, rx=0, sw=1, extra="") -> None:
        st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"{st}{extra}/>')

    def line(self, x1, y1, x2, y2, color=None, sw=1) -> None:
        color = color or self.t["line"]
        self.add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{sw}"/>')

    def circle(self, cx, cy, r, fill, extra="") -> None:
        self.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"{extra}/>')

    def text(self, s: str, x: float, y: float, st: Style, color: str, anchor: str = "start", cls: str = "") -> float:
        """Escreve texto como contornos reutilizaveis (<use>). Retorna a largura."""
        w = tp.measure(s, st)
        if anchor == "end":
            x -= w
        elif anchor == "middle":
            x -= w / 2
        gl, w = tp.glyphs(s, st, x, y)
        if not gl:
            return w
        uses = []
        for key, d, gx, gy in gl:
            if key not in self._glyph_ids:
                gid = f"g{len(self._glyph_ids)}"
                self._glyph_ids[key] = gid
                self._glyph_defs.append(f'<path id="{gid}" d="{d}"/>')
            uses.append(f'<use href="#{self._glyph_ids[key]}" x="{gx:g}" y="{gy:g}"/>')
        c = f' class="{cls}"' if cls else ""
        self.add(f'<g{c} fill="{color}">{"".join(uses)}</g>')
        return w

    def paragraph(self, s: str, x: float, y: float, st: Style, color: str, max_w: float, lh: float) -> float:
        """Texto com quebra de linha. Retorna o y da linha de base seguinte."""
        for ln in tp.wrap(s, st, max_w):
            self.text(ln, x, y, st, color)
            y += lh
        return y

    # ---- motion -----------------------------------------------------------
    def base(self, css: str) -> None:
        self.css_base.append(css)

    def motion(self, css: str) -> None:
        self.css_motion.append(css)

    def open_g(self, cls: str = "", extra: str = "") -> None:
        c = f' class="{cls}"' if cls else ""
        self.add(f"<g{c}{extra}>")

    def close_g(self) -> None:
        self.add("</g>")

    # ---- marca ------------------------------------------------------------
    def x_mark(self, x: float, y: float, width: float, opacity: float = 1.0, clip: bool = True) -> None:
        """O X da Flunx (duas faixas sobrepostas), mesmo desenho do curriculo."""
        s = width / 1000
        if not any('id="xbk"' in d for d in self.defs):
            self._x_defs()
        cp = ' clip-path="url(#card)"' if clip else ""
        self.add(
            f'<g{cp}><g transform="translate({x} {y}) scale({s:.4f})" opacity="{opacity}">'
            '<polygon class="xb" points="665,40 905,40 335,740 95,740" fill="url(#xbk)" stroke="url(#xbk)" stroke-width="22" stroke-linejoin="round"/>'
            '<polygon class="xf" points="95,40 335,40 905,740 665,740" fill="url(#xfr)" stroke="url(#xfr)" stroke-width="22" stroke-linejoin="round"/>'
            "</g></g>"
        )

    def x_clip(self, clip_id: str, x: float, y: float, width: float) -> None:
        """clipPath com a silhueta do X (para brilhos que so correm sobre o simbolo)."""
        s = width / 1000
        tr = f'transform="translate({x} {y}) scale({s:.4f})"'
        self.defs.append(
            f'<clipPath id="{clip_id}">'
            f'<polygon {tr} points="665,40 905,40 335,740 95,740"/>'
            f'<polygon {tr} points="95,40 335,40 905,740 665,740"/>'
            "</clipPath>"
        )

    def _x_defs(self) -> None:
        self.defs.append(
            '<linearGradient id="xbk" x1="905" y1="40" x2="95" y2="740" gradientUnits="userSpaceOnUse">'
            f'<stop offset="0" stop-color="{GREEN}"/><stop offset=".36" stop-color="#078566"/>'
            '<stop offset=".5" stop-color="#04503E"/><stop offset=".64" stop-color="#078566"/>'
            f'<stop offset="1" stop-color="{GREEN}"/></linearGradient>'
            '<linearGradient id="xfr" x1="95" y1="40" x2="905" y2="740" gradientUnits="userSpaceOnUse">'
            '<stop offset="0" stop-color="#12B48D"/><stop offset="1" stop-color="#0A9E7B"/></linearGradient>'
        )

    def card_bg(self, glow: bool = True, radius: float = RADIUS, flat: bool = False, w=None, h=None) -> None:
        """Fundo de cartao com cantos arredondados e brilho no canto (tema escuro).

        `w`/`h` permitem um cartao menor que o SVG (sobra margem transparente)."""
        t = self.t
        w = w or self.w
        h = h or self.h
        self.card_w, self.card_h = w, h
        self.defs.append(f'<clipPath id="card"><rect width="{w}" height="{h}" rx="{radius}"/></clipPath>')
        if t["glow"] and glow:
            self.defs.append(
                '<radialGradient id="bgrad" cx="0.92" cy="0" r="1">'
                f'<stop offset="0" stop-color="{t["bg3"]}"/><stop offset=".38" stop-color="{t["bg2"]}"/>'
                f'<stop offset=".72" stop-color="{t["bg"]}"/></radialGradient>'
            )
            fill = "url(#bgrad)"
        else:
            fill = t["bg2"] if flat else t["bg"]
        self.rect(0, 0, w, h, fill=fill, rx=radius)
        if t["glow"] and glow:
            self.defs.append(
                '<radialGradient id="glow" cx="0.5" cy="0.5" r="0.5">'
                f'<stop offset="0" stop-color="{GREEN}" stop-opacity=".20"/><stop offset="1" stop-color="{GREEN}" stop-opacity="0"/></radialGradient>'
            )
            self.add(f'<g clip-path="url(#card)"><circle class="glow" cx="{w - 40}" cy="40" r="{min(330, w * 0.4)}" fill="url(#glow)"/></g>')

    def card_border(self, radius: float = RADIUS) -> None:
        w = getattr(self, "card_w", self.w)
        h = getattr(self, "card_h", self.h)
        self.rect(0.5, 0.5, w - 1, h - 1, stroke=self.t["border"], rx=radius - 0.5)

    def clipped(self, inner: str) -> None:
        self.add(f'<g clip-path="url(#card)">{inner}</g>')

    # ---- saida ------------------------------------------------------------
    def svg(self) -> str:
        title = f"<title>{escape(self.title)}</title>" if self.title else ""
        css = "".join(self.css_base)
        if self.css_motion:
            css += "@media (prefers-reduced-motion:no-preference){" + "".join(self.css_motion) + "}"
        style = f"<style>{css}</style>" if css else ""
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" role="img">'
            f"{title}{style}<defs>{''.join(self.defs)}{''.join(self._glyph_defs)}</defs>{''.join(self.body)}</svg>\n"
        )


def tracked(st: Style, tracking: float) -> Style:
    return Style(st.family, st.size, st.weight, tracking, st.upper)


# ---- helpers de CSS ---------------------------------------------------------
def kf(name: str, frames: str) -> str:
    """@keyframes compacto. `frames` ja vem como '0%{...}100%{...}'."""
    return f"@keyframes {name}{{{frames}}}"


def anim(sel: str, name: str, dur: float, delay: float = 0.0, ease: str = EASE_OUT,
         loop: bool = False, fill: str = "backwards", extra: str = "") -> str:
    """Regra CSS que aplica a animacao `name` ao seletor `sel`."""
    it = "infinite" if loop else "1"
    return f"{sel}{{animation:{name} {dur:g}s {ease} {delay:g}s {it} {fill};{extra}}}"
