"""Theme tokens, fonts and text layout for the README's SVG widgets.

GitHub shows README images through <img>, which cannot load web fonts, so each
SVG embeds a subset of the fonts it uses. Text is measured with the same fonts,
since SVG has no automatic layout. The widgets use shaheem.dev's fonts and pen
colour and have no background or borders, so they sit on GitHub's own page.
"""

from __future__ import annotations

import base64
import io
import os
from typing import Dict, List, Optional, Sequence, Tuple

from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

HERE = os.path.dirname(os.path.abspath(__file__))
SITE_FONTS = os.path.join(HERE, "..", "site", "static", "fonts")

# Text colours for GitHub's light (#ffffff) and dark (#0d1117) pages.
THEMES: Dict[str, Dict[str, str]] = {
    "light": {"ink": "#1f2328", "soft": "#59636e", "pen": "#cc3d1b"},
    "dark": {"ink": "#f0f6fc", "soft": "#9198a1", "pen": "#ff8a63"},
}

# key -> (file, variable-font axes to pin, letter-spacing in em)
FONTS: Dict[str, Tuple[str, Optional[Dict[str, float]], float]] = {
    "display": (os.path.join(SITE_FONTS, "bricolage.woff2"), {"wght": 700, "opsz": 48}, -0.03),
    "sans": (os.path.join(SITE_FONTS, "bricolage.woff2"), {"wght": 400, "opsz": 14}, 0.0),
    "hand": (os.path.join(SITE_FONTS, "caveat.woff2"), {"wght": 600}, 0.0),
    "mono": (os.path.join(HERE, "fonts", "plex-mono-400.ttf"), None, 0.0),
    "mono5": (os.path.join(HERE, "fonts", "plex-mono-500.ttf"), None, 0.0),
}

_loaded: Dict[str, TTFont] = {}


def _open(key: str) -> TTFont:
    path, axes, _ = FONTS[key]
    font = TTFont(path)
    return instantiateVariableFont(font, axes) if axes else font


def _font(key: str) -> TTFont:
    if key not in _loaded:
        _loaded[key] = _open(key)
    return _loaded[key]


def measure(text: str, font: str, size: float) -> float:
    f = _font(font)
    cmap = f.getBestCmap()
    hmtx = f["hmtx"]
    upm = f["head"].unitsPerEm
    space = hmtx[cmap[32]][0]
    advance = sum(hmtx[cmap[ord(c)]][0] if ord(c) in cmap else space for c in text)
    return advance * size / upm + FONTS[font][2] * size * len(text)


def esc(text: str) -> str:
    return (
        str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")
    )


def clip(text: str, font: str, size: float, width: float) -> str:
    if measure(text, font, size) <= width:
        return text
    while text and measure(text + "…", font, size) > width:
        text = text[:-1]
    return text.rstrip() + "…"


Run = Tuple[str, str, float, str]  # text, font, size, colour class


class Doc:
    """One SVG document: collects the text it draws so it can embed font subsets."""

    def __init__(self, theme: str, width: int):
        self.t = THEMES[theme]
        self.width = width
        self.used: Dict[str, set] = {}
        self.parts: List[str] = []
        self.styles: List[str] = []

    def add(self, *parts: str) -> None:
        self.parts.extend(parts)

    def line(self, x: float, y: float, runs: Sequence[Run], anchor: str = "start") -> str:
        """One line of text, in one or more styles."""
        spans = []
        for text, font, size, cls in runs:
            self.used.setdefault(font, set()).update(text)
            tracking = FONTS[font][2]
            spacing = f";letter-spacing:{tracking * size:.2f}px" if tracking else ""
            spans.append(
                f'<tspan class="{cls}" style="font-family:{font};font-size:{size}px{spacing}">{esc(text)}</tspan>'
            )
        a = f' text-anchor="{anchor}"' if anchor != "start" else ""
        return f'<text x="{x:.1f}" y="{y:.1f}"{a}>{"".join(spans)}</text>'

    def text(self, x: float, y: float, text: str, font: str, size: float, cls: str = "ink", anchor: str = "start") -> str:
        return self.line(x, y, [(text, font, size, cls)], anchor)

    def _faces(self) -> str:
        faces = []
        for key, chars in sorted(self.used.items()):
            font = _open(key)
            opts = Options()
            opts.flavor = "woff2"
            opts.layout_features = ["kern", "liga", "calt"]
            opts.hinting = False
            sub = Subsetter(opts)
            sub.populate(text="".join(chars) + " ")
            sub.subset(font)
            font.flavor = "woff2"
            buf = io.BytesIO()
            font.save(buf)
            data = base64.b64encode(buf.getvalue()).decode()
            faces.append(f"@font-face{{font-family:{key};src:url(data:font/woff2;base64,{data}) format('woff2')}}")
        return "\n".join(faces)

    def render(self, height: float, title: str) -> str:
        colours = "".join(f".{k}{{fill:{v}}}" for k, v in self.t.items())
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.width}" height="{height:.0f}" '
            f'viewBox="0 0 {self.width} {height:.0f}" role="img" aria-label="{esc(title)}">\n'
            f"<title>{esc(title)}</title>\n"
            f"<style>\n{self._faces()}\ntext{{white-space:pre}}\n{colours}\n"
            + "\n".join(self.styles)
            + "\n@media (prefers-reduced-motion:reduce){*{animation:none!important}}\n</style>\n"
            + "\n".join(self.parts)
            + "\n</svg>\n"
        )
