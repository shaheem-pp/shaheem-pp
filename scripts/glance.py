"""The useful widget: the past year of GitHub contributions in four numbers."""

from __future__ import annotations

from collections import Counter
from datetime import date

from svgkit import Doc


def render_glance(theme: str, year: dict) -> str:
    days = year["days"]
    active = [d for d in days if d["count"] or d["level"]]
    longest = run = 0
    for d in days:
        run = run + 1 if d["count"] or d["level"] else 0
        longest = max(longest, run)
    weekdays = Counter()
    for d in days:
        weekdays[date.fromisoformat(d["date"]).strftime("%A")] += d["count"]
    busiest = weekdays.most_common(1)[0][0] + "s" if sum(weekdays.values()) else "–"

    W, col = 840, 210
    doc = Doc(theme, W)
    doc.add(doc.text(0, 30, "at a glance", "hand", 26, "pen"))
    stats = [
        (f"{year['total']:,}", "", "contributions, past year"),
        (f"{len(active)}", "", "active days, past year"),
        (f"{longest}", " days", "longest streak"),
        (busiest, "", "busiest day of the week"),
    ]
    for i, (value, unit, label) in enumerate(stats):
        x = i * col
        doc.add(
            doc.line(x, 96, [(value, "display", 46 if len(value) < 7 else 36, "ink")] + ([(unit, "sans", 18, "soft")] if unit else [])),
            doc.text(x, 124, label, "sans", 15, "soft"),
        )
    title = (
        f"{year['total']:,} contributions and {len(active)} active days in the past year. "
        f"Longest streak {longest} days. Busiest on {busiest}."
    )
    return doc.render(140, title)
