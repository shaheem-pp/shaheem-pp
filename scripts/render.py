"""Draws the profile README's three widgets into a folder of SVGs.

.github/workflows/render.yml runs this every six hours and publishes the folder
to the `output` branch, which README.md links to. The quote changes once a day,
on Toronto's date.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import date, datetime
from zoneinfo import ZoneInfo

from crossed import render_crossed
from github import fetch_year
from glance import render_glance
from quote import load_quotes, pick, render_quote
from svgkit import THEMES


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("out")
    parser.add_argument("--data", help="draw from a saved JSON file instead of calling GitHub")
    parser.add_argument("--save-data", help="also save what GitHub returned, for --data")
    parser.add_argument("--day", help="draw the quote for this date (YYYY-MM-DD) instead of today")
    args = parser.parse_args()

    if args.data:
        with open(args.data, encoding="utf-8") as f:
            data = json.load(f)
    else:
        data = fetch_year()
    if args.save_data:
        with open(args.save_data, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    day = date.fromisoformat(args.day) if args.day else datetime.now(ZoneInfo("America/Toronto")).date()
    quote = pick(load_quotes(), day)

    os.makedirs(args.out, exist_ok=True)
    for theme in THEMES:
        widgets = (
            ("glance", render_glance(theme, data)),
            ("crossed", render_crossed(theme, data)),
            ("quote", render_quote(theme, quote)),
        )
        for name, svg in widgets:
            with open(os.path.join(args.out, f"{name}-{theme}.svg"), "w", encoding="utf-8") as f:
                f.write(svg)
    # The output branch holds only images, so Vercel should not try to build it.
    with open(os.path.join(args.out, "vercel.json"), "w", encoding="utf-8") as f:
        f.write('{ "git": { "deploymentEnabled": false } }\n')
    print(f"wrote {len(os.listdir(args.out))} files to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
