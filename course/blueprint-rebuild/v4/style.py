"""Drawing layer for the BP-04 to BP-11 renderer (v4).

Navy, cyan and white, Inter, the BP-01 to BP-03 brand frame. Every piece of
text goes through `text_block`, which refuses any size under 28 px and refuses
text that does not fit its box. Each frame keeps a log of what it drew so the
gates can check sizes and boxes after the fact.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[3]
W, H = 1920, 1080
NAVY = (7, 12, 22)
NAVY2 = (12, 24, 44)
GLASS = (11, 26, 48)
CYAN = (0, 212, 255)
CYAN_DIM = (0, 120, 150)
WHITE = (240, 244, 249)
DIM = (176, 194, 214)
LINE = (34, 72, 100)
FONT_DIR = ROOT / "skills/video-production/fonts/inter"
MIN_PX = 28
MX = 96
# Secondary text is 40px em so the cap height clears 28px on screen.
SEC = 40
FOOT_PX = 40
SAFE = (MX, 54, W - MX, H - 48)
# Right edge sits 2px inside the 96px margin so a 3px stroke still clears 96px.
STAGE = (MX, 140, W - MX - 2, 820)
CAPTION = (MX, 848, W - MX, 980)
# Bottom of the footer ink box sits at least 45px above the frame edge.
# +8px above the 45px floor so a descender such as "y" still clears 46px.
FOOT_Y = H - 45 - FOOT_PX - 8
# The full title poster (coin logos, "Consistent returns", "Proven strategy",
# an author name) is retired. Only this clean GRID BOT BUILDER crop may be loaded.
WORDMARK = ROOT / "course/images/style-ref/gridbot-builder-wordmark.png"
RETIRED_COVER_NAME = "01M6MSHVNHX3WQH81XS8KQK1HT.png"
CROP_SIZE = (500, 124)
POSTER_SIZE = (1024, 1536)
MASCOT = ROOT / "course/images/mascot/blueprint-mascot.png"
FOOT = "Education only. Not financial advice."

TERMS = {
    "range", "ranging", "trend", "break", "regime", "regimes", "gap", "gaps", "top", "bottom",
    "line", "lines", "middle", "closing", "close", "stop", "finish", "spot", "example", "paper",
    "page", "fee", "fees", "spacing", "ladder", "size", "order", "orders", "limit", "contract",
    "margin", "liquidation", "multiple", "borrowed", "inside", "outside", "buy", "sell", "dates",
    "window", "rule", "blank", "count", "grid", "grids", "coin", "pair", "width",
}


class FitError(RuntimeError):
    pass


@dataclass
class Log:
    texts: list = field(default_factory=list)

    def add(self, text: str, px: int, box: tuple) -> None:
        self.texts.append({"text": text[:60], "px": px, "box": [int(v) for v in box]})


@lru_cache(maxsize=None)
def font(px: int, weight: str = "bold") -> ImageFont.FreeTypeFont:
    if px < MIN_PX:
        raise FitError(f"text at {px}px is under the {MIN_PX}px floor")
    name = {"bold": "Inter-Bold.ttf", "medium": "Inter-Medium.ttf", "regular": "Inter-Regular.ttf"}[weight]
    return ImageFont.truetype(str(FONT_DIR / name), px)


def text_w(text: str, f: ImageFont.FreeTypeFont) -> float:
    return f.getlength(text)


def wrap(text: str, f: ImageFont.FreeTypeFont, width: float) -> list[str]:
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if cur and text_w(trial, f) > width:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines


def _is_hot(word: str) -> bool:
    bare = re.sub(r"[^\w,.%$-]", "", word).strip(".,")
    return bool(re.search(r"\d", bare)) or bare.lower() in TERMS


def text_block(
    draw: ImageDraw.ImageDraw, log: Log, text: str, box: tuple, size: int, *,
    min_size: int = MIN_PX, weight: str = "bold", color=WHITE, hot=None,
    spacing: float = 1.22, align: str = "left", valign: str = "top", max_lines: int | None = None,
) -> tuple[int, int]:
    """Wrap text into box, shrinking toward min_size. Raises FitError if it cannot fit.

    hot: colour for numbers and course terms, or None for one colour.
    Returns (font px used, bottom y).
    """
    x0, y0, x1, y1 = box
    size = int(size)
    while True:
        f = font(max(size, MIN_PX), weight)
        lines = wrap(text, f, x1 - x0)
        lh = int(f.size * spacing)
        height = lh * len(lines) - int(f.size * (spacing - 1))
        widest = max((text_w(line, f) for line in lines), default=0)
        fits = height <= (y1 - y0) and widest <= (x1 - x0) and (max_lines is None or len(lines) <= max_lines)
        if fits:
            break
        if size <= min_size:
            raise FitError(f"'{text[:50]}' does not fit {box} at {size}px")
        size = max(min_size, size - 2)
    y = y0 if valign == "top" else y0 + ((y1 - y0) - height) // (2 if valign == "middle" else 1)
    for line in lines:
        lw = text_w(line, f)
        x = x0 if align == "left" else (x0 + (x1 - x0 - lw) / 2 if align == "center" else x1 - lw)
        if hot is None:
            draw.text((x, y), line, font=f, fill=color)
        else:
            cx = x
            for i, word in enumerate(line.split(" ")):
                piece = word + (" " if i < len(line.split(" ")) - 1 else "")
                draw.text((cx, y), piece, font=f, fill=hot if _is_hot(word) else color)
                cx += text_w(piece, f)
        log.add(line, f.size, (x, y, x + lw, y + f.size))
        y += lh
    return f.size, y - lh + f.size


def one_line(draw, log: Log, text: str, xy: tuple, size: int, weight="bold", color=WHITE, anchor="la",
             max_w: float | None = None) -> float:
    f = font(size, weight)
    w = text_w(text, f)
    if max_w is not None and w > max_w:
        raise FitError(f"'{text}' is {w:.0f}px wide, over {max_w:.0f}px")
    draw.text(xy, text, font=f, fill=color, anchor=anchor)
    x, y = xy
    if anchor[0] == "m":
        x -= w / 2
    elif anchor[0] == "r":
        x -= w
    log.add(text, size, (x, y - (size if anchor[1] in "bs" else 0), x + w, y + size))
    return w


# ---------------------------------------------------------------- brand art

def _knockout(im: Image.Image) -> Image.Image:
    arr = np.asarray(im.convert("RGB")).astype(np.float32)
    lum = arr.max(axis=2)
    alpha = np.clip((lum - 60) * 2.2, 0, 255).astype(np.uint8)
    return Image.fromarray(np.dstack([arr.astype(np.uint8), alpha]), "RGBA")


def refuse_retired_cover(path: Path, im: Image.Image | None = None) -> None:
    """The full title poster must not be opened, even if someone puts the file back."""
    if path.name == RETIRED_COVER_NAME:
        raise SystemExit(
            "title cover is retired. It printed Consistent returns and Proven strategy. "
            "Use the clean logo crop only."
        )
    if im is not None and im.size == POSTER_SIZE:
        raise SystemExit("refusing a 1024x1536 title poster. Only the clean logo crop is allowed.")


@lru_cache(maxsize=1)
def wordmark() -> Image.Image:
    """The clean GRID BOT BUILDER crop. The full cover file is not on disk."""
    retired = WORDMARK.with_name(RETIRED_COVER_NAME)
    if retired.is_file():
        raise SystemExit(f"retired title cover is still present: {retired.name}")
    src = Image.open(WORDMARK).convert("RGB")
    refuse_retired_cover(WORDMARK, src)
    if src.size != CROP_SIZE:
        raise SystemExit(f"wordmark must be the {CROP_SIZE[0]}x{CROP_SIZE[1]} logo crop, not a poster")
    return _knockout(src)


@lru_cache(maxsize=1)
def mascot() -> Image.Image:
    im = Image.open(MASCOT).convert("RGBA")
    arr = np.asarray(im).copy()
    dark = arr[..., :3].max(axis=2) < 18
    arr[..., 3] = np.where(dark, 0, arr[..., 3])
    return Image.fromarray(arr, "RGBA")


def scaled(im: Image.Image, height: int) -> Image.Image:
    r = height / im.height
    return im.resize((max(1, int(im.width * r)), height), Image.Resampling.LANCZOS)


@lru_cache(maxsize=1)
def background() -> Image.Image:
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W * 0.55) / W) ** 2 + ((yy - H * 0.35) / H) ** 2)
    t = np.clip(d * 1.3, 0, 1)[..., None]
    base = (np.array(NAVY2) * (1 - t) + np.array(NAVY) * t).astype(np.uint8)
    im = Image.fromarray(base, "RGB")
    dr = ImageDraw.Draw(im)
    for x in range(0, W, 64):
        dr.line([(x, 0), (x, H)], fill=(16, 32, 54), width=1)
    for y in range(0, H, 64):
        dr.line([(0, y), (W, y)], fill=(16, 32, 54), width=1)
    return im


def chrome(lesson_no: str, title: str, log: Log, footer: bool = True) -> Image.Image:
    im = background().copy()
    wm = scaled(wordmark(), 58)
    im.paste(wm, (MX - 6, 54), wm)
    dr = ImageDraw.Draw(im)
    tag = f"Lesson {int(lesson_no)}  ·  {title}"
    f = font(SEC, "medium")
    while text_w(tag, f) > W - 2 * MX - wm.width - 60:
        tag = tag[:-4] + "…"
    one_line(dr, log, tag, (W - MX, 62), SEC, "medium", DIM, anchor="ra")
    dr.line([(MX, 128), (W - MX, 128)], fill=LINE, width=2)
    if footer:
        one_line(dr, log, FOOT, (MX, FOOT_Y), FOOT_PX, "medium", DIM)
    return im


def glass(dr: ImageDraw.ImageDraw, box: tuple, outline=CYAN, width=3, radius=22, fill=GLASS) -> None:
    dr.rounded_rectangle(box, radius, fill=fill, outline=outline, width=width)


def example_badge(dr, log: Log, right: int, top: int) -> None:
    f = font(SEC, "bold")
    w = text_w("EXAMPLE", f) + 40
    dr.rounded_rectangle((right - w, top, right, top + 56), 10, fill=CYAN)
    one_line(dr, log, "EXAMPLE", (right - w / 2, top + 28), SEC, "bold", NAVY, anchor="mm")


def strike(dr, box: tuple, color=CYAN, width=6) -> None:
    x0, y0, x1, y1 = box
    dr.line([(x0 - 8, (y0 + y1) / 2), (x1 + 8, (y0 + y1) / 2)], fill=color, width=width)


def caption(dr, log: Log, text: str) -> None:
    x0, y0, x1, y1 = CAPTION
    dr.rounded_rectangle((x0 - 24, y0 - 8, x1 + 24, y1 + 6), 18, fill=(6, 14, 28))
    text_block(dr, log, text, (x0, y0 + 6, x1, y1), 40, min_size=32, weight="medium", color=WHITE,
               hot=CYAN, valign="middle", max_lines=2)


# ---------------------------------------------------------------- charts

def fmt(v: float) -> str:
    return f"{v:,.0f}"


def chart(dr, log: Log, box: tuple, series: list[dict], *, levels=(), marks=(), title: str = "",
          reveal: float = 1.0) -> None:
    """Daily closing prices as a line, horizontal levels, dated marks. All labels 28px or larger."""
    x0, y0, x1, y1 = box
    glass(dr, box)
    if title:
        one_line(dr, log, title, (x0 + 32, y0 + 24), SEC, "bold", WHITE, max_w=(x1 - x0) - 320)
    example_badge(dr, log, x1 - 28, y0 + 18)
    px0, py0, px1, py1 = x0 + 48, y0 + 96, x1 - 380, y1 - 88
    closes = [p["close"] for p in series]
    lo = min([p["low"] for p in series] + [l[0] for l in levels])
    hi = max([p["high"] for p in series] + [l[0] for l in levels])
    pad = (hi - lo) * 0.08 or 1
    lo, hi = lo - pad, hi + pad
    yv = lambda v: py1 - (v - lo) / (hi - lo) * (py1 - py0)
    xv = lambda i: px0 + i / max(1, len(series) - 1) * (px1 - px0)
    # axis ticks: 4 round values
    step = 10 ** math.floor(math.log10((hi - lo) / 3))
    for mult in (1, 2, 5, 10):
        if (hi - lo) / (step * mult) <= 5:
            step *= mult
            break
    v = math.ceil(lo / step) * step
    while v < hi:
        y = yv(v)
        # Grid only. No price on the axis unless the beat says it.
        dr.line([(px0, y), (px1, y)], fill=(26, 50, 74), width=1)
        v += step
    # date labels at the ends
    one_line(dr, log, _date(series[0]["date"]), (px0, py1 + 16), SEC, "regular", DIM, anchor="la")
    one_line(dr, log, _date(series[-1]["date"]), (px1, py1 + 16), SEC, "regular", DIM, anchor="ra")
    # levels
    used: list[float] = []
    for value, label in levels:
        y = yv(value)
        for xx in range(int(px0), int(px1), 22):
            dr.line([(xx, y), (min(xx + 12, px1), y)], fill=CYAN, width=3)
        ly = y
        while any(abs(ly - u) < 48 for u in used):
            ly += 48
        used.append(ly)
        one_line(dr, log, label, (px1 + 16, ly), SEC, "bold", CYAN, anchor="lm", max_w=x1 - px1 - 20)
    n = max(2, int(len(series) * reveal))
    pts = [(xv(i), yv(c)) for i, c in enumerate(closes[:n])]
    dr.line(pts, fill=WHITE, width=4, joint="curve")
    for date, label in marks:
        idx = next((i for i, p in enumerate(series) if p["date"] == date), None)
        if idx is None or idx >= n:
            continue
        x, y = xv(idx), yv(closes[idx])
        dr.ellipse((x - 11, y - 11, x + 11, y + 11), fill=CYAN, outline=WHITE, width=3)
        ty = y - 52 if y - 52 > py0 else y + 24
        anchor = "ra" if x > (px0 + px1) / 2 else "la"
        tx = x - 16 if anchor == "ra" else x + 16
        one_line(dr, log, label, (tx, ty), 36, "bold", WHITE, anchor=anchor)


MONTHS = "January February March April May June July August September October November December".split()


def _date(iso: str) -> str:
    y, m, d = iso.split("-")
    return f"{int(d)} {MONTHS[int(m) - 1][:3]} {y}"
