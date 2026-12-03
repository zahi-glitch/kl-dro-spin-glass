"""Generate the EVaRia logo: a shield holding a loss distribution whose tail beyond the VaR is highlighted.

    python assets/make_logo.py        # needs fonttools (and cairosvg for the PNG renders)

The wordmark is set in Lora (SIL Open Font License) and converted to outlines, so the SVGs need no font.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

HERE = Path(__file__).resolve().parent
FONTS = Path("/usr/share/fonts/truetype/google-fonts")
INK, GARNET, PAPER = "#1d2a44", "#c0395a", "#ffffff"
DARK_INK, DARK_PAPER = "#e9edf5", "#0f1626"

SHIELD = "M44 10 H156 Q190 10 190 44 V108 C190 160 152 197 100 222 C48 197 10 160 10 108 V44 Q10 10 44 10 Z"


def curve(x0=30, x1=172, base=158, height=86, var_x=112):
    """A right-skewed loss density (gamma-shaped) drawn inside the shield; returns paths."""
    x = np.linspace(0, 1, 160)
    k = 3.0
    y = x ** (k - 1) * np.exp(-x * 6.2)
    y /= y.max()
    X = x0 + (x1 - x0) * x
    Y = base - height * y
    line = "M" + " L".join(f"{a:.2f} {b:.2f}" for a, b in zip(X, Y))
    body = line + f" L{x1:.2f} {base} L{x0:.2f} {base} Z"
    tail_mask = X >= var_x
    Xt, Yt = X[tail_mask], Y[tail_mask]
    tail = (f"M{var_x:.2f} {base} L{var_x:.2f} {np.interp(var_x, X, Y):.2f} "
            + " ".join(f"L{a:.2f} {b:.2f}" for a, b in zip(Xt, Yt)) + f" L{x1:.2f} {base} Z")
    return line, body, tail, (var_x, np.interp(var_x, X, Y), base)


def mark(ink, paper, accent, size=None):
    line, body, tail, (vx, vy, base) = curve()
    wh = f' width="{size}" height="{size * 232 / 200:.0f}"' if size else ""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 232"{wh}>
  <defs><clipPath id="s"><path d="{SHIELD}"/></clipPath></defs>
  <path d="{SHIELD}" fill="{ink}"/>
  <g clip-path="url(#s)">
    <path d="{body}" fill="{paper}" fill-opacity="0.16"/>
    <path d="{tail}" fill="{accent}"/>
    <path d="{line}" fill="none" stroke="{paper}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>
    <line x1="{vx:.2f}" y1="{vy - 14:.2f}" x2="{vx:.2f}" y2="{base:.2f}" stroke="{paper}" stroke-width="3" stroke-linecap="round"/>
    <line x1="22" y1="{base}" x2="178" y2="{base}" stroke="{paper}" stroke-width="3" stroke-linecap="round" stroke-opacity="0.55"/>
  </g>
</svg>"""


def glyph_paths(text, font_file, wght, size, x, baseline):
    """Outline paths for `text` set in a variable font at weight `wght`; returns (svg path list, advance)."""
    font = instantiateVariableFont(TTFont(font_file), {"wght": wght})
    gs, cmap = font.getGlyphSet(), font.getBestCmap()
    scale = size / font["head"].unitsPerEm
    out = []
    for ch in text:
        name = cmap[ord(ch)]
        pen = SVGPathPen(gs)
        gs[name].draw(TransformPen(pen, (scale, 0, 0, -scale, x, baseline)))
        out.append(pen.getCommands())
        x += gs[name].width * scale
    return out, x


def wordmark_svg(ink, accent, paper=None):
    """Mark + wordmark: 'EVaR' upright in ink, 'ia' italic in the accent colour."""
    m = mark(ink, paper or PAPER, accent).split("\n", 1)[1].rsplit("</svg>", 1)[0]
    p1, x = glyph_paths("EVaR", FONTS / "Lora-Variable.ttf", 600, 150, 250, 172)
    p2, x2 = glyph_paths("ia", FONTS / "Lora-Italic-Variable.ttf", 500, 150, x + 4, 172)
    w = int(x2 + 30)
    letters = "".join(f'<path d="{d}" fill="{ink}"/>' for d in p1) + "".join(f'<path d="{d}" fill="{accent}"/>' for d in p2)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 232"><g>{m}</g>{letters}</svg>'


def main():
    files = {
        "evaria-mark.svg": mark(INK, PAPER, GARNET),
        "evaria-logo.svg": wordmark_svg(INK, GARNET),
        "evaria-logo-dark.svg": wordmark_svg(DARK_INK, "#ef6f8c", DARK_PAPER),   # for dark backgrounds
    }
    for name, svg in files.items():
        (HERE / name).write_text(svg)
    try:
        import cairosvg
        cairosvg.svg2png(url=str(HERE / "evaria-logo.svg"), write_to=str(HERE / "evaria-logo.png"), output_width=1200)
        cairosvg.svg2png(url=str(HERE / "evaria-mark.svg"), write_to=str(HERE / "evaria-mark.png"), output_width=512)
        cairosvg.svg2png(url=str(HERE / "evaria-logo-dark.svg"), write_to=str(HERE / "evaria-logo-dark.png"),
                         output_width=1200)
    except ImportError:
        print("cairosvg not installed: SVGs only")
    print("written:", ", ".join(sorted(p.name for p in HERE.glob("evaria-*"))))


if __name__ == "__main__":
    main()
