"""Texto -> caminhos SVG.

O GitHub exibe SVG de README via <img>, onde fontes web nao carregam. Para a
marca (Inter + JetBrains Mono) aparecer igual em qualquer maquina, o texto e
convertido em contornos (paths) com HarfBuzz (kerning/ligaduras) + fontTools.

O texto fica fora do SVG, por isso todo bloco precisa de `alt` no README.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

from theme import FONT_INTER, FONT_MONO


def _num(v: float) -> str:
    s = f"{v:.1f}"
    return s[:-2] if s.endswith(".0") else s


@lru_cache(maxsize=None)
def _face(path: str) -> hb.Face:
    return hb.Face(hb.Blob.from_file_path(path))


@lru_cache(maxsize=None)
def _font(path: str, weight: int, opsz: int | None) -> hb.Font:
    font = hb.Font(_face(path))
    axes = {"wght": float(weight)}
    if opsz is not None:
        axes["opsz"] = float(opsz)
    font.set_variations(axes)
    return font


@dataclass(frozen=True)
class Style:
    family: str = "sans"       # "sans" (Inter) | "mono" (JetBrains Mono)
    size: float = 14.5
    weight: int = 400
    tracking: float = 0.0      # em; negativo aperta, positivo abre (ex.: 0.24)
    upper: bool = False

    @property
    def path(self) -> str:
        return str(FONT_MONO if self.family == "mono" else FONT_INTER)

    def hb_font(self) -> hb.Font:
        opsz = None
        if self.family == "sans":
            opsz = int(min(32, max(14, round(self.size))))  # Inter Display em tamanhos grandes
        return _font(self.path, self.weight, opsz)


def _shape(text: str, st: Style):
    if st.upper:
        text = text.upper()
    font = st.hb_font()
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    features = {"kern": True, "liga": st.family == "sans", "calt": True, "ss01": st.family == "sans", "cv11": st.family == "sans"}
    hb.shape(font, buf, features)
    return font, buf


def measure(text: str, st: Style) -> float:
    """Largura em px (inclui tracking, exclui o tracking final)."""
    if not text:
        return 0.0
    font, buf = _shape(text, st)
    scale = st.size / _face(st.path).upem
    track = st.tracking * st.size
    total = sum(p.x_advance for p in buf.glyph_positions) * scale
    return total + track * (len(buf.glyph_infos) - 1)


@lru_cache(maxsize=None)
def _glyph_d(path: str, weight: int, opsz: int | None, size: float, gid: int) -> str:
    """Contorno de um glifo, ja na escala final, com a origem na linha de base."""
    font = _font(path, weight, opsz)
    scale = size / _face(path).upem
    pen = SVGPathPen(None, ntos=_num)
    font.draw_glyph_with_pen(gid, TransformPen(pen, (scale, 0, 0, -scale, 0, 0)))
    return pen.getCommands()


def glyphs(text: str, st: Style, x: float, y: float):
    """Posiciona os glifos do texto com a linha de base em (x, y).

    Retorna (lista de (chave, d, gx, gy), largura). Glifos repetidos
    compartilham o mesmo contorno (o chamador os define uma vez e usa <use>).
    """
    if not text:
        return [], 0.0
    font, buf = _shape(text, st)
    scale = st.size / _face(st.path).upem
    track = st.tracking * st.size
    opsz = int(min(32, max(14, round(st.size)))) if st.family == "sans" else None
    out = []
    cx = x
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        d = _glyph_d(st.path, st.weight, opsz, st.size, info.codepoint)
        if d:
            key = f"{st.family[0]}{st.weight}-{st.size:g}-{info.codepoint}"
            out.append((key, d, round(cx + pos.x_offset * scale, 2), round(y - pos.y_offset * scale, 2)))
        cx += pos.x_advance * scale + track
    return out, cx - x - track


def wrap(text: str, st: Style, max_width: float) -> list[str]:
    """Quebra de linha gulosa por palavras, medindo com a fonte real."""
    lines: list[str] = []
    cur = ""
    for word in text.split(' '):
        trial = f"{cur} {word}".strip()
        if cur and measure(trial, st) > max_width:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines
