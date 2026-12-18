"""Drawing layer for Grid Bot Elite lessons.

Adapted from course/blueprint-rebuild/v4/style.py. The Blueprint palette
(navy, cyan, white) is replaced with the Elite palette from
course/skills/elite_motion.py and course/tools/elite_headline.py:

  background navy  #050A12
  accent / chart   #14E0C8
  primary text     #FFFFFF
  muted text       #A0C4BE

Charts and diagrams are drawn in code. The first headline word is white.
The second headline word is teal. Worked examples carry an EXAMPLE badge.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
W, H = 1920, 1080
NAVY = (5, 10, 18)            # #050A12
NAVY2 = (8, 18, 28)
GLASS = (8, 20, 30)
TEAL = (0x14, 0xE0, 0xC8)     # #14E0C8
WHITE = (255, 255, 255)       # #FFFFFF
MUTED = (0xA0, 0xC4, 0xBE)    # #A0C4BE
LINE = (22, 42, 52)
FONT_DIR = ROOT / "skills/video-production/fonts/inter"
MIN_PX = 28
MX = 96
SEC = 40
DISCLAIMER = "Educational content only, not financial advice."
FOOT_Y = 824

TERMS = {
    "range", "ranging", "trend", "break", "regime", "regimes", "gap", "gaps",
    "line", "lines", "stop", "spot", "example", "paper", "fee", "fees",
    "spacing", "ladder", "order", "orders", "limit", "margin", "liquidation",
    "grid", "grids", "pair", "bybit", "pionex", "buffer", "checklist",
}


class FitError(RuntimeError):
    pass


@dataclass
class Log:
    texts: list = field(default_factory=list)

    def add(self, text: str, px: int, box: tuple) -> None:
        self.texts.append({"text": text[:80], "px": px, "box": [int(v) for v in box]})


@lru_cache(maxsize=None)
def font(px: int, weight: str = "bold") -> ImageFont.FreeTypeFont:
    if px < MIN_PX:
        raise FitError(f"text at {px}px is under the {MIN_PX}px floor")
    name = {"bold": "Inter-Bold.ttf", "medium": "Inter-Medium.ttf", "regular": "Inter-Regular.ttf"}[weight]
    return ImageFont.truetype(str(FONT_DIR / name), px)


def text_w(text: str, face: ImageFont.FreeTypeFont) -> float:
    return face.getlength(text)


def wrap(text: str, face: ImageFont.FreeTypeFont, width: float) -> list[str]:
    lines: list[str] = []
    cur = ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if cur and text_w(trial, face) > width:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines


def _is_hot(word: str) -> bool:
    bare = re.sub(r"[^\w,.%$-]", "", word).strip(".,")
    return bare.lower() in TERMS


def text_block(
    draw: ImageDraw.ImageDraw, log: Log, text: str, box: tuple, size: int, *,
    min_size: int = MIN_PX, weight: str = "bold", color=WHITE, hot=None,
    spacing: float = 1.22, align: str = "left", valign: str = "top", max_lines: int | None = None,
) -> tuple[int, int]:
    """Wrap text into box, shrinking toward min_size. Raises FitError if it cannot fit."""
    x0, y0, x1, y1 = box
    size = int(size)
    while True:
        face = font(max(size, MIN_PX), weight)
        lines = wrap(text, face, x1 - x0)
        lh = int(face.size * spacing)
        height = lh * len(lines) - int(face.size * (spacing - 1))
        widest = max((text_w(line, face) for line in lines), default=0)
        fits = height <= (y1 - y0) and widest <= (x1 - x0) and (max_lines is None or len(lines) <= max_lines)
        if fits:
            break
        if size <= min_size:
            raise FitError(f"'{text[:50]}' does not fit {box} at {size}px")
        size = max(min_size, size - 2)
    y = y0 if valign == "top" else y0 + ((y1 - y0) - height) // (2 if valign == "middle" else 1)
    for line in lines:
        lw = text_w(line, face)
        x = x0 if align == "left" else (x0 + (x1 - x0 - lw) / 2 if align == "center" else x1 - lw)
        if hot is None:
            draw.text((x, y), line, font=face, fill=color)
        else:
            cx = x
            parts = line.split(" ")
            for i, word in enumerate(parts):
                piece = word + (" " if i < len(parts) - 1 else "")
                draw.text((cx, y), piece, font=face, fill=hot if _is_hot(word) else color)
                cx += text_w(piece, face)
        log.add(line, face.size, (x, y, x + lw, y + face.size))
        y += lh
    return face.size, y - lh + face.size


def one_line(draw, log: Log, text: str, xy: tuple, size: int, weight="bold", color=WHITE, anchor="la",
             max_w: float | None = None) -> float:
    face = font(size, weight)
    width = text_w(text, face)
    if max_w is not None and width > max_w:
        raise FitError(f"'{text}' is {width:.0f}px wide, over {max_w:.0f}px")
    draw.text(xy, text, font=face, fill=color, anchor=anchor)
    x, y = xy
    if anchor[0] == "m":
        x -= width / 2
    elif anchor[0] == "r":
        x -= width
    log.add(text, size, (x, y - (size if anchor[1] in "bs" else 0), x + width, y + size))
    return width


def _headline_parts(text: str) -> list[tuple[str, tuple]]:
    words = text.split()
    if not words:
        return []
    parts = [(words[0], WHITE)]
    if len(words) > 1:
        parts.append((words[1], TEAL))
    if len(words) > 2:
        parts.append((" ".join(words[2:]), WHITE))
    return parts


def headline_width(text: str, size: int) -> float:
    parts = _headline_parts(text)
    if not parts:
        return 0
    gap = int(size * 0.28)
    total = 0
    for index, (word, _color) in enumerate(parts):
        total += text_w(word, font(size, "bold"))
        if index < len(parts) - 1:
            total += gap
    return total


def headline(draw, log: Log, text: str, xy: tuple, size: int, max_w: float) -> int:
    """First word white, second word teal #14E0C8, any further words white."""
    size = int(size)
    while size >= MIN_PX and headline_width(text, size) > max_w:
        size -= 2
    if headline_width(text, size) > max_w:
        raise FitError(f"headline '{text}' does not fit {max_w:.0f}px")
    x, y = xy
    gap = int(size * 0.28)
    parts = _headline_parts(text)
    for index, (word, color) in enumerate(parts):
        width = one_line(draw, log, word, (x, y), size, "bold", color)
        x += width + (gap if index < len(parts) - 1 else 0)
    return size


@lru_cache(maxsize=1)
def background() -> Image.Image:
    import numpy as np

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dist = np.sqrt(((xx - W * 0.55) / W) ** 2 + ((yy - H * 0.35) / H) ** 2)
    mix = np.clip(dist * 1.3, 0, 1)[..., None]
    base = (np.array(NAVY2) * (1 - mix) + np.array(NAVY) * mix).astype(np.uint8)
    image = Image.fromarray(base, "RGB")
    draw = ImageDraw.Draw(image)
    for x in range(0, W, 80):
        draw.line([(x, 0), (x, H)], fill=(12, 24, 32), width=1)
    for y in range(0, H, 80):
        draw.line([(0, y), (W, y)], fill=(12, 24, 32), width=1)
    return image


def glass(draw: ImageDraw.ImageDraw, box: tuple, outline=TEAL, width=3, radius=22, fill=GLASS) -> None:
    draw.rounded_rectangle(box, radius, fill=fill, outline=outline, width=width)


def example_badge(draw, log: Log, right: int, top: int) -> None:
    face = font(SEC, "bold")
    width = text_w("EXAMPLE", face) + 40
    draw.rounded_rectangle((right - width, top, right, top + 56), 10, fill=TEAL)
    one_line(draw, log, "EXAMPLE", (right - width / 2, top + 28), SEC, "bold", NAVY, anchor="mm")


def footer(draw, log: Log) -> None:
    one_line(draw, log, DISCLAIMER, (MX, FOOT_Y), 32, "medium", MUTED)


def caption(draw, log: Log, text: str) -> None:
    if not text.strip():
        return
    x0, y0, x1, y1 = (120, 900, 1800, 1040)
    draw.rounded_rectangle((x0 - 16, y0 - 8, x1 + 16, y1), 18, fill=(6, 14, 22))
    text_block(
        draw, log, text, (x0, y0 + 8, x1, y1 - 8), 40,
        min_size=28, weight="medium", color=WHITE, hot=TEAL, valign="middle", max_lines=2,
    )


def chip(draw, log: Log, text: str, xy: tuple) -> float:
    face = font(SEC, "bold")
    width = text_w(text, face) + 36
    x, y = xy
    draw.rounded_rectangle((x, y, x + width, y + 56), 12, outline=TEAL, width=3)
    one_line(draw, log, text, (x + 18, y + 8), SEC, "bold", WHITE)
    return width


def chart(draw, log: Log, box: tuple, points: list[float], title: str = "") -> None:
    """Code-drawn line. No prices, no currency, no dates. The badge says EXAMPLE."""
    x0, y0, x1, y1 = box
    glass(draw, box)
    if title:
        headline(draw, log, title, (x0 + 32, y0 + 28), 48, (x1 - x0) - 280)
    example_badge(draw, log, x1 - 28, y0 + 22)
    if len(points) < 2:
        raise FitError("a chart needs two points")
    lo, hi = min(points), max(points)
    pad = (hi - lo) * 0.12 or 1
    lo, hi = lo - pad, hi + pad
    px0, py0, px1, py1 = x0 + 48, y0 + 110, x1 - 48, y1 - 56

    # Left gutter so the rails never run through HIGH or LOW.
    # Ink boxes are measured for anchor "la": HIGH/LOW bottom at y+28,
    # START/END bottom at y+39.
    label_px = 28
    high_w = text_w("HIGH", font(label_px, "bold"))
    low_w = text_w("LOW", font(label_px, "bold"))
    gutter = max(high_w, low_w) + 18
    rail_x0 = px0 + gutter

    def xv(index: int) -> float:
        return rail_x0 + index / (len(points) - 1) * (px1 - rail_x0)

    def yv(value: float) -> float:
        return py1 - (value - lo) / (hi - lo) * (py1 - py0)

    for step in range(1, 4):
        y = py0 + (py1 - py0) * step / 4
        draw.line([(rail_x0, y), (px1, y)], fill=LINE, width=2)
    # Band from the first half of the series, so a later break leaves the rails.
    anchor = points[: max(2, len(points) // 2)]
    band_lo, band_hi = min(anchor), max(anchor)
    y_hi, y_lo = yv(band_hi), yv(band_lo)
    # 12px of clear ink between the word and the 3px rail.
    high_y = y_hi - 2 - 12 - 28
    low_y = y_lo + 2 + 12 - 7
    draw.line([(rail_x0, y_hi), (px1, y_hi)], fill=MUTED, width=3)
    draw.line([(rail_x0, y_lo), (px1, y_lo)], fill=MUTED, width=3)
    one_line(draw, log, "HIGH", (px0, high_y), label_px, "bold", MUTED)
    one_line(draw, log, "LOW", (px0, low_y), label_px, "bold", MUTED)
    pts = [(xv(i), yv(v)) for i, v in enumerate(points)]
    draw.line(pts, fill=TEAL, width=6, joint="curve")
    last_x, last_y = pts[-1]
    draw.ellipse((last_x - 8, last_y - 8, last_x + 8, last_y + 8), fill=WHITE)
    # Ink bottom of START/END sits at least 14px above the card border.
    axis_y = y1 - 14 - 39
    one_line(draw, log, "START", (rail_x0, axis_y), SEC, "regular", MUTED)
    one_line(draw, log, "END", (px1, axis_y), SEC, "regular", MUTED, anchor="ra")


def steps(draw, log: Log, box: tuple, lines: list[str], title: str) -> None:
    x0, y0, x1, y1 = box
    glass(draw, box)
    if title:
        headline(draw, log, title, (x0 + 32, y0 + 28), 48, x1 - x0 - 80)
    words = ("ONE", "TWO", "THREE", "FOUR", "FIVE", "SIX")
    y = y0 + 120
    for index, line in enumerate(lines[:6]):
        if y > y1 - 80:
            break
        one_line(draw, log, words[index], (x0 + 36, y), 36, "bold", TEAL)
        text_block(draw, log, line, (x0 + 180, y, x1 - 36, y + 72), 36, min_size=28, weight="medium", color=WHITE, hot=TEAL)
        y += 88


def checklist(draw, log: Log, box: tuple, lines: list[str], title: str) -> None:
    x0, y0, x1, y1 = box
    glass(draw, box)
    if title:
        headline(draw, log, title, (x0 + 32, y0 + 28), 48, x1 - x0 - 80)
    y = y0 + 120
    for line in lines[:8]:
        if y > y1 - 70:
            break
        draw.rounded_rectangle((x0 + 36, y + 6, x0 + 72, y + 42), 6, outline=TEAL, width=3)
        text_block(draw, log, line, (x0 + 96, y, x1 - 36, y + 64), 36, min_size=28, weight="medium", color=WHITE, hot=TEAL)
        y += 72


def columns(draw, log: Log, box: tuple, left_title: str, left: list[str], right_title: str, right: list[str]) -> None:
    x0, y0, x1, y1 = box
    glass(draw, box)
    mid = (x0 + x1) // 2
    draw.line([(mid, y0 + 24), (mid, y1 - 24)], fill=LINE, width=2)
    headline(draw, log, left_title, (x0 + 28, y0 + 28), 40, mid - x0 - 56)
    headline(draw, log, right_title, (mid + 28, y0 + 28), 40, x1 - mid - 56)
    y = y0 + 110
    for line in left[:5]:
        text_block(draw, log, line, (x0 + 28, y, mid - 24, y + 70), 32, min_size=28, weight="medium", color=WHITE, hot=TEAL)
        y += 78
    y = y0 + 110
    for line in right[:5]:
        text_block(draw, log, line, (mid + 28, y, x1 - 28, y + 70), 32, min_size=28, weight="medium", color=WHITE, hot=TEAL)
        y += 78


def title_block(draw, log: Log, kicker: str, title: str, subtitle: str) -> None:
    one_line(draw, log, kicker, (MX, 220), 36, "bold", TEAL)
    headline(draw, log, title, (MX, 300), 92, W - 2 * MX)
    if subtitle:
        text_block(
            draw, log, subtitle, (MX, 440, 1560, 700), 40,
            min_size=28, weight="medium", color=WHITE, hot=TEAL, max_lines=4,
        )
