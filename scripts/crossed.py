"""The fun widget: the past year, crossed off by hand, one day at a time.

Each active day gets a pen stroke, and busy days get crossed out twice. The
strokes draw themselves in order when the image loads.
"""

from __future__ import annotations

import hashlib
from datetime import date

from svgkit import Doc


def _jitter(key: str, n: int) -> list:
    """Small stable wobbles per day, so the strokes look hand drawn but never change."""
    h = hashlib.sha1(key.encode()).digest()
    return [(b / 255 - 0.5) for b in h[:n]]


def render_crossed(theme: str, year: dict) -> str:
    days = year["days"]
    W, step, top = 840, 15.6, 58
    doc = Doc(theme, W)
    first, last = date.fromisoformat(days[0]["date"]), date.fromisoformat(days[-1]["date"])
    doc.add(
        doc.text(0, 30, "a year, crossed off", "hand", 26, "pen"),
        doc.text(W, 30, f"{first:%b %Y} – {last:%b %Y}", "sans", 14, "soft", anchor="end"),
    )
    doc.styles.append(
        ".s{stroke-dasharray:14;stroke-dashoffset:14;animation:draw .35s ease-out forwards}"
        "@keyframes draw{to{stroke-dashoffset:0}}"
        "@media (prefers-reduced-motion:reduce){.s{stroke-dashoffset:0}}"
    )
    pen, soft = doc.t["pen"], doc.t["soft"]
    # Weeks run down the columns, Sunday on top, like GitHub's own calendar.
    offset = (first.weekday() + 1) % 7
    marks = []
    drawn = 0
    for i, d in enumerate(days):
        n = i + offset
        cx, cy = 6 + (n // 7) * step, top + 6 + (n % 7) * step
        j = _jitter(d["date"], 6)
        if not (d["count"] or d["level"]):
            marks.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="1.3" fill="{soft}" fill-opacity=".45"/>')
            continue
        delay = f"animation-delay:{drawn * 0.012:.2f}s"
        drawn += 1
        width = 1.6 + 0.35 * d["level"]
        marks.append(
            f'<path class="s" style="{delay}" d="M{cx - 5 + j[0]:.1f} {cy + 4 + j[1]:.1f}L{cx + 5 + j[2]:.1f} {cy - 4 + j[3]:.1f}" '
            f'stroke="{pen}" stroke-width="{width:.2f}" stroke-linecap="round" fill="none"/>'
        )
        if d["level"] >= 3:
            marks.append(
                f'<path class="s" style="{delay}" d="M{cx - 5 + j[4]:.1f} {cy - 4:.1f}L{cx + 5:.1f} {cy + 4 + j[5]:.1f}" '
                f'stroke="{pen}" stroke-width="{width:.2f}" stroke-linecap="round" fill="none"/>'
            )
    doc.add(*marks)
    H = top + 7 * step + 4
    active = sum(1 for d in days if d["count"] or d["level"])
    return doc.render(H, f"The past year of {len(days)} days, with {active} active days crossed off by hand")
