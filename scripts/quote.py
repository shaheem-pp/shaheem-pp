"""The quote widget: one quote from quotes.json, a new one each day.

The day's quote is random but fixed for the whole day, so the six-hourly runs
agree. Quotes are shuffled into a new order for each pass through the list, so
none repeats until all of them have been shown.
"""

from __future__ import annotations

import json
import os
import random
from datetime import date
from typing import Dict, List

from svgkit import Doc, measure

QUOTES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "quotes.json")


def load_quotes() -> List[Dict[str, str]]:
    with open(QUOTES, encoding="utf-8") as f:
        return json.load(f)


def pick(quotes: List[Dict[str, str]], day: date) -> Dict[str, str]:
    n = len(quotes)
    order = list(range(n))
    random.Random(day.toordinal() // n).shuffle(order)
    return quotes[order[day.toordinal() % n]]


def wrap(text: str, font: str, size: float, width: float) -> List[str]:
    lines: List[str] = []
    for word in text.split():
        if lines and measure(f"{lines[-1]} {word}", font, size) <= width:
            lines[-1] += f" {word}"
        else:
            lines.append(word)
    return lines


def render_quote(theme: str, quote: Dict[str, str]) -> str:
    """The quote, then who said it and their title, then where it was said."""
    W, size, leading, width = 840, 30, 38, 760
    doc = Doc(theme, W)
    doc.add(doc.text(0, 30, "today’s quote", "hand", 26, "pen"))
    y = 30 + 22 + size
    for line in wrap(f"“{quote['text']}”", "display", size, width):
        doc.add(doc.text(0, y, line, "display", size, "ink"))
        y += leading

    # "— Name, title": the name in ink, the title softer, wrapped as one line of text.
    name, role = f"— {quote['by']}", f", {quote['role']}"
    y += 8
    lines = wrap(name + role, "sans", 17, width)
    for i, line in enumerate(lines):
        if i == 0 and line.startswith(name):
            doc.add(doc.line(0, y, [(name, "sans", 17, "ink"), (line[len(name):], "sans", 17, "soft")]))
        else:
            doc.add(doc.text(0, y, line, "sans", 17, "soft"))
        y += 24
    for line in wrap(quote["source"], "sans", 15, width):
        doc.add(doc.text(0, y, line, "sans", 15, "soft"))
        y += 21

    title = f"Today’s quote: “{quote['text']}” — {quote['by']}, {quote['role']}. {quote['source']}."
    return doc.render(y - 7, title)
