"""Small code-drawn diagrams for key-line beats, picked by what the beat says.

No figures are drawn (a number is on screen only when the beat says it, and
the key line already prints it). Navy, cyan and white only. Each motif fills a
square panel; the label under it is 30px or larger.
"""
from __future__ import annotations

import math
import re

from style import CYAN, DIM, GLASS, LINE, WHITE, Log, one_line

RULES = [
    ("skip", r"\b(margin|liquidation|liquidated|leverage|borrowed|borrow|isolated|cross|contract|contracts|multiple|futures)\b"),
    ("stop", r"\b(stop|finish|confirmed|confirm)\b"),
    ("size", r"\b(ceiling|position size|divided by|division)\b"),
    ("ruler", r"\b(dollar|dollars|width|equal dollars|measure)\b"),
    ("fee", r"\b(fee|fees|cents|charge)\b"),
    ("break", r"\b(break|jump|leaves?|left|outside|trend)\b"),
    ("band", r"\b(range|ranging|inside|top line|bottom line|middle|near the top|near the bottom)\b"),
    ("ladder", r"\b(gap|gaps|ladder|lines|spacing|step|grids?)\b"),
    ("calendar", r"\b(date|dates|day|daily|UTC|October|July|August|September|March|window)\b"),
    ("page", r"\b(page|pages|write|written|notebook|notes|paper|form|journal|label|sentence|card|bring|keep)\b"),
    ("check", r"\b(check|recount|count|question|answer|self-check)\b"),
]
LABELS = {
    "skip": "Not taught here", "stop": "Stop rule", "fee": "Fee", "size": "Position size",
    "ruler": "Measure the width", "ladder": "Lines and gaps", "break": "Leaves the lines",
    "band": "Inside the range", "calendar": "Daily closing price", "page": "Your page", "check": "Check it",
}


def pick(text: str, previous: str | None) -> str | None:
    low = text or ""
    hits = [name for name, rx in RULES if re.search(rx, low, re.I)]
    # A journal line that merely lists "fee" as a column is a page, not a fee pie.
    if "fee" in hits and re.search(r"\bjournal\b", low, re.I):
        hits = [name for name in hits if name != "fee"]
    # Reading the next close before a jump counts as confirmed is a closing-price
    # plate. "Confirmed" and "jump" must not pull in the stop octagon or the break chart.
    if re.search(r"closing price", low, re.I) and re.search(r"before it treats", low, re.I):
        hits = ["calendar"]
    for name in hits:
        if name != previous:
            return name
    # Only the same diagram fits again: keep it (the key line still changes) rather than show the mascot.
    return hits[0] if hits else None


def draw(dr, log: Log, name: str, box: tuple) -> None:
    x0, y0, x1, y1 = box
    dr.rounded_rectangle(box, 26, fill=GLASS, outline=LINE, width=3)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 - 30
    s = min(x1 - x0, y1 - y0) * 0.34
    if name == "ladder":
        for i in range(7):
            y = cy - s + i * (2 * s / 6)
            dr.line([(cx - s, y), (cx + s, y)], fill=CYAN, width=5)
        for i in range(6):
            y = cy - s + (i + 0.5) * (2 * s / 6)
            dr.ellipse((cx + s * 0.55 - 7, y - 7, cx + s * 0.55 + 7, y + 7), fill=WHITE)
    elif name in ("band", "break"):
        for y in (cy - s * 0.55, cy + s * 0.55):
            for xx in range(int(cx - s), int(cx + s), 22):
                dr.line([(xx, y), (min(xx + 12, cx + s), y)], fill=CYAN, width=5)
        pts = []
        for k in range(49):
            t = k / 48
            x = cx - s + t * 2 * s
            if name == "band":
                y = cy + s * 0.4 * math.sin(t * 13)
            else:
                y = cy + s * 0.3 * math.sin(t * 13) if t < 0.6 else cy - s * 0.3 - (t - 0.6) * s * 1.1
            x = min(max(x, x0 + 16), x1 - 16)
            y = min(max(y, y0 + 16), y1 - 16)
            pts.append((x, y))
        dr.line(pts, fill=WHITE, width=6, joint="curve")
    elif name == "calendar":
        dr.rounded_rectangle((cx - s, cy - s * 0.8, cx + s, cy + s), 18, outline=CYAN, width=6)
        dr.rectangle((cx - s, cy - s * 0.8, cx + s, cy - s * 0.35), fill=CYAN)
        for i in range(3):
            for j in range(4):
                gx = cx - s * 0.7 + j * s * 0.47
                gy = cy - s * 0.1 + i * s * 0.36
                fill = WHITE if (i, j) == (1, 2) else LINE
                dr.rounded_rectangle((gx - 16, gy - 12, gx + 16, gy + 12), 5, fill=fill)
    elif name == "page":
        dr.rounded_rectangle((cx - s * 0.75, cy - s, cx + s * 0.75, cy + s), 16, fill=(232, 240, 248))
        for i in range(5):
            y = cy - s * 0.6 + i * s * 0.32
            dr.line([(cx - s * 0.5, y), (cx + s * (0.5 if i % 2 == 0 else 0.15), y)], fill=(40, 70, 100), width=6)
        dr.line([(cx + s * 0.2, cy + s * 0.65), (cx + s * 0.95, cy - s * 0.15)], fill=CYAN, width=12)
    elif name == "ruler":
        dr.line([(cx - s, cy), (cx + s, cy)], fill=CYAN, width=8)
        for i, frac in enumerate((0.0, 0.5, 1.0)):
            xx = cx - s + frac * 2 * s
            dr.line([(xx, cy - 28), (xx, cy + 28)], fill=WHITE, width=6)
        dr.line([(cx - s * 0.15, cy - 70), (cx + s * 0.55, cy - 70)], fill=CYAN, width=4)
    elif name == "size":
        dr.rounded_rectangle((cx - s, cy - 36, cx + s, cy + 36), 12, outline=CYAN, width=6)
        for i in range(1, 4):
            xx = cx - s + i * (2 * s / 4)
            dr.line([(xx, cy - 36), (xx, cy + 36)], fill=WHITE, width=4)
    elif name == "fee":
        dr.ellipse((cx - s * 0.8, cy - s * 0.8, cx + s * 0.8, cy + s * 0.8), outline=CYAN, width=8)
        dr.ellipse((cx - s * 0.55, cy - s * 0.55, cx + s * 0.55, cy + s * 0.55), outline=LINE, width=4)
        dr.pieslice((cx - s * 0.8, cy - s * 0.8, cx + s * 0.8, cy + s * 0.8), -90, -60, fill=WHITE)
    elif name == "stop":
        r = s * 0.9
        pts = [(cx + r * math.cos(math.radians(22.5 + 45 * k)), cy + r * math.sin(math.radians(22.5 + 45 * k)))
               for k in range(8)]
        dr.polygon(pts, outline=CYAN, fill=(0, 70, 92), width=8)
        dr.line([(cx - r * 0.45, cy), (cx + r * 0.45, cy)], fill=WHITE, width=14)
    elif name == "skip":
        dr.rounded_rectangle((cx - s, cy - s * 0.7, cx + s, cy + s * 0.7), 16, outline=LINE, width=5)
        pts = [(cx - s * 0.8 + k * s * 0.32, cy + (0.35 if k % 2 == 0 else -0.25) * s) for k in range(6)]
        dr.line(pts, fill=DIM, width=6)
        dr.ellipse((cx - s * 0.95, cy - s * 0.95, cx + s * 0.95, cy + s * 0.95), outline=CYAN, width=10)
        dr.line([(cx - s * 0.67, cy + s * 0.67), (cx + s * 0.67, cy - s * 0.67)], fill=CYAN, width=10)
    elif name == "check":
        dr.ellipse((cx - s, cy - s, cx + s, cy + s), outline=CYAN, width=8)
        dr.line([(cx - s * 0.45, cy), (cx - s * 0.1, cy + s * 0.35), (cx + s * 0.5, cy - s * 0.35)],
                fill=WHITE, width=14, joint="curve")
    one_line(dr, log, LABELS[name], ((x0 + x1) / 2, y1 - 64), 32, "bold", DIM, anchor="ma")
