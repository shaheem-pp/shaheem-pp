"""One year of contributions, read from the public contributions page.

The page needs no token, and it counts private work when the profile is set to
show it. The events API never does, so it is not used.
"""

from __future__ import annotations

import os
import re
import urllib.request
from typing import Dict, List

USER = os.environ.get("GH_USER", "shaheem-pp")


def fetch_year() -> Dict[str, object]:
    req = urllib.request.Request(
        f"https://github.com/users/{USER}/contributions", headers={"User-Agent": f"{USER}-profile-readme"}
    )
    with urllib.request.urlopen(req, timeout=20) as res:
        html = res.read().decode("utf-8")

    counts = {}
    for cell_id, text in re.findall(r'for="(contribution-day-component-[\d-]+)"[^>]*>([^<]*)</tool-tip>', html):
        m = re.match(r"(\d+) contribution", text)
        counts[cell_id] = int(m.group(1)) if m else 0
    days: List[dict] = []
    for tag in re.findall(r"<td[^>]*data-date=\"[^\"]+\"[^>]*>", html):
        cell = re.search(r'id="([^"]+)"', tag)
        level = re.search(r'data-level="(\d)"', tag)
        days.append({
            "date": re.search(r'data-date="([^"]+)"', tag).group(1),
            "count": counts.get(cell.group(1), 0) if cell else 0,
            "level": int(level.group(1)) if level else 0,
        })
    if not days:
        raise RuntimeError("the contributions page has changed; no days found")
    days.sort(key=lambda d: d["date"])
    total = re.search(r"([\d,]+)\s+contributions?\s+in\s+the\s+last\s+year", html)
    return {"days": days, "total": int(total.group(1).replace(",", "")) if total else sum(counts.values())}
