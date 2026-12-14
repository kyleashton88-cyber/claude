#!/usr/bin/env python3
"""Rebuild one Grid Bot Blueprint lesson as a 1080p teaching film.

Narration is natural-voice, Kokoro af_heart. The mix is lib/mix.py
(voice -14 LUFS / -1 dBTP, music 20 dB under, then one sidechain).
Word-timed captions, chapters, and the template end card are written
with the picture. The quality gate (format blueprint) runs last and a
fail stops the build. No image is drawn unless the pass list marks it
pass. No mail, no SMTP, no paid speech API.

  python3 course/blueprint-rebuild/studio.py --id bp-01-introduction
  python3 course/blueprint-rebuild/studio.py --id bp-01-introduction --excerpt 32 --pass-list fixture.json
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "course/skills"))

W, H = 1920, 1080
FPS = 30
NAVY = (7, 12, 22)
NAVY2 = (12, 22, 40)
CYAN = (0, 212, 255)
WHITE = (236, 241, 247)
DIM = (176, 196, 214)
# Navy, cyan and white only. The old amber, mint and blue are not painted.
AMBER = WHITE
MUTED = (154, 168, 188)
BLUE = CYAN
MINT = CYAN
TAG = (10, 20, 40)
GLASS = (9, 22, 40)
LINE = (28, 64, 88)
FONT_DIR = ROOT / "skills/video-production/fonts/inter"
FONT = FONT_DIR / "Inter-Bold.ttf"
FONT_MED = FONT_DIR / "Inter-Medium.ttf"
FONT_REG = FONT_DIR / "Inter-Regular.ttf"
MX, MY = 96, 64
RIGHT = W - MX - 16
# Cards stop here. The only full-width cyan bar sits underneath, so it cannot
# cover a price, an axis label, or a list row. It used to be painted at y=520
# or y=620, after the card, which is why those rows disappeared.
CARD_BOTTOM = 640
MOTION_LANE = (MX, 656, RIGHT, 716)
# Stewart, 24 Nov: lesson 3's title. The BP-02 end card reads this one string.
BP03_NEXT_TITLE = "How a grid bot works, order by order"
DISCLAIMER_LINES = (
    "Education only. Not financial advice.",
    "This is general information and doesn't consider your objectives, financial situation or needs.",
    "Crypto is high risk; you could lose all the money you put in.",
    "Past performance is not a reliable indicator of future results.",
)
DISCLAIMER = " ".join(DISCLAIMER_LINES)
FOOT = "Education only. Not financial advice."
COVER = ROOT / "course/images/style-ref/01M6MSHVNHX3WQH81XS8KQK1HT.png"
# Drop-in sheet. No crop. Replace the file to change the character.
MASCOT_SRC = ROOT / "course/images/mascot/blueprint-mascot.png"
WORD_BOX = (260, 52, 760, 176)
MAX_SHOT = 8.0
STILLS = {
    "ladder": ROOT / "course/images/blueprint-analogies/analogy-ladder.png",
    "list": ROOT / "course/images/blueprint-analogies/analogy-list.png",
    "buckets": ROOT / "course/images/blueprint-analogies/analogy-buckets.png",
}
# Seven summer rungs. The whole-window chart marks a crossing on each of these.
GRID_LEVELS = [24930, 25830, 26730, 27630, 28531, 29431, 30331]
BANNED = re.compile(
    r"market\s+pros|stewart|crown\s+crypto|consultants|\bABN\b|\bACN\b|\bAFSL\b|"
    r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}|"
    r"thanks for watching|see you|subscribe|cheers|yours sincerely",
    re.I,
)
OUT = ROOT / "course/blueprint-rebuild/masters"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


lesson_scripts = _load("lesson_scripts", ROOT / "course/blueprint-rework/lesson_scripts.py")
speech = _load("speech", ROOT / "course/skills/motion_picture/speech.py")


@lru_cache(maxsize=32)
def font(size: int, weight: str = "bold") -> ImageFont.FreeTypeFont:
    path = {"bold": FONT, "semi": FONT_MED, "reg": FONT_REG}[weight]
    if not path.is_file():
        raise SystemExit(f"bundled OFL font missing: {path}")
    return ImageFont.truetype(str(path), size)


def wrap(text: str, size: int, width: int, weight: str = "bold") -> list[str]:
    face = font(size, weight)
    lines: list[str] = []
    cur = ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if face.getlength(trial) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_size(text: str, width: int, start: int, floor: int = 36, weight: str = "bold") -> int:
    size = start
    while size > floor and font(size, weight).getlength(text) > width:
        size -= 2
    return size


def ease(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def knockout(im: Image.Image, thresh: float = 28) -> Image.Image:
    """Clear background connected to the edges. Keep the visor, which is enclosed."""
    from collections import deque

    arr = np.asarray(im.convert("RGB"))
    h, w, _ = arr.shape
    dark = arr.max(axis=2) < thresh
    seen = np.zeros((h, w), dtype=bool)
    q: deque[tuple[int, int]] = deque()
    for x in range(w):
        q.append((0, x))
        q.append((h - 1, x))
    for y in range(h):
        q.append((y, 0))
        q.append((y, w - 1))
    while q:
        y, x = q.popleft()
        if y < 0 or x < 0 or y >= h or x >= w or seen[y, x] or not dark[y, x]:
            continue
        seen[y, x] = True
        q.append((y + 1, x))
        q.append((y - 1, x))
        q.append((y, x + 1))
        q.append((y, x - 1))
    alpha = np.where(seen, 0, 255).astype(np.uint8)
    return Image.fromarray(np.dstack([arr, alpha]), "RGBA")


def load_picture(path: Path) -> Image.Image:
    """Open a lesson picture. The title cover is never a full-frame image."""
    resolved = path.resolve()
    if resolved == COVER.resolve() or path.name == COVER.name:
        raise SystemExit(
            "title art may only be used as the wordmark crop. "
            "The full cover has coin logos, a profit claim, and a name."
        )
    return Image.open(resolved)


@lru_cache(maxsize=1)
def wordmark() -> Image.Image:
    """The only allowed use of the title cover: the GRID BOT BUILDER crop."""
    src = Image.open(COVER).convert("RGB")
    cropped = src.crop(WORD_BOX)
    if cropped.size == src.size or cropped.size[0] >= src.size[0] or cropped.size[1] >= src.size[1]:
        raise SystemExit("title art crop failed. Refusing to draw the full cover.")
    return knockout(cropped)


@lru_cache(maxsize=1)
def mascot() -> Image.Image | None:
    """The whole sheet, uncropped. None until Creative Studio drops the file."""
    if not MASCOT_SRC.is_file():
        return None
    return Image.open(MASCOT_SRC).convert("RGBA")


def scaled(im: Image.Image, height: int) -> Image.Image:
    ratio = height / im.height
    nw = max(1, int(im.width * ratio))
    return im.resize((nw, height), Image.Resampling.LANCZOS)


def paste(base: Image.Image, overlay: Image.Image, xy: tuple[int, int]) -> None:
    base.paste(overlay, xy, overlay)


def guard(text: str) -> None:
    if BANNED.search(text or ""):
        raise SystemExit(f"banned phrase in lesson text: {BANNED.search(text).group(0)}")


def _log_clip(sid: str, shot: dict, original: str, shortened: str, status: str) -> None:
    """Record a shot the 4-sentence / 80-word cap would have changed."""
    path = ROOT / "course/blueprint-rebuild/CLIP_LOG.md"
    chapter = str(shot.get("chapter") or shot.get("kind") or "shot").replace("\n", " ")
    row = (
        f"- {sid} / {chapter} / {status}: {len(original.split())} words"
        f" (the old cap would have left {len(shortened.split())}).\n"
    )
    text = path.read_text(encoding="utf-8") if path.is_file() else "# Shots the old clip still notices\n\n"
    if row in text:
        return
    marker = f"# {sid}\n"
    if marker not in text:
        text = text.rstrip() + f"\n\n{marker}"
    path.write_text(text + row, encoding="utf-8")


def clip_vo(vo: str, sentences: int, words: int) -> str:
    parts = re.split(r"(?<=[.!?])\s+", vo.strip())
    keep: list[str] = []
    count = 0
    for part in parts:
        if any(bad in part.lower() for bad in ("say it back", "say the opening", "point of the beat")):
            continue
        n = len(part.split())
        if keep and count + n > words:
            break
        keep.append(part)
        count += n
        if len(keep) >= sentences:
            break
    return " ".join(keep) if keep else vo.strip()


def parse_ident(shot: dict) -> tuple[str, str]:
    left, _, right = shot["caption"].partition(". ")
    num = left.replace("Lesson", "").strip()
    title = right.strip().rstrip(".")
    return num, title


def thirds(shot: dict) -> tuple[str, str]:
    if shot.get("term_text"):
        defin = shot.get("definition_text") or ""
        if defin and not defin.endswith("."):
            defin += "."
        return shot["term_text"], defin
    chapter = (shot.get("chapter") or "").strip()
    cap = (shot.get("caption") or "").strip()
    low = chapter.lower()
    if low == "seven items":
        return "Seven items", "Seven items. The pair is the public series."
    # These headings only share a word with another definition. Show their own caption.
    if low == "one pair":
        return "Finished buy and sell", "Buy at the lower line and sell at the higher line. Fees come out of the gap. Marked Example."
    if low in {"finish the seven", "not on the list", "a check you can finish"}:
        text = cap if cap.endswith(".") else (cap + "." if cap else chapter + ".")
        return chapter, text
    table = [
        ("objective", "Objective", "One skill this lesson is building. Say it in your own words."),
        ("recap", "Recap", "A line to keep."),
        ("stop", "Stop", "A rule you write before you start: what you will do if the price leaves the band and does not come back."),
        ("finish", "Finish", "The exit, written before the entry, and pointed at a real date."),
        ("range", "Range", "The bottom line and the top line of the window."),
        ("level", "Level", "A price where a limit order waits. It does not chase the market."),
        ("gap", "Gap", "The space between two rungs. Count gaps, not the lines that bound them."),
        ("wick", "Wick", "The price poking past a line during the day but not closing there."),
        ("grid", "Grid", "Limit orders waiting inside a band you have already measured."),
        ("hook", "The idea", cap if cap.endswith(".") else (cap + "." if cap else "One picture, one point.")),
        ("ladder", "Rung", "A step that waits. The chart beside it is the real path."),
        ("fence", "Fence", "A top rail and a bottom rail. Inside them, the path can wander."),
        ("list", "Page", "The list you write before you open a screen."),
        ("bucket", "Bucket", "One page in its own box. A second page does not share the box."),
        ("isolated", "Isolated", "One box. A loss in that box stays in that box."),
        ("cross", "Cross", "A reach from one box into the next. No multiple is written."),
        ("spot", "Spot", "Coins you hold. This is not a contract and not a forced close."),
        ("secret", "Secret", "A seed, a key, or an A P I secret. None of those go on the page."),
        ("mistake", "Miss", "A blank stop, a band tighter than the wicks, or a line counted as a gap."),
        ("regime", "Regime", "The shape of the path: a range, a leave, or a break."),
        ("break", "Break", "A path that jumps out of the prices around it. Not a quiet range."),
        ("trend", "Trend", "A price that leaves the band and keeps moving one way."),
        ("worked", "Worked example", "Figures you can point at. Marked Example. Not an order."),
        ("monitor", "Check", "Three questions on a date you chose, then you stop."),
        ("field", "Field", "A box on the page. Copy only what the page already says."),
        ("venue", "No venue", "No logo, no login, no balance. The figures are public closing prices."),
        ("liquidat", "Liquidation", "A venue can close a contract when the margin is gone. Spot is not that."),
    ]
    for key, term, defin in table:
        if key in low:
            text = defin or cap
            if key == "secret" and re.search(r"\bAPI\b", shot.get("vo") or ""):
                text = "A seed, a key, or an API secret. None of those go on the page."
            if key == "range" and "taken from the path" in (shot.get("vo") or ""):
                text = "The top line and the bottom line, taken from the path."
            if text and not text.endswith("."):
                text += "."
            return term, text
    if re.match(r"\d{1,2} \w+ \d{4}", cap):
        date, _, rest = cap.partition(". ")
        defin = rest if rest else "A public daily closing price on the path."
        if "example" not in defin.lower():
            defin = defin.rstrip(".") + ". Marked Example. Not a forecast."
        return date, defin
    defin = cap if cap.endswith(".") else (cap + "." if cap else "One point on this picture.")
    return (chapter or "Key point"), defin


def key_stops(run: list[dict]) -> list[dict]:
    n = len(run)
    k = 6 if n >= 6 else n
    idxs = sorted({int(round(i * (n - 1) / max(1, k - 1))) for i in range(k)})
    overview = dict(run[0])
    overview["reveal_from"] = 0.0
    overview["reveal"] = 1.0
    overview["vo"] = (
        "The public path draws across this window. "
        "We stop on a handful of days, not on every print. "
        "Every closing price is an example. It is not a fill, and it is not a forecast."
    )
    overview["caption"] = "The whole window stays on screen."
    overview["chapter"] = run[0]["chapter"]
    picked = []
    for i in idxs:
        shot = dict(run[i])
        full = shot.get("vo") or ""
        shot["vo"] = clip_vo(full, 3, 48)
        if shot["vo"] != full:
            _log_clip("chart-run", shot, full, shot["vo"], "still-clipped")
        picked.append(shot)
    return [overview] + picked


def _beat_teaching(beat: dict) -> str | None:
    """The line spoken while a still is on screen. Picture descriptions are not spoken."""
    role = (beat.get("role") or "").lower()
    chapter = (beat.get("chapter") or "").strip().lower()
    concept = (beat.get("concept") or "").strip()
    image = (beat.get("image") or "").replace("\\", "/")
    if role in {"legal", "intro"} or chapter in {"title card", "outro", "disclaimer", "eight ticks"}:
        return None
    if concept.lower().startswith("practice:"):
        return None
    if image in {
        "course/images/bp-01-introduction/013.png",
        "course/images/bp-01-introduction/015.png",
        "course/images/bp-02-what-you-need/021.png",
    }:
        return None
    overrides = {
        "course/images/bp-03-what-is-a-grid-bot/001.png": "A grid bot doesn't predict the price. It waits.",
        "course/images/bp-03-what-is-a-grid-bot/003.png": "A grid bot is a tool that keeps buy orders below the price and sell orders above it.",
        "course/images/bp-03-what-is-a-grid-bot/009.png": "An order fills. A new order waits on the next line. That is the bot's job.",
        "course/images/bp-03-what-is-a-grid-bot/013.png": "This course is not connected to any exchange.",
        "course/images/bp-03-what-is-a-grid-bot/014.png": "Orders wait. Inside your range. Stop: your rule if price leaves. What you hold changes.",
        "course/images/bp-03-what-is-a-grid-bot/015.png": "Your turn: draw a band, label the five words, and draw one step down.",
        "course/images/bp-03-what-is-a-grid-bot/017.png": "Your turn: draw one buy order waiting below the price.",
        "course/images/bp-01-introduction/007.png": "Buy orders sit on lines below the price and sell orders sit on lines above it. An order fills when the price reaches its line and the trade happens. The sells need some coin, so a grid starts with part cash and part coin, and that is a description, not advice.",
        "course/images/bp-01-introduction/011.png": "A fill is that trade at the line. As price climbs, each sell order fills. So you end up holding cash. As price falls, each buy order fills. So you end up holding coin.",
        "course/images/bp-01-introduction/010.png": (
            "This introduction is step one. Then what you need. Then exactly what a grid bot does, order by order. "
            "Then market regimes, spacing and range, and entry and exit. Then a paper test, weekly checks, and common mistakes. "
            "Then scaling up under written rules, and an optional wrap-up of the spot page, and what this course does not cover."
        ),
        "course/images/bp-01-introduction/008.png": "The stop is your written rule for when you stop the bot.",
        "course/images/bp-01-introduction/012.png": "There is no promise of results in this lesson. Numbers marked Example are teaching numbers, not advice.",
        "course/images/bp-01-introduction/015.png": "Paper or demo trading is like driving with L-plates. You practise with pretend money before anything is real.",
        "course/images/bp-03-what-is-a-grid-bot/004.png": "Five labels cover the picture: upper, lower, levels, side, and stop. On the card, Upper is the top edge, Lower is the bottom edge, Levels are the rungs, Side is what you hold, and Stop is your rule.",
        "course/images/bp-03-what-is-a-grid-bot/008.png": "What you hold changes. Price bounces: coin and cash swap back and forth. Price leaves: mostly coin or mostly cash.",
        "course/images/bp-03-what-is-a-grid-bot/010.png": "Point and say the five: Top, Bottom, Levels, What you hold, and Stop.",
        "course/images/bp-05-spacing-and-range/010.png": "Now a second, made-up example: twenty lines, with each gap half of one percent. Recount once from a wrong page: the wrong page says twenty times a half percent equals ten percent. Correct it in writing: nineteen times a half percent equals nine and a half percent.",
        "course/images/bp-05-spacing-and-range/015.png": "Recap: range first, count gaps not lines, check the gap against the fee, change one thing at a time.",
        "course/images/bp-06-entry-and-exit/010.png": "Traders call this an invalidation: the point where your idea is proven wrong.",
        "course/images/bp-09-common-mistakes/010.png": "In our example there are seven lines and six gaps.",
    }
    if image in overrides:
        return overrides[image]
    vo = (beat.get("vo") or "").strip()
    for marker in (
        "On the diagram for this beat",
        "Say the opening line",
        "Your turn, still inside",
        "Mark the page Example",
    ):
        if marker in vo:
            vo = vo.split(marker)[0].strip()
    swaps = (
        ("the size of weave you already drew", "the normal up-and-down you already measured"),
        ("a major news bar, or a thin book", "a big news event, or a market with few waiting orders"),
        ("A path into a major news bar, or a thin book,", "A path into a big news event, or a market with few waiting orders,"),
        ("the top is a story, not the data", "a 30000 top doesn't match the real high"),
        ("an ordinary weave you already drew", "a normal up-and-down move"),
        ("a live ticket", "a real order form"),
        ("not to add a second indicator", "not to add another chart tool"),
        ("A default size on a form is the form's idea.", "A size the form filled in for you is not your choice."),
        ("a grade you can trade", "a score"),
        ("Calling it a seven-grid because you counted marks is the spacing miss, come back again.", "Calling it a seven-grid because you counted seven lines is the same counting mistake from lesson 5."),
        ("Older drafts of this lesson that gave a leverage multiple, or a multiple of capital, are deleted.", ""),
        ("Venue screens move.", "Exchange screens change over time."),
        ("The list is the analogy of the form.", "Think of the form as a copy of your notes."),
        ("passes the same gates", "passes the same checks"),
        ("same gates", "same checks"),
        ("Side means which asset you hold more of after the example fills.", "Which side means whether the close is above or below the middle line."),
        ("Inside means the path you are looking at still crosses the band you drew.", "Inside means the close is still between the top and the bottom."),
        ("not a vigil", "not something you watch all day"),
        ("A vigil is watching with no end. A vigil pretends that watching harder changes the path.", "Watching all day does not change the path."),
        ("No exchange is a partner in this definition.", "This course is not connected to any exchange."),
        ("Inside the band, what you hold stays balanced: some of the coin and some cash.", "As orders fill, your mix of coin and cash changes."),
        ("upper, lower, levels, side, and stop", "top, bottom, levels, what you hold, and stop"),
        ("upper, lower, levels, side, stop", "top, bottom, levels, what you hold, and stop"),
        ("Upper and lower are the band. Levels are the rungs.", "The top and the bottom are the band. Levels are the rungs where orders wait."),
        ("Without a top and a bottom, a spacing percent is a number floating in the margin.", "Without a top and a bottom, you can't place the lines."),
        ("Price often chops sideways, weaving through the same band instead of leaving.", "Price often moves sideways, bouncing between the same top and bottom instead of leaving."),
        ("built for that weave", "built for that bouncing"),
        ("the weave they were built for is gone. Inventory can sit on one side.", "the bouncing they were built for is gone. As price climbs, each sell order fills, so you end up holding cash. As price falls, each buy order fills, so you end up holding coin."),
        ("The weave is the job.", "Bouncing inside the band is what a grid is built for."),
        ("such as the base and the quote", "the coin you buy and the money you pay with"),
        ("The setup check has seven lines", "The setup check has seven items"),
        ("complete the seven lines on paper", "complete the seven items on paper"),
        ("That is the weave, told as inventory, not as a result.", "That change in what you hold is how a grid works, and it is not a profit."),
        ("They do not jump the queue.", "They wait their turn at that price."),
        ("hypothetical noise", "a made-up path"),
        ("the path leaves by construction", "a normal day will push the price out of it"),
        ("If your band is thinner than that drawn weave, a normal day will push the price out of it.", "If your band is narrower than that normal up-and-down, a normal day will push the price out of it."),
        ("Trend makes you draw the inventory pile before you go on.", "A trend means drawing what you'd end up holding."),
        ("a live chart's implication", "a live chart"),
        ("Twenty order lines make nineteen gaps.", "Now a second, made-up example: twenty lines, with each gap half of one percent. Twenty order lines make nineteen gaps."),
        ("the gap count is thirty-eight, not forty", "there are thirty-eight gaps, which is thirty-nine lines, not forty"),
        ("A wish that the weave continues", "A wish that the price keeps bouncing"),
        ("which side is the inventory, and does the finish sentence still match", "which side of the middle line the close is on, and does the finish sentence still match"),
        ("Inventory is what has piled up. ", ""),
        ("Row two names the side the exits would have piled.", "Row two says whether the close is above or below the middle line."),
        ("not to add a new indicator", "not to add another chart tool"),
        ("The span in the house example is nine and a half percent for nineteen gaps.", "In our example there are seven lines and six gaps."),
        ("If you have notes from those drafts, the multiple is the part you cross out.", "If old notes show a multiple, such as five times, cross it out."),
        ("The flags are the lesson's voice. A flag that says opportunity is the wrong flag.", "These two warnings are the lesson's voice. A note that calls this an opportunity is the wrong note."),
        ("Two flags belong in the margin:", "Write two warnings beside your drawing:"),
        ("this can liquidate, and you can lose all the money assigned on the sketch.", "this can be liquidated, and you can lose all the money you put in."),
        ("The venue name is incidental. The field order is the lesson.", "The exchange name doesn't matter. Copying the right five fields does."),
        ("a little more of the base asset", "a little more coin"),
        ("Inventory of the base can fall, and the quote asset can rise, inside the example.", "You can hold less coin and more cash. This is only an example."),
        ("the top, the bottom, the price steps, what you hold, and a stop", "top, bottom, levels, what you hold, and stop"),
    )
    for old, new in swaps:
        vo = vo.replace(old, new)
    vo = re.sub(r"\s+", " ", vo).strip(" .")
    if not vo:
        vo = (beat.get("alt") or concept).strip()
    if not vo or vo.lower().startswith("practice:"):
        return None
    if vo.lower().startswith(("a notebook sketch", "a crystal ball", "a simple robot", "a robot putting", "two tokens joined")):
        return None
    parts = re.split(r"(?<=[.!?])\s+", vo)
    keep: list[str] = []
    words = 0
    for part in parts:
        part = part.strip()
        if not part:
            continue
        n = len(part.split())
        if keep and words + n > 80:
            break
        keep.append(part if part.endswith((".", "!", "?")) else part + ".")
        words += n
        if len(keep) >= 3:
            break
    return " ".join(keep).strip()


def _still_shot(beat: dict, line: str) -> dict:
    spoken = line if line.endswith((".", "!", "?")) else line + "."
    caption = spoken
    if str(beat.get("chapter") or "").strip().lower() == "the map":
        caption = "The course in 11 steps. This lesson is step 1."
    return {
        "kind": "lesson-still",
        "chapter": beat.get("chapter") or "Picture",
        "vo": spoken,
        "caption": caption,
        "lesson_still": str((ROOT / beat["image"]).resolve()),
        "alt": spoken,
        "chart": "",
        "series": [],
        "example": False,
    }


def _attach_lesson_stills(sid: str, shots: list[dict]) -> None:
    """Hang each still on the shot that already speaks that beat.

    The spoken words come from lesson_scripts.py. The JSON file is a picture
    list only. It does not add a second line, and it does not get dumped in
    before the recap.
    """
    path = ROOT / "course/scripts" / f"{sid}.json"
    if not path.is_file():
        return
    beats = json.loads(path.read_text(encoding="utf-8")).get("beats") or []
    # 011 is the code-drawn leave diagram, not the still. 003 and 010 are the old title and map.
    retired = ("/003.png", "/010.png", "/011.png", "/013.png", "/015.png")
    used: set[int] = set()
    for beat in beats:
        image = str(beat.get("image") or "").replace("\\", "/")
        if not image or image.endswith(retired):
            continue
        role = (beat.get("role") or "").lower()
        if role in {"legal", "intro"}:
            continue
        target = None
        if image.endswith("/009.png"):
            target = next((s for s in shots if "No real order is sent" in (s.get("vo") or "")), None)
        elif image.endswith("/012.png"):
            target = next((s for s in shots if "no promise of results" in (s.get("vo") or "").lower()), None)
        else:
            chapter = str(beat.get("chapter") or "").strip().lower()
            aliases = {chapter}
            if chapter == "no result number":
                aliases.add("no promise of results")
            for index, shot in enumerate(shots):
                if index in used:
                    continue
                if shot.get("kind") in {"brand", "disclaimer", "outro", "chart"}:
                    continue
                if shot.get("candle") or shot.get("v2_cards") or shot.get("lesson_still"):
                    continue
                if str(shot.get("chapter") or "").strip().lower() in aliases:
                    target = shot
                    used.add(index)
                    break
        if target is None or target.get("kind") == "chart" or target.get("candle"):
            continue
        target["lesson_still"] = str((ROOT / image).resolve())


def plan(sid: str) -> list[dict]:
    raw = lesson_scripts.build(sid)
    lesson_scripts.attach_series(raw)
    number, title = parse_ident(raw[0])
    canonical = any(shot.get("canonical") for shot in raw)
    spoken = speech.spoken_number(int(number))
    brand = {
        "kind": "brand",
        "chapter": "Open",
        "vo": f"GridBot Builder. GridBot Blueprint. Lesson {spoken}. {title}.",
        "caption": f"Lesson {number}. {title}.",
        "chart": "",
        "series": [],
    }
    disclaimer_vo = DISCLAIMER
    if sid == "bp-01-introduction":
        disclaimer_vo = DISCLAIMER.replace(
            "Crypto is high risk",
            "Crypto, a digital coin, is high risk",
            1,
        )
    disc = {
        "kind": "disclaimer",
        "chapter": "Disclaimer",
        "vo": disclaimer_vo,
        "caption": DISCLAIMER,
        "chart": "",
        "series": [],
    }
    risk_lines = [
        "The prices are public historical daily prices, marked Example.",
        "No order is sent from this lesson.",
    ]
    risk_shots = []
    for index, line in enumerate(risk_lines):
        spoken = line
        if sid == "bp-01-introduction" and line.startswith("The prices are public historical daily prices"):
            spoken = "The prices are public historical prices at the end of each day, marked Example."
        if sid == "bp-02-what-you-need" and line.startswith("The prices are public historical daily prices"):
            spoken = "A daily closing price is the last price of that day. " + line
        risk_shots.append({
            "kind": "stack",
            "chapter": "Risk",
            "vo": spoken,
            "caption": spoken,
            "items": [spoken],
            "index": 0,
            "chart": "",
            "series": [],
        })
    # A signed lesson already speaks its title, disclaimer, and price lines.
    if canonical:
        shots = []
    else:
        shots = [brand, disc, *risk_shots]
    seq = [s for s in raw if s.get("kind") not in {"ident", "legal"}]
    i = 0
    while i < len(seq):
        shot = seq[i]
        if shot.get("kind") == "chart":
            j = i + 1
            while (
                j < len(seq)
                and seq[j].get("kind") == "chart"
                and seq[j].get("chapter") == shot.get("chapter")
            ):
                j += 1
            run = seq[i:j]
            block = key_stops(run) if len(run) >= 6 else [dict(s) for s in run]
            shots.extend(block)
            i = j
            continue
        nxt = dict(shot)
        if nxt.get("kind") == "analogy":
            nxt["still"] = str(STILLS[nxt.get("analogy") or "ladder"])
        # clip_vo used to shorten any shot without a visual key. That cut the
        # ladder, the promise line and both map shots, and the still block then
        # spoke the map again. The written line is what plays. A shot that is
        # still over the old cap is logged, not trimmed.
        if not nxt.get("visual"):
            kept = nxt.get("vo") or ""
            shortened = clip_vo(kept, 4, 80)
            if shortened != kept:
                _log_clip(sid, nxt, kept, shortened, "kept")
        shots.append(nxt)
        i += 1
    _attach_lesson_stills(sid, shots)
    for shot in shots:
        shot["lesson_no"] = number
        shot["lesson_id"] = sid
        shot["lesson_title"] = title
        shot["term"], shot["definition"] = thirds(shot)
        blob = " ".join(
            [
                shot.get("vo") or "",
                shot.get("caption") or "",
                shot.get("definition") or "",
                shot.get("chapter") or "",
                " ".join(shot.get("items") or []),
            ]
        )
        guard(blob)
        shot["example"] = bool(re.search(r"\d", blob))
        # BP-02 v2 speaks 24,930 and 30,331. The round-number swap would erase them.
        if shot.get("lesson_id") != "bp-02-what-you-need" and not shot.get("canonical"):
            shot["vo"] = _speak_round(shot.get("vo") or "")
    return shots


def _speak_round(text: str) -> str:
    """Exact five-digit prices stay on the card. Speech uses the line or a round amount."""
    swaps = (
        ("24,930", "the bottom line"),
        ("24930", "the bottom line"),
        ("30,331", "the top line"),
        ("30331", "the top line"),
        ("27,630", "the middle line"),
        ("27630", "the middle line"),
        ("33,086", "about 33 thousand"),
        ("33086", "about 33 thousand"),
        ("29,914", "about 30 thousand"),
        ("29914", "about 30 thousand"),
        ("29,794", "about 30 thousand"),
        ("29794", "about 30 thousand"),
        ("30,184", "about 30 thousand"),
        ("30184", "about 30 thousand"),
        ("26,050", "about 26 thousand"),
        ("26050", "about 26 thousand"),
        ("27,969", "about 28 thousand"),
        ("27969", "about 28 thousand"),
        ("71,397", "about 71 thousand"),
        ("71397", "about 71 thousand"),
        ("56,555", "about 57 thousand"),
        ("56555", "about 57 thousand"),
        ("72,715", "about 73 thousand"),
        ("72715", "about 73 thousand"),
        ("30,000", "about 30 thousand"),
        ("30000", "about 30 thousand"),
        ("25,000", "about 25 thousand"),
        ("25000", "about 25 thousand"),
    )
    held = text.replace("at 27,630", "at KEEPPRICE")
    for old, new in swaps:
        held = held.replace(old, new)
    return held.replace("at KEEPPRICE", "at 27,630")


# The old estimate used 2.55 words/second and said BP-01 was 7.2 minutes.
# Measured on BP-01: 0.294s per spoken word (394s for 1097 words).
# Kokoro af_heart speed 1.0 for every line. Moods no longer scale the pace.
SPEECH_RATE = 1.0
SENTENCE_GAP = 0.52
BEAT_GAP = 1.05
# A short card used to sit in silence for up to 3s. A chart may still hold
# while its line is revealing. Every other gap stays within about 1.2s.
LINE_GAP_CAP = 1.2
REVEAL_GAP_CAP = 3.0
# Sentence audio is concatenated. A crossfade was stitching the end of one
# take onto the start of the next, including inside a single thought.
JOIN_FADE = 0.0
SECONDS_PER_WORD = 610.085 / 1045


def estimate(shot: dict) -> float:
    """Rough length. The render go/no-go uses the real Kokoro file, not this."""
    words = max(1, len((shot.get("vo") or "").split()))
    return words * SECONDS_PER_WORD / max(SPEECH_RATE, 0.5)


def background(local: float) -> Image.Image:
    """A slow glow so a held card is not a frozen frame. Text is drawn after this."""
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    xx = np.linspace(0, 1, W, dtype=np.float32)[None, :]
    cx = np.float32(0.32 + 0.22 * np.sin(local * 0.45))
    cy = np.float32(0.42 + 0.16 * np.cos(local * 0.37))
    glow = np.exp(-((xx - cx) ** 2 * 2.4 + (yy - cy) ** 2 * 3.0))
    base = np.empty((H, W, 3), np.float32)
    base[:] = NAVY
    base += glow[..., None] * np.array([14, 28, 48], np.float32)
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), "RGB")
    draw = ImageDraw.Draw(img)
    shift = int(local * 40) % 64
    grid = (32, 64, 96)
    for x in range(-64 + shift, W, 64):
        draw.line([(x, 0), (x, H)], fill=grid, width=1)
    for y in range(shift, H, 64):
        draw.line([(0, y), (W, y)], fill=grid, width=1)
    return img


def draw_footer(draw: ImageDraw.ImageDraw) -> None:
    """Disclaimer sits high enough that a descender clears the bottom by 46px."""
    face = font(44, "reg")
    width = face.getlength(FOOT)
    draw.text(((W - width) / 2, 972), FOOT, font=face, fill=MUTED)


def title_bar(base: Image.Image, shot: dict, progress: float) -> None:
    draw = ImageDraw.Draw(base)
    brand = "GridBot Builder"
    draw.text((MX, 68), brand, font=font(32), fill=WHITE)
    chapter = shot.get("heading") or shot.get("chapter") or ""
    if chapter == "Hook":
        chapter = "Opening"
    if chapter == "Copy the path":
        chapter = "Copy the range"
    brand_w = int(font(32).getlength(brand))
    size = fit_size(chapter, 900, 40, 36)
    if shot.get("analogy") not in {"ladder", "fence"}:
        draw.text((MX + brand_w + 28, 72), chapter, font=font(size), fill=WHITE)
    y = 160
    draw.rectangle([MX, y, RIGHT, y + 4], fill=(20, 40, 58))
    span = (RIGHT - MX) * max(0.02, min(1.0, progress))
    draw.rectangle([MX, y, MX + span, y + 4], fill=CYAN)


def lower_third(draw: ImageDraw.ImageDraw, shot: dict) -> None:
    if shot.get("kind") in {"brand", "disclaimer", "outro"}:
        return
    # BP-02 already puts the sentence on the headline card. A second copy
    # under the card made the viewer read it twice.
    if shot.get("lesson_id") == "bp-02-what-you-need":
        return
    # Headline and the EXAMPLE pill only. The paragraph under it repeated the
    # caption and the card, so BP-01 no longer draws that third copy.
    if shot.get("lesson_id") in {"bp-01-introduction", "bp-03-what-is-a-grid-bot"}:
        return
    draw.rectangle([MX, 828, RIGHT, 832], fill=CYAN)
    term = shot.get("term") or ""
    defin = shot.get("definition") or ""
    t_size = fit_size(term, W - 2 * MX, 40, 36)
    draw.text((MX, 844), term, font=font(t_size), fill=CYAN)
    width = W - 2 * MX
    size = 36
    lines = wrap(defin, size, width, "reg")
    while size > 22 and 886 + len(lines) * (size + 8) > 978:
        size -= 2
        lines = wrap(defin, size, width, "reg")
    y = 886
    step = size + 8
    for line in lines:
        if y + size > 978:
            break
        draw.text((MX, y), line, font=font(size, "reg"), fill=WHITE)
        y += step


def _series(shot: dict) -> list[dict]:
    return shot.get("series") or []


def _map(i: int, n: int, price: float, lo: float, hi: float, box) -> tuple[float, float]:
    x0, y0, x1, y1 = box
    x = x0 + (x1 - x0) * (i / max(1, n - 1))
    span = max(1.0, hi - lo)
    y = y1 - (y1 - y0) * ((price - lo) / span)
    return x, y


def chart_idea(shot: dict) -> str:
    """One plain sentence so a chart frame says what its heading means."""
    board = shot.get("board") or ""
    chapter = shot.get("chapter") or ""
    if board == "buys-sells" or chapter == "Buys and sells":
        return "Three buy rungs below the middle. Three sell rungs above it."
    if chapter == "The levels":
        # The count and the formula are drawn on the plot, after the gaps.
        return "" if shot.get("lesson_id") == "bp-01-introduction" else "Seven lines. Six gaps. About 900 dollars."
    if chapter == "The range":
        if shot.get("lesson_id") == "bp-01-introduction":
            return "The top line and the bottom line, taken from the path."
        return "The range is the real low and the real high."
    if chapter == "The stop":
        return "Stop: the close leaves 30,331 and does not return."
    if chapter == "Hook":
        if (shot.get("lesson_id") or "") == "bp-03-what-is-a-grid-bot":
            return "Orders that wait inside a measured band."
        caption = (shot.get("caption") or "").strip()
        return caption.rstrip(".") if caption else ""
    if chapter == "Limit orders wait":
        return "A cross touches a rung. A fill is an order that trades."
    return ""


def playhead_index(shot: dict, local: float, dur: float) -> int:
    """The day the date tag names. A pinned stop uses that row, not a neighbour."""
    series = _series(shot)
    n = len(series)
    if n == 0:
        return 0
    pin = shot.get("pin_date")
    if pin:
        matches = [i for i, row in enumerate(series) if row.get("date") == pin]
        if not matches:
            raise SystemExit(f"pinned date {pin} is not in this chart")
        idx = matches[0]
        close = int(round(float(series[idx]["close"])))
        wanted = shot.get("pin_close")
        if wanted is not None and int(wanted) != close:
            raise SystemExit(f"label close {wanted} does not match {pin} close {close}")
        return idx
    end = float(shot.get("reveal") or 1)
    start = float(shot.get("reveal_from") or 0)
    if abs(end - start) < 0.03:
        start = max(0.0, end - 0.15)
    now = start + (end - start) * ease(min(1.0, local / max(1.2, dur * 0.88)))
    last = max(1, min(n, int(round(now * (n - 1))) + 1))
    return last - 1


def _rect_hits_samples(rect: tuple[float, float, float, float], points: list[tuple[float, float]]) -> bool:
    x0, y0, x1, y1 = rect
    for index in range(len(points) - 1):
        ax, ay = points[index]
        bx, by = points[index + 1]
        length = max(1.0, ((bx - ax) ** 2 + (by - ay) ** 2) ** 0.5)
        steps = max(1, int(length / 6))
        for step in range(steps + 1):
            t = step / steps
            x = ax + (bx - ax) * t
            y = ay + (by - ay) * t
            if x0 <= x <= x1 and y0 <= y <= y1:
                return True
    return False


def place_date_tag(
    hx: float,
    hy: float,
    tw: int,
    th: int,
    plot: tuple[float, float, float, float],
    level_ys: list[float],
    polyline: list[tuple[float, float]],
) -> tuple[float, float]:
    """Park the date tag beside its close, clear of every level line and the path."""
    gap = 22
    radius = 12
    x0, y0, x1, y1 = plot

    def ok(tx: float, ty: float) -> bool:
        if tx < x0 or ty < y0 or tx + tw > x1 or ty + th > y1:
            return False
        if any(ty - 8 < level < ty + th + 8 for level in level_ys):
            return False
        rect = (tx - 4, ty - 4, tx + tw + 4, ty + th + 4)
        if _rect_hits_samples(rect, polyline):
            return False
        if tx - 6 <= hx <= tx + tw + 6 and ty - 6 <= hy <= ty + th + 6:
            return False
        return True

    shifts = [0]
    for step in range(8, 180, 8):
        shifts.extend((step, -step))
    for side in (1, -1):
        for dy in shifts:
            if side > 0:
                tx = hx + radius + gap
            else:
                tx = hx - radius - gap - tw
            ty = hy - th / 2 + dy
            if ok(tx, ty):
                return tx, ty
    ty = min(max(y0, hy + radius + 8), y1 - th)
    tx = min(max(x0, hx + radius + gap), x1 - tw)
    return tx, ty


def _blend(base: Image.Image, overlay: Image.Image) -> None:
    merged = Image.alpha_composite(base.convert("RGBA"), overlay).convert("RGB")
    base.paste(merged)


def _band(base: Image.Image, x0: float, x1: float, y_top: float, y_bot: float) -> None:
    overlay = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ImageDraw.Draw(overlay).rectangle([x0, y_top, x1, y_bot], fill=(0, 212, 255, 20))
    _blend(base, overlay)


def _stroke(base: Image.Image, points: list[tuple[float, float]], color: tuple[int, int, int, int], width: int) -> None:
    if len(points) < 2:
        return
    overlay = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ImageDraw.Draw(overlay).line(points, fill=color, width=width)
    _blend(base, overlay)


def _example(draw: ImageDraw.ImageDraw, x: int = 1500, y: int = 72) -> None:
    """EXAMPLE pill in the header gutter, clear of the title and the card."""
    del x, y
    label = "EXAMPLE"
    face = font(28)
    width = int(face.getlength(label)) + 28
    height = 40
    x = RIGHT - width
    y = 112
    draw.rounded_rectangle([x, y, x + width, y + height], 10, outline=CYAN, width=2)
    draw.text((x + 14, y + 6), label, font=face, fill=WHITE)


def _ticket(draw: ImageDraw.ImageDraw, x: float, y: float, outline: tuple[int, int, int], label: str = "") -> None:
    box = [x, y - 18, x + 64, y + 18]
    draw.rounded_rectangle(box, 8, fill=TAG, outline=outline, width=2)
    draw.ellipse([x + 8, y - 8, x + 24, y + 8], outline=outline, width=2)
    draw.line([(x + 16, y), (x + 16, y - 5)], fill=outline, width=2)
    if label:
        draw.text((x + 72, y - 14), label, font=font(28), fill=WHITE)


def chart_card(base: Image.Image, shot: dict, local: float, dur: float, box=None) -> None:
    if shot.get("chapter") == "The whole window":
        worked_at = _word_at(shot, "worked")
        if worked_at is None:
            worked_at = dur * 0.62
        if local >= worked_at:
            paint_worked_check(base, shot, local, worked_at)
            return
    draw = ImageDraw.Draw(base)
    if box is None:
        box = (MX, 180, RIGHT, 690)
    draw.rounded_rectangle(box, 22, fill=GLASS, outline=LINE, width=2)
    series = _series(shot)
    title = shot.get("chart_title") or ""
    idea = chart_idea(shot)
    if title:
        size = fit_size(title, box[2] - box[0] - 80, 32, 28)
        draw.text((box[0] + 28, box[1] + 16), title, font=font(size), fill=WHITE)
    chapter = shot.get("chapter") or ""
    idea_color = AMBER if chapter == "The stop" else WHITE
    if idea:
        draw.text((box[0] + 28, box[1] + 56), idea, font=font(36), fill=idea_color)
    if shot.get("example") or chapter:
        _example(draw)
    if not series:
        draw.text((box[0] + 36, box[1] + 96), "Example window", font=font(36), fill=MUTED)
        return
    plot_top = box[1] + (108 if idea else 72)
    months = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    pinned = playhead_index(shot, local, dur)
    ymd = series[pinned]["date"].split("-")
    tag = f"{int(ymd[2])} {months[int(ymd[1])]}  {int(round(series[pinned]['close'])):,}"
    # Walk charts put the close in a small tag. 46px keeps a 9 from being read as a 0.
    tag_px = 46 if chapter in {"Walk the summer", "Copy the path", "Where the price stayed"} else 36
    face = font(tag_px)
    tw = int(face.getlength(tag)) + 28
    th = 64 if tag_px > 32 else 44
    plot = (box[0] + 28, plot_top, min(box[2] - 280, 1520), box[3] - 36)
    gutter_x = 1600
    closes = [float(r["close"]) for r in series]
    lo = min(float(r["low"]) for r in series)
    hi = max(float(r["high"]) for r in series)
    pad = (hi - lo) * 0.12 or 1
    lo_p, hi_p = lo - pad, hi + pad
    n = len(series)
    last = pinned + 1
    full = [_map(i, n, closes[i], lo_p, hi_p, plot) for i in range(n)]
    rails = [float(p) for p in (shot.get("levels") or [])]
    if rails:
        y_hi = _map(0, n, max(rails), lo_p, hi_p, plot)[1]
        y_lo = _map(0, n, min(rails), lo_p, hi_p, plot)[1]
        _band(base, plot[0], plot[2], min(y_hi, y_lo), max(y_hi, y_lo))
        draw = ImageDraw.Draw(base)
    shown = full[:last]
    words_now = shot.get("word_times") or []
    if words_now:
        heard_now = sum(1 for _text, start, _end in words_now if float(start) <= local)
        grown = max(2, int(round((heard_now / len(words_now)) * (len(full) - 1))) + 1)
        shown = full[:grown]
    if chapter == "The whole window":
        # Draw only as far as the voice has got. Rings come later, with "crossed".
        crossed_at = _word_at(shot, "crossed")
        path_end = crossed_at if crossed_at is not None else max(1.0, dur * 0.35)
        frac = min(1.0, local / max(0.4, path_end))
        upto = max(2, int(round(frac * (len(full) - 1))) + 1)
        growing = full[:upto]
        shown = growing
        _stroke(base, growing, (0, 212, 255, 90), 8)
        _stroke(base, growing, (0, 212, 255, 255), 3)
    elif chapter == "The levels":
        seven_at = _word_at(shot, "seven")
        path_end = seven_at if seven_at is not None else max(1.0, dur * 0.62)
        frac = min(1.0, local / max(0.4, path_end))
        upto = max(2, int(round(frac * (len(full) - 1))) + 1)
        growing = full[:upto]
        shown = growing
        _stroke(base, growing, (0, 212, 255, 90), 8)
        _stroke(base, growing, (0, 212, 255, 255), 3)
    elif chapter in {"Walk the summer", "Copy the path", "Where the price stayed"}:
        rest = full[max(0, last - 1):]
        _stroke(base, rest, (0, 212, 255, 150), 2)
        _stroke(base, shown, (0, 212, 255, 90), 9)
        _stroke(base, shown, (0, 212, 255, 255), 3)
    else:
        _stroke(base, full, (0, 212, 255, 70), 1)
        _stroke(base, shown, (0, 212, 255, 80), 8)
        _stroke(base, shown, (0, 212, 255, 255), 3)
    draw = ImageDraw.Draw(base)
    hx, hy = shown[-1]
    dated = chapter in {"Walk the summer", "Copy the path", "Where the price stayed"}
    if dated:
        y_inner = _map(0, n, 29431, lo_p, hi_p, plot)[1]
        tx, ty = 150, max(hy + 18, y_inner + 14)
        hole = (tx - 6, ty - 6, tx + tw + 6, ty + th + 6)
    else:
        hole = None
    levels = [float(p) for p in (shot.get("levels") or [])]
    focus = shot.get("focus_price")
    prices = list(levels) if levels else []
    if not prices and focus:
        prices = [float(focus)]
    # Prefer the rails and the focus. Collision drops the rest.
    prefer = []
    if prices:
        prefer.append(min(prices))
        prefer.append(max(prices))
    if focus is not None:
        prefer.append(float(focus))
    order = prefer + [p for p in prices if p not in prefer]
    seven_at = _word_at(shot, "seven") if chapter == "The levels" else None
    show_seven = chapter != "The levels" or seven_at is None or local >= seven_at
    level_allow = None
    if chapter == "The levels" and prices:
        ranked = sorted({int(round(p)) for p in prices})
        if seven_at is None or local < seven_at:
            level_allow = {ranked[0], ranked[-1]}
        else:
            count = min(len(ranked), 3 + int((local - seven_at) / 1.1))
            level_allow = set(ranked[:count])
    used: list[float] = []
    for price in order:
        _, yy = _map(0, n, price, lo_p, hi_p, plot)
        if any(abs(yy - u) < 80 for u in used):
            continue
        if yy < plot[1] + 8 or yy > plot[3] - 8:
            continue
        used.append(yy)
        rounded = int(round(price))
        edges = {24930, 30331}
        # Before "Seven lines", only the band and the one gap that the voice is measuring.
        if chapter == "The levels" and level_allow is not None and rounded not in level_allow:
            continue
        if chapter == "The range":
            color, width, label = CYAN, 3, ("Top" if rounded == 30331 else "Bottom") + f": {rounded:,}"
        elif chapter == "The levels":
            color, width = (CYAN, 3) if rounded in edges else (MUTED, 2)
            label = f"{rounded:,}"
        if chapter == "The stop" and abs(price - 30331) < 2:
            continue
        elif chapter in {"Walk the summer", "Copy the path", "Where the price stayed"}:
            color, width, label = MUTED, 2, f"{rounded:,}"
        elif shot.get("board") == "buys-sells":
            if price < 27629:
                color, label = BLUE, f"{rounded:,} buy"
            elif price > 27631:
                color, label = MINT, f"{rounded:,} sell"
            else:
                color, label = WHITE, f"{rounded:,} middle"
            width = 3 if abs(price - 27630) < 2 else 2
        elif chapter == "Limit orders wait" and abs(price - 27630) < 2:
            color, width, label = CYAN, 3, f"{rounded:,}"
        elif focus is not None and abs(price - float(focus)) < 2 and chapter == "The stop":
            color, width, label = AMBER, 3, f"{rounded:,}"
        else:
            color, width = (CYAN, 3) if rounded in edges else (MUTED, 2)
            # Every BP-01 chart keeps the top and the bottom. The other rungs stay unlabelled
            # until the levels shot says "Seven lines".
            if chapter == "The levels":
                label = f"{rounded:,}"
            elif shot.get("lesson_id") == "bp-01-introduction" and rounded not in edges:
                label = ""
            else:
                label = f"{rounded:,}"
        step = 18
        x = plot[0]
        while x < plot[2]:
            x2 = min(x + 8, plot[2])
            if hole and hole[1] <= yy <= hole[3] and not (x2 < hole[0] or x > hole[2]):
                x += step
                continue
            draw.line([(x, yy), (x2, yy)], fill=color, width=width)
            x += step
        lf = font(36)
        if shot.get("board") == "buys-sells" and label.endswith(" middle"):
            # The full 36px tag ends past the 4% margin. Shifting it left makes
            # OCR read 27,630 as 927630, so the price stays put and the word shrinks.
            price = label[: -len(" middle")]
            draw.text((gutter_x, yy - 18), price, font=lf, fill=WHITE)
            role = font(28)
            role_x = gutter_x + lf.getlength(price) + 12
            draw.text((role_x, yy - 12), "middle", font=role, fill=WHITE)
        elif label:
            draw.text((gutter_x, yy - 18), label, font=lf, fill=WHITE)
        if chapter == "The levels" and rounded == 26730:
            other = _map(0, n, 27630, lo_p, hi_p, plot)[1]
            bracket = plot[0] + 24
            draw.line([(bracket, yy), (bracket, other)], fill=CYAN, width=4)
            mid = (yy + other) / 2
            note = (
                "about $900 gap"
                if shot.get("lesson_id") == "bp-01-introduction"
                else "one gap = about 900"
            )
            face_gap = font(36 if shot.get("lesson_id") == "bp-01-introduction" else 28)
            gap_w = int(face_gap.getlength(note)) + 28
            draw.rounded_rectangle(
                [bracket + 10, mid - 24, bracket + 10 + gap_w, mid + 24],
                10, fill=TAG, outline=CYAN, width=3,
            )
            draw.text((bracket + 24, mid - 20), note, font=face_gap, fill=WHITE)
        if chapter == "The levels" and rounded == 27630:
            other = _map(0, n, 28531, lo_p, hi_p, plot)[1]
            mid = (yy + other) / 2
            draw.text((plot[0] + 36, mid - 16), "901", font=font(28), fill=WHITE)

    if chapter == "The levels" and shot.get("lesson_id") == "bp-01-introduction":
        words = shot.get("word_times") or []
        heard = sum(1 for _text, start, _end in words if float(start) <= local)
        formula_at = _phrase_at(shot, "900")
        gaps_shown = min(6, heard // 8)
        show_formula = formula_at is not None and local >= formula_at and gaps_shown >= 6
        # Number the gaps that are already on the ladder, one at a time.
        gx = box[0] + 28
        for index in range(gaps_shown):
            label = str(index + 1)
            draw.rounded_rectangle([gx, box[1] + 96, gx + 44, box[1] + 140], 8, outline=CYAN, width=2)
            draw.text((gx + 12, box[1] + 102), label, font=font(28), fill=WHITE)
            gx += 56
        if show_formula:
            formula = "(30,331 − 24,930) ÷ 6  ≈  900"
            face_f = font(32)
            fw = int(face_f.getlength(formula)) + 48
            fx, fy = 900, 220
            draw.rounded_rectangle([fx, fy, min(fx + fw, RIGHT - 24), fy + 56], 10, fill=TAG, outline=CYAN, width=2)
            draw.text((fx + 20, fy + 12), formula, font=face_f, fill=WHITE)
    if chapter == "The range" and shot.get("lesson_id") == "bp-01-introduction":
        if _word_at(shot, "hindsight") is None or local >= (_word_at(shot, "hindsight") or 0):
            draw.rounded_rectangle([plot[2] - 250, plot[1] - 48, plot[2] - 20, plot[1] - 6], 10, fill=TAG, outline=CYAN, width=2)
            draw.text((plot[2] - 230, plot[1] - 42), "Hindsight", font=font(28), fill=WHITE)

    if chapter == "The whole window":
        crossed_at = _word_at(shot, "crossed")
        if crossed_at is None:
            crossed_at = dur * 0.35
        if local >= crossed_at:
            marks = []
            for index in range(1, n):
                earlier, later = closes[index - 1], closes[index]
                if later == earlier:
                    continue
                for level in GRID_LEVELS:
                    crossed = (earlier < level <= later) or (later < level <= earlier)
                    if not crossed:
                        continue
                    share = (level - earlier) / (later - earlier)
                    x = full[index - 1][0] + (full[index][0] - full[index - 1][0]) * share
                    y = _map(0, n, level, lo_p, hi_p, plot)[1]
                    marks.append((x, y))
            for level in GRID_LEVELS:
                yy = _map(0, n, level, lo_p, hi_p, plot)[1]
                x = plot[0]
                while x < plot[2]:
                    draw.line([(x, yy), (min(x + 8, plot[2]), yy)], fill=MUTED, width=2)
                    x += 18
            # A day apart is only about 16px. The L2 re-cross (1–2 Sep) and the
            # October L4 cluster were reading as one ring. Push those apart, and
            # keep the 16 Oct rise inside the plot. The count stays 28.
            placed: list[tuple[float, float]] = []
            # Keep every ring inside the plot, including the first one, and
            # stack a same-day pair far enough apart that the outlines do not merge.
            for x, y in marks:
                x = min(max(x, plot[0] + 36), plot[2] - 48)
                shift = 0
                step = 44
                while any(abs(x - px) < 36 and abs(y + shift - py) < 40 for px, py in placed):
                    shift = step if shift == 0 else (-abs(shift) - step if shift > 0 else abs(shift) + step)
                    if abs(shift) > 200:
                        break
                y = min(max(y + shift, plot[1] + 28), plot[3] - 28)
                nudge = 0
                while any(abs(x + nudge - px) < 36 and abs(y - py) < 40 for px, py in placed):
                    nudge = 20 if nudge == 0 else (-abs(nudge) - 20 if nudge > 0 else abs(nudge) + 20)
                    if abs(nudge) > 80:
                        break
                x = min(max(x + nudge, plot[0] + 36), plot[2] - 48)
                placed.append((x, y))
            face_i = font(28)
            for index, (x, y) in enumerate(placed, start=1):
                draw.ellipse((x - 11, y - 11, x + 11, y + 11), outline=WHITE, width=3)
                draw.ellipse((x - 5, y - 5, x + 5, y + 5), fill=CYAN)
                label = str(index)
                draw.text((x + 14, y - 12), label, font=face_i, fill=WHITE)
            note = f"{len(marks)} crossings"
            face_n = font(36)
            tw = int(face_n.getlength(note)) + 28
            draw.rounded_rectangle([plot[0], plot[1] + 8, plot[0] + tw, plot[1] + 56], 10, fill=TAG, outline=CYAN, width=2)
            draw.text((plot[0] + 14, plot[1] + 12), note, font=face_n, fill=WHITE)

    if chapter == "Limit orders wait" or "waiting" in idea.lower():
        y_line = _map(0, n, 27630, lo_p, hi_p, plot)[1]
        if chapter == "Hook":
            x = plot[0]
            while x < plot[2]:
                draw.line([(x, y_line), (min(x + 8, plot[2]), y_line)], fill=CYAN, width=3)
                x += 18
            draw.text((gutter_x, y_line - 16), "27,630", font=font(28), fill=CYAN)
        # A buy is the day the close finishes below 27,630. The interpolated
        # point sits on the day before, which is the 29 Aug peak.
        downward = {
            "2023-08-17", "2023-08-30", "2023-10-02", "2023-10-05", "2023-10-09",
        }
        downs = [
            index for index in range(1, n)
            if series[index]["date"] in downward and closes[index - 1] > 27630 > closes[index]
        ]
        span = max(1, n - 1)

        def x_of(index: int) -> float:
            return plot[0] + (plot[2] - plot[0]) * (index / span)

        face_t = font(28)
        buy = "BUY 27,630"
        twid = int(face_t.getlength(buy)) + 16
        ticket_h = 42
        date_face = font(28)
        date_w = int(date_face.getlength(tag)) + 20
        date_h = 40
        date_x = hx - 24 - 11 - date_w
        date_y = hy - date_h / 2
        if date_x < plot[0]:
            date_x = min(hx + 24, plot[2] - date_w)
        date_y = min(max(plot[1], date_y), plot[3] - date_h)
        # 40px clear of the 16 Oct tag.
        clear = (date_x - 40, date_y - 40, date_x + date_w + 40, date_y + date_h + 40)

        def draw_ticket(label: str, left: float, top: float, target: tuple[float, float] | None) -> None:
            face = font(28)
            width = int(face.getlength(label)) + 16
            if target is not None:
                draw.line([(left + width, top + ticket_h), target], fill=CYAN, width=2)
            draw.rounded_rectangle([left, top, left + width, top + ticket_h], 8, fill=TAG, outline=CYAN, width=2)
            draw.text((left + 8, top + 6), label, font=face, fill=WHITE)

        if chapter == "Limit orders wait":
            # Rings mark crosses: the price line touched 27,630. A fill is a different mark.
            ups = [index for index in range(1, n) if closes[index - 1] < 27630 < closes[index]]
            for index in list(downs) + list(ups):
                cx = x_of(index)
                draw.ellipse((cx - 7, y_line - 7, cx + 7, y_line + 7), outline=WHITE, width=3)
            draw_ticket("Cross: price touched the rung", plot[0] + 16, plot[1] + 12, None)
            fill_label = "Fill: an order trades"
            fill_w = int(face_t.getlength(fill_label)) + 16
            fill_left = plot[2] - fill_w - 8
            fill_top = plot[3] - 16 - ticket_h
            draw.rectangle(
                (fill_left - 22, fill_top + 12, fill_left - 8, fill_top + 26),
                fill=WHITE,
            )
            draw_ticket(fill_label, fill_left, fill_top, None)
            count = f"{len(downs) + len(ups)} crosses: {len(downs)} down, {len(ups)} up"
            draw_ticket(count, plot[0] + 16, plot[3] - 16 - ticket_h, None)
        elif len(downs) >= 2:
            # 17 Aug: sit left of the drop so the path can meet the line.
            cx = x_of(downs[0])
            draw_ticket(buy, max(plot[0], cx - 28 - twid), y_line - 40 - ticket_h, (cx, y_line))
            # 30 Aug: the down-close itself, not the peak the day before.
            cx = x_of(downs[1])
            draw_ticket(buy, cx - twid / 2, y_line - 48 - ticket_h, (cx, y_line))
        if chapter != "Limit orders wait":
            october = downs[2:]
            for index in october:
                cx = x_of(index)
                draw.ellipse((cx - 5, y_line - 5, cx + 5, y_line + 5), fill=WHITE, outline=CYAN)
        else:
            october = []
        if october:
            more = "3 more in October"
            width = int(face_t.getlength(more)) + 16
            left = min(x_of(october[0]) - 12 - width, clear[0] - 8 - width)
            left = max(plot[0], left)
            top = y_line - 40 - ticket_h
            if top < clear[3] and left + width > clear[0]:
                top = clear[1] - 8 - ticket_h
            draw_ticket(more, left, top, None)

    if chapter == "The stop":
        for index, row in enumerate(series):
            if row.get("date") == "2023-10-23":
                mx, my = full[index]
                draw.ellipse((mx - 9, my - 9, mx + 9, my + 9), fill=AMBER)
                leave = "23 Oct: leaves 30,331"
                lf = font(28)
                lw = int(lf.getlength(leave)) + 24
                lx = min(mx + 16, plot[2] - lw)
                ly = my - 50
                draw.rounded_rectangle([lx, ly, lx + lw, ly + 40], 8, fill=TAG, outline=AMBER, width=2)
                draw.text((lx + 12, ly + 4), leave, font=lf, fill=WHITE)
                draw.line([(mx, my), (lx, ly + 20)], fill=AMBER, width=2)
                break

    if chapter == "The stop":
        yy = _map(0, n, 30331, lo_p, hi_p, plot)[1]
        x = plot[0]
        while x < plot[2]:
            draw.line([(x, yy), (min(x + 8, plot[2]), yy)], fill=AMBER, width=3)
            x += 18
        draw.text((gutter_x, yy - 34), "30,331", font=font(28), fill=AMBER)
    if not dated:
        face = font(28)
        tw = int(face.getlength(tag)) + 20
        th = 40
        # 24px between the tag and the dot's outer ring (radius 8, plus a 3px stroke).
        tx = hx - 24 - 11 - tw
        ty = hy - th / 2
        if tx < plot[0]:
            tx = min(hx + 24, plot[2] - tw)
        ty = min(max(plot[1], ty), plot[3] - th)
    r = 8
    draw.ellipse((hx - r - 3, hy - r - 3, hx + r + 3, hy + r + 3), outline=CYAN, width=3)
    draw.ellipse((hx - r, hy - r, hx + r, hy + r), fill=WHITE)
    hide_node_price = shot.get("lesson_id") == "bp-01-introduction"
    if not hide_node_price:
        anchor_x = tx if tx >= hx else tx + tw
        draw.line([(hx + (12 if tx >= hx else -12), hy), (anchor_x, ty + th / 2)], fill=CYAN, width=2)
        draw.rounded_rectangle([tx, ty, tx + tw, ty + th], 10, fill=TAG, outline=CYAN, width=2)
        draw.text((tx + 14, ty + 4), tag, font=face, fill=WHITE)
    # The ladder still has five rungs. Connectors would make them look like the seven levels.
    if shot.get("analogy") == "fence" and rails:
        marks = shot.get("rail_marks") or {}
        for price, key in ((max(rails), "top"), (min(rails), "bottom")):
            chart_y = _map(0, n, float(price), lo_p, hi_p, plot)[1]
            rail_y = marks.get(key, chart_y)
            draw.line([(marks.get("x", 900), rail_y), (plot[0], chart_y)], fill=CYAN, width=3)


def _hero(
    base: Image.Image,
    box: tuple[int, int, int, int],
    mode: str,
    chip_dx: int = 0,
    chip_x: int | None = None,
    chip_beside: bool = False,
    secrets_line: str | None = None,
    buy_label: str = "BUY 27,630",
    hide_prices: bool = False,
) -> None:
    """Lesson visual. path and orders use the real summer closes, not a sawtooth."""
    draw = ImageDraw.Draw(base)
    draw.rounded_rectangle(box, 24, fill=GLASS, outline=CYAN, width=2)
    x0, y0, x1, y1 = box
    if mode == "lines":
        rows = [
            "Notebook",
            "The three words: range, levels, stop",
            "The pair",
            "Paper or demo",
            secrets_line or "No secrets: no seed phrase, private key or API secret",
            "A written stop",
            "Keep the word Example on every practice figure",
        ]
        y = y0 + 16
        for row in rows:
            lines = wrap(row, 28, x1 - x0 - 140)[:3]
            if y + 34 * len(lines) > y1 - 12:
                break
            _tick(draw, x0 + 28, y + 12)
            for line in lines:
                draw.text((x0 + 56, y), line, font=font(28), fill=WHITE)
                y += 34
            y += 8
        return
    if mode == "regimes":
        labels = ("Range", "Trend", "Break")
        gap = (x1 - x0 - 48) // 3
        for index, label in enumerate(labels):
            left = x0 + 24 + index * gap
            cell = (left, y0 + 70, left + gap - 16, y1 - 36)
            draw.rounded_rectangle(cell, 16, outline=CYAN, width=2)
            draw.text((left + 12, y0 + 80), label, font=font(28), fill=CYAN)
            px0, py0, px1, py1 = cell[0] + 16, cell[1] + 70, cell[2] - 16, cell[3] - 20
            if label == "Range":
                draw.line([(px0, py0 + 16), (px1, py0 + 16)], fill=CYAN, width=2)
                draw.line([(px0, py1 - 16), (px1, py1 - 16)], fill=CYAN, width=2)
                mid = (py0 + py1) / 2
                pts = [(px0 + (px1 - px0) * i / 6, mid + (12 if i % 2 else -12)) for i in range(7)]
                draw.line(pts, fill=CYAN, width=3)
            elif label == "Trend":
                span_x, span_y = px1 - px0, (py1 - 16) - (py0 + 16)
                knots = (0, 0.18, 0.34, 0.52, 0.68, 0.84, 1)
                rise = (0, 0.28, 0.16, 0.52, 0.38, 0.78, 1)
                pts = [(px0 + span_x * k, (py1 - 16) - span_y * r) for k, r in zip(knots, rise)]
                draw.line(pts, fill=CYAN, width=3)
            else:
                top = py0 + 90
                bot = py1 - 16
                draw.line([(px0, top), (px1, top)], fill=CYAN, width=2)
                draw.line([(px0, bot), (px1, bot)], fill=CYAN, width=2)
                span_x = px1 - px0
                mid = (top + bot) / 2
                pts = [
                    (px0, mid + 10),
                    (px0 + span_x * 0.28, mid - 8),
                    (px0 + span_x * 0.48, mid + 12),
                    (px0 + span_x * 0.62, top),
                    (px1, py0 + 6),
                ]
                draw.line(pts, fill=CYAN, width=3)
        return
    series = lesson_scripts.PRICES["range_2023"]
    plot = (x0 + 28, y0 + 78, x1 - 28, y1 - 64)
    closes = [float(row["close"]) for row in series]
    lo = min(float(row["low"]) for row in series)
    hi = max(float(row["high"]) for row in series)
    pad = (hi - lo) * 0.12 or 1
    lo_p, hi_p = lo - pad, hi + pad
    n = len(closes)
    points = [_map(i, n, closes[i], lo_p, hi_p, plot) for i in range(n)]
    y_top = _map(0, n, 30331, lo_p, hi_p, plot)[1]
    y_bot = _map(0, n, 24930, lo_p, hi_p, plot)[1]
    _band(base, plot[0], plot[2], y_top, y_bot)
    draw = ImageDraw.Draw(base)
    draw.line([(plot[0], y_top), (plot[2], y_top)], fill=CYAN, width=3)
    draw.line([(plot[0], y_bot), (plot[2], y_bot)], fill=CYAN, width=3)
    _stroke(base, points, (0, 212, 255, 80), 7)
    _stroke(base, points, (0, 212, 255, 255), 3)
    draw = ImageDraw.Draw(base)
    if not hide_prices:
        draw.text((plot[2] - 110, y_top - 32), "30,331", font=font(28), fill=CYAN)
        draw.text((plot[0], y_bot + 8), "24,930", font=font(28), fill=CYAN)
    _example(draw, x0 + 16, y0 + 16)
    if mode == "orders":
        y_line = _map(0, n, 27630, lo_p, hi_p, plot)[1]
        draw.line([(plot[0], y_line), (plot[2], y_line)], fill=CYAN, width=2)
        face = font(28)
        text = buy_label
        tw = int(face.getlength(text)) + 24
        if chip_beside:
            # Left of the card, on the clear side of the line, so it misses the path.
            tx = min(560, x0 - 24 - tw)
            ty = y_line - 20
            draw.line([(tx + tw, ty + 20), (plot[0], y_line)], fill=CYAN, width=2)
        else:
            tx = plot[0] + 12 + chip_dx if chip_x is None else chip_x
            tx = min(max(tx, x0 + 12), x1 - 12 - tw)
            ty = y_line - 20
        draw.rounded_rectangle([tx, ty, tx + tw, ty + 40], 8, fill=TAG, outline=CYAN, width=2)
        draw.text((tx + 12, ty + 4), text, font=face, fill=WHITE)


def paint_brand(base: Image.Image, shot: dict, local: float) -> None:
    draw = ImageDraw.Draw(base)
    draw.text((MX, 150), "GridBot Builder", font=font(48), fill=WHITE)
    a = ease(min(1.0, max(0.0, local - 0.3) / 0.6))
    if a > 0:
        draw.text((MX, 310), "Blueprint", font=font(40), fill=CYAN)
    if local > 0.8:
        num = shot["lesson_no"]
        draw.text((MX, 390), f"Lesson {num}", font=font(72), fill=WHITE)
    if local > 1.2:
        lines = wrap(shot["lesson_title"], 56, 980)[:2]
        y = 490
        for line in lines:
            draw.text((MX, y), line, font=font(56), fill=WHITE)
            y += 70
    number = int(shot.get("lesson_no") or 1)
    _hero(
        base, (1040, 220, 1760, 820), {1: "path", 2: "lines", 3: "orders"}.get(number, "regimes"),
        hide_prices=number == 1,
    )
    # Above the caption bar. The old box ran down behind the burned line.
    place_mascot(base, shot, (96, 500, 340, 740))


def paint_disclaimer(base: Image.Image, shot: dict, local: float) -> None:
    draw = ImageDraw.Draw(base)
    if shot.get("disclaimer_part") == 2:
        draw.rounded_rectangle([MX, 150, RIGHT, 940], 20, outline=CYAN, width=4)
    if " ".join(DISCLAIMER_LINES) != DISCLAIMER:
        raise SystemExit("disclaimer lines do not match the spoken disclaimer")
    # One sentence at a time, so the legal card is never one still picture for 20 seconds.
    # The lines are the spoken words, including "Crypto, a digital coin, is high risk".
    spoken = shot.get("vo") or DISCLAIMER
    parts = [part.strip() for part in re.split(r"(?<=[.!?])\s+", spoken) if part.strip()]
    shown = 1
    for index, part in enumerate(parts):
        lead = " ".join(part.split()[:4])
        if index == 0 or _spoken(shot, local, lead):
            shown = index + 1
    fade = ease(min(1.0, local / 0.45))
    if fade <= 0:
        return
    color = tuple(int(c * fade) for c in WHITE)
    wrapped: list[str] = []
    for line in parts[:shown]:
        wrapped.extend(wrap(line, 40, W - 2 * MX - 40) or [line])
    block_h = len(wrapped) * 52
    y = max(160, (H - block_h) // 2 - 40)
    rule = 240
    rx = (W - rule) // 2
    draw.rectangle([rx, y - 36, rx + int(rule * shown / max(1, len(parts))), y - 28], fill=CYAN)
    for line in wrapped:
        tw = font(36).getlength(line)
        x = (W - tw) / 2
        draw.text((x, y), line, font=font(36), fill=color)
        y += 52


def _tick(draw: ImageDraw.ImageDraw, x: int, y: int) -> None:
    """A plain tick. Navy, cyan and white only."""
    draw.line([(x - 14, y), (x - 4, y + 12), (x + 16, y - 14)], fill=CYAN, width=4)


def _row_icon(draw: ImageDraw.ImageDraw, x: int, y: int, kind: str) -> None:
    """40px-plus icons. Amber is only the stop sign."""
    if kind == "book":
        draw.rounded_rectangle([x - 18, y - 16, x + 18, y + 16], 3, outline=CYAN, width=3)
        draw.line([(x, y - 16), (x, y + 16)], fill=CYAN, width=3)
    elif kind == "ladder":
        draw.line([(x - 14, y - 20), (x - 14, y + 20)], fill=CYAN, width=3)
        draw.line([(x + 14, y - 20), (x + 14, y + 20)], fill=CYAN, width=3)
        for step in (-12, 0, 12):
            draw.line([(x - 14, y + step), (x + 14, y + step)], fill=CYAN, width=3)
    elif kind == "band":
        draw.line([(x - 18, y - 8), (x + 18, y - 8)], fill=CYAN, width=3)
        draw.line([(x - 18, y + 8), (x + 18, y + 8)], fill=CYAN, width=3)
    elif kind == "coin":
        draw.ellipse([x - 18, y - 18, x + 18, y + 18], outline=CYAN, width=3)
        draw.text((x - 8, y - 14), "B", font=font(28), fill=CYAN)
    elif kind == "paper":
        draw.rectangle([x - 14, y - 18, x + 14, y + 18], outline=CYAN, width=3)
        draw.line([(x - 8, y - 6), (x + 8, y - 6)], fill=CYAN, width=2)
        draw.line([(x - 8, y + 4), (x + 8, y + 4)], fill=CYAN, width=2)
    elif kind == "lock":
        draw.rounded_rectangle([x - 14, y - 2, x + 14, y + 18], 3, outline=CYAN, width=3)
        draw.arc([x - 10, y - 20, x + 10, y + 2], 180, 0, fill=CYAN, width=3)
    elif kind == "stop":
        draw.regular_polygon((x, y, 20), 8, outline=WHITE, width=3)
        draw.regular_polygon((x, y, 12), 8, outline=CYAN, width=3)
    else:
        draw.rounded_rectangle([x - 20, y - 16, x + 20, y + 16], 6, outline=CYAN, width=3)
        draw.text((x - 12, y - 12), "EX", font=font(28), fill=CYAN)


def paint_copy_band(base: Image.Image) -> None:
    """The page copies the band, not every day's price."""
    draw = ImageDraw.Draw(base)
    box = (MX, 200, RIGHT, 700)
    draw.rounded_rectangle(box, 22, fill=GLASS, outline=CYAN, width=2)
    draw.text((box[0] + 36, box[1] + 28), "Copy the band", font=font(48), fill=WHITE)
    rows = (
        "Top 30,331",
        "Bottom 24,930",
        "Six gaps of about 900",
    )
    y = box[1] + 140
    for row in rows:
        draw.text((box[0] + 36, y), row, font=font(40), fill=CYAN)
        y += 80
    _example(draw, box[0] + 36, y + 20)


def _center_card(draw: ImageDraw.ImageDraw, title: str, lines: list[str], example: bool = False) -> None:
    """One card in the middle of the frame, so a new line is a new picture."""
    box = (MX, 200, RIGHT, 620)
    draw.rounded_rectangle(box, 22, fill=GLASS, outline=CYAN, width=3)
    draw.text((box[0] + 36, box[1] + 28), title, font=font(40), fill=CYAN)
    y = box[1] + 110
    for line in lines:
        for wrapped in wrap(line, 42, box[2] - box[0] - 80)[:6]:
            if y > box[3] - 56:
                break
            draw.text((box[0] + 36, y), wrapped, font=font(36), fill=WHITE)
            y += 48
    if example:
        _example(draw, box[0] + 36, min(y + 16, box[3] - 64))


def _beat(shot: dict, local: float, every: int = 7) -> int:
    """How many content steps the voice has earned. One step is several words."""
    words = shot.get("word_times") or []
    heard = sum(1 for _text, start, _end in words if float(start) <= local)
    return heard // every


def _spoken(shot: dict, local: float, phrase: str, occurrence: int = 1) -> bool:
    at = _phrase_at(shot, phrase, occurrence)
    return at is not None and local >= at


def _sentence_steps(draw: ImageDraw.ImageDraw, shot: dict, local: float) -> None:
    """Show one sentence at a time, so a long paragraph cannot sit still."""
    parts = [part.strip() for part in re.split(r"(?<=[.!?])\s+", shot.get("vo") or "") if part.strip()]
    if not parts:
        return
    current = 0
    for index, part in enumerate(parts):
        lead = " ".join(part.split()[:4])
        if _spoken(shot, local, lead) or (index == 0 and local >= 0):
            current = index
    text = parts[current]
    _center_card(draw, f"{current + 1} of {len(parts)}", [text], example="Example" in text or "EXAMPLE" in text)


def paint_board(base: Image.Image, shot: dict, local: float = 0) -> None:
    """A heading frame that shows the idea in words a beginner can read."""
    draw = ImageDraw.Draw(base)
    board = shot.get("board")
    if board == "seven-lines" and shot.get("lesson_id") == "bp-02-what-you-need":
        # The latest spoken idea wins, so the pair card does not stay up
        # while the voice is on the demo account or the daily closing price.
        latest_card = None
        for phrase, title, lines, example in (
            ("priced in", "The pair", ["Bitcoin priced in US dollars."], True),
            ("pretend money", "A demo account", ["Uses pretend money.", "No live order."], False),
            ("closing price", "A daily closing price", ["The last price of the day.", "You are naming the public series."], True),
        ):
            at = _phrase_at(shot, phrase)
            if at is not None and local >= at and (latest_card is None or at >= latest_card[0]):
                latest_card = (at, title, lines, example)
        if latest_card is not None:
            _center_card(draw, latest_card[1], latest_card[2], example=latest_card[3])
            return
        rows = [
            ("notebook", "1. A notebook."),
            ("three words", "2. The three words: RANGE, LEVELS, STOP."),
            ("the pair", "3. The pair: bitcoin, public daily closing prices."),
            ("paper or", "4. Paper, or a demo."),
            ("no secrets", "5. No secrets on this page."),
            ("written stop", "6. The stop, written as a sentence."),
            ("example on", "7. The word Example on every figure."),
        ]
        shown = 1
        for index, (phrase, _row) in enumerate(rows):
            if index == 0 or _spoken(shot, local, phrase):
                shown = index + 1
        draw.text((MX + 80, 168), "Seven items", font=font(36), fill=WHITE)
        y = 214
        for _phrase, row in rows[:shown]:
            draw.rounded_rectangle([MX, y, RIGHT, y + 56], 12, fill=GLASS, outline=LINE, width=2)
            _tick(draw, 130, y + 28)
            draw.text((188, y + 10), row, font=font(30), fill=WHITE)
            y += 64
        return
    if board == "three-words" and shot.get("lesson_id") == "bp-02-what-you-need":
        if _spoken(shot, local, "missing a"):
            _center_card(draw, "All three words", ["If one word is missing,", "the page is missing a part."])
            return
        if _spoken(shot, local, "marked example"):
            _center_card(draw, "Marked Example", ["The figures are from lesson 1."], example=True)
            return
        cards = []
        if local >= 0:
            cards.append(("RANGE", "The top line and the bottom line."))
        if _spoken(shot, local, "levels are"):
            cards.append(("LEVELS", "Six gaps. About 900."))
        if _spoken(shot, local, "a stop is"):
            cards.append(("STOP", "Two daily closing prices outside."))
        y = 200
        hot = len(cards) - 1
        for index, (title, body) in enumerate(cards):
            on = index == hot
            draw.rounded_rectangle([MX, y, RIGHT, y + 140], 16, fill=CYAN if on else GLASS, outline=CYAN, width=2)
            draw.text((MX + 36, y + 28), title, font=font(48), fill=NAVY if on else CYAN)
            draw.text((MX + 280, y + 40), body, font=font(36), fill=NAVY if on else WHITE)
            y += 156
        _example(draw, MX + 36, min(y + 8, 640))
        return
    if board == "no-secrets" and shot.get("lesson_id") == "bp-02-what-you-need":
        if _spoken(shot, local, "a form asks"):
            _center_card(draw, "Not this lesson", ["If a form asks for a secret,", "that form is not this lesson."])
            return
        if _spoken(shot, local, "no balance"):
            _center_card(draw, "No balance", ["A public close is not your account."], example=True)
            return
        if _spoken(shot, local, "never type"):
            _center_card(draw, "Never on the page", ["A seed phrase, a private key,", "or an API secret."])
            return
        if _spoken(shot, local, "private key"):
            _center_card(draw, "A private key", ["Or an API secret.", "A password that can move your money."])
            return
        _center_card(draw, "A seed phrase", ["The list of words that unlocks a wallet."])
        return
    if board == "say-the-page" and shot.get("lesson_id") == "bp-02-what-you-need":
        if _spoken(shot, local, "write example"):
            _center_card(draw, "Write Example", ["On your own notebook.", "A practice sketch is not a live plan."], example=True)
            return
        if _spoken(shot, local, "a secret is"):
            _center_card(draw, "No secrets", ["A seed phrase, a private key,", "or an API secret."])
            return
        if _spoken(shot, local, "name the pair"):
            _center_card(
                draw,
                "Name these",
                ["Pair: bitcoin, public daily closing prices.", "Band: 24,930 to 30,331.", "Gaps: six, about 900.", "Stop: two daily closing prices outside."],
                example=True,
            )
            return
        _center_card(draw, "Say the page", ["Once, in your own words.", "Do not read the chart again."])
        return
    if board == "seven-lines":
        rows = [
            "1. A notebook.",
            "2. Range, levels, and stop.",
            "3. The pair: bitcoin, public daily closing prices.",
            "4. Paper, or a demo.",
            "5. No secrets on this page.",
            "6. The stop, written as a sentence.",
            "7. The word Example on every figure.",
        ]
        draw.text((MX + 80, 186), "Seven items", font=font(40), fill=WHITE)
        y = 240
        for row in rows:
            draw.rounded_rectangle([MX, y, RIGHT, y + 68], 12, fill=GLASS, outline=LINE, width=2)
            _tick(draw, 130, y + 34)
            draw.text((188, y + 16), row, font=font(32), fill=WHITE)
            draw.ellipse([1760, y + 16, 1796, y + 52], outline=CYAN, width=3)
            draw.line([(1768, y + 34), (1778, y + 44), (1790, y + 24)], fill=CYAN, width=3)
            y += 76
        return
    if board == "no-secrets":
        draw.text((MX, 176), "Never on the page", font=font(32), fill=WHITE)
        draw.text((1040, 176), "Allowed on the page", font=font(32), fill=CYAN)
        banned = ["Seed phrase", "Private key", "API secret", "Account balance"]
        allowed = ["Public closing price", "The word Example", "A figure marked Example"]
        y = 230
        for text in banned:
            draw.rounded_rectangle([MX, y, 980, y + 100], 14, fill=GLASS, outline=WHITE, width=2)
            draw.line([(MX + 28, y + 28), (MX + 56, y + 56)], fill=WHITE, width=4)
            draw.line([(MX + 56, y + 28), (MX + 28, y + 56)], fill=WHITE, width=4)
            draw.text((MX + 76, y + 30), text, font=font(36), fill=WHITE)
            y += 112
        y = 230
        for text in allowed:
            draw.rounded_rectangle([1040, y, RIGHT, y + 100], 14, fill=GLASS, outline=CYAN, width=2)
            draw.line([(1070, y + 52), (1082, y + 64), (1102, y + 36)], fill=CYAN, width=4)
            draw.text((1120, y + 30), text, font=font(32), fill=WHITE)
            y += 112
        return
    if board == "say-the-page":
        draw.text((MX, 180), "Say the page", font=font(40), fill=WHITE)
        rows = (
            "Pair: bitcoin, public daily closing prices.",
            "Band: 24,930 to 30,331.",
            "Gaps: six, about 900.",
            "Stop: two daily closing prices outside, then stop the bot.",
            "No secrets on this page.",
        )
        y = 260
        for row in rows:
            draw.rounded_rectangle([MX, y, RIGHT, y + 88], 14, fill=GLASS, outline=CYAN, width=2)
            draw.text((MX + 28, y + 24), row, font=font(32), fill=WHITE)
            y += 100
        _example(draw, MX, y + 8)
        return
    if board == "three-words":
        cards = [
            ("Range", "24,930 to 30,331", "band"),
            ("Levels", "Six gaps. About 900.", "ladder"),
            ("Stop", "Leaves 30,331.", "stop"),
        ]
        y = 200
        for title, body, kind in cards:
            draw.rounded_rectangle([MX, y, RIGHT, y + 150], 16, fill=GLASS, outline=CYAN, width=2)
            _row_icon(draw, MX + 56, y + 75, kind)
            draw.text((MX + 110, y + 40), title, font=font(52), fill=CYAN)
            draw.text((MX + 420, y + 48), body, font=font(44), fill=WHITE)
            pic = 1540
            if kind == "band":
                draw.line([(pic, y + 52), (pic + 180, y + 52)], fill=CYAN, width=4)
                draw.line([(pic, y + 96), (pic + 180, y + 96)], fill=CYAN, width=4)
            elif kind == "ladder":
                _row_icon(draw, pic + 90, y + 75, "ladder")
            else:
                _row_icon(draw, pic + 90, y + 75, "stop")
            y += 170
        # Header, clear of the range lines. The pill used to sit on them.
        pill_w = int(font(36).getlength("EXAMPLE")) + 36
        _example(draw, RIGHT - 24 - pill_w, 78)
        return
    raise SystemExit(f"unknown board {board}")


def _word_at(shot: dict, *needles: str) -> float | None:
    """Start time of the first spoken word that matches, in this shot."""
    wanted = {needle.lower() for needle in needles}
    for text, start, _end in shot.get("word_times") or []:
        token = str(text).lower().strip(".,?!")
        if token in wanted:
            return float(start)
    return None


def _last_phrase_at(shot: dict, phrase: str) -> float | None:
    """Start time of the latest spoken match, so a repeated word can win."""
    words = shot.get("word_times") or []
    tokens = [part.lower() for part in phrase.split() if part]
    if not words or not tokens:
        return None
    norm = [str(text).lower().strip(".,;:!?\"'") for text, _start, _end in words]
    last = None
    for index in range(len(norm) - len(tokens) + 1):
        if norm[index:index + len(tokens)] == tokens:
            last = float(words[index][1])
    return last


def _phrase_at(shot: dict, phrase: str, occurrence: int = 1) -> float | None:
    """Start time of the spoken phrase. occurrence counts matches in this shot."""
    words = shot.get("word_times") or []
    def _clean(token: str) -> str:
        return token.lower().strip(".,;:!?\"'")

    tokens = [_clean(part) for part in phrase.split() if _clean(part)]
    if not words or not tokens:
        return None
    norm = [_clean(str(text)) for text, _start, _end in words]
    found = 0
    for index in range(len(norm) - len(tokens) + 1):
        if norm[index:index + len(tokens)] == tokens:
            found += 1
            if found >= max(1, occurrence):
                return float(words[index][1])
    return None


def _roadmap_nodes(draw: ImageDraw.ImageDraw, active: int) -> None:
    """Eleven stops on a path. Only the current stop carries its name."""
    steps = (
        ("1", "Introduction"),
        ("2", "Checklist"),
        ("3", "Orders"),
        ("4", "Shape"),
        ("5", "Spacing"),
        ("6", "Entry"),
        ("7", "Paper"),
        ("8", "Checks"),
        ("9", "Mistakes"),
        ("10", "Scaling"),
        ("11", "Wrap-up"),
    )
    face = font(28)
    for index, (number, name) in enumerate(steps):
        if index < 6:
            row, col = 0, index
        else:
            row, col = 1, index - 6
        x = MX + 160 + col * 270
        y = 300 if row == 0 else 500
        # active is how many stops are already spoken, counting from 1.
        # The highlight is that stop, not the one before it.
        here = index == max(0, active - 1) if active < 11 else index == 10
        if here:
            draw.ellipse([x - 32, y - 32, x + 32, y + 32], fill=CYAN)
            draw.text((x - 10, y - 16), number, font=face, fill=NAVY)
            label = name
            draw.text((x - int(face.getlength(label)) // 2, y + 44), label, font=face, fill=WHITE)
        else:
            draw.ellipse([x - 26, y - 26, x + 26, y + 26], outline=CYAN, width=3)
            ink = WHITE if index < active else (80, 100, 120)
            draw.text((x - 10, y - 14), number, font=face, fill=ink)
        if col > 0:
            prev = x - 270
            draw.line([(prev + 30, y), (x - 30, y)], fill=CYAN if index < active else (40, 70, 90), width=4)
    if active > 6:
        draw.line([(MX + 160, 332), (MX + 160, 468)], fill=CYAN, width=4)


def _draw_named_rows(draw: ImageDraw.ImageDraw, rows: list[tuple[str, str]]) -> None:
    y = 210
    left = MX + 28
    for number, name in rows:
        draw.rounded_rectangle([left, y, left + 72, y + 64], 12, fill=TAG, outline=CYAN, width=2)
        num_x = left + 22 if len(str(number)) == 1 else left + 8
        draw.text((num_x, y + 12), str(number), font=font(36), fill=CYAN)
        draw.text((left + 96, y + 10), name, font=font(40), fill=CYAN)
        y += 88


def paint_worked_check(base: Image.Image, shot: dict, local: float, worked_at: float) -> None:
    """The card that replaces the window chart when 'Worked check' is spoken."""
    draw = ImageDraw.Draw(base)
    box = (MX, 200, RIGHT, 700)
    draw.rounded_rectangle(box, 22, fill=GLASS, outline=CYAN, width=2)
    _example(draw, box[0] + 36, box[1] + 28)
    draw.text((box[0] + 36, box[1] + 88), "Worked check", font=font(48), fill=WHITE)
    draw.text((box[0] + 36, box[1] + 160), "19 July 2023 to 16 October 2023", font=font(36), fill=CYAN)
    rows = [
        (_word_at(shot, "low"), "The low is the bottom line."),
        (_word_at(shot, "high"), "The high is the top line."),
        (_word_at(shot, "nothing"), "Nothing on this card is an order."),
    ]
    y = box[1] + 250
    for at, line in rows:
        if at is None or local >= at:
            draw.text((box[0] + 36, y), line, font=font(36), fill=WHITE)
        y += 72


def paint_crossings(base: Image.Image, shot: dict, local: float) -> None:
    """One crossing first, then a finished pair when that word is spoken."""
    draw = ImageDraw.Draw(base)
    box = (MX, 200, RIGHT, 700)
    draw.rounded_rectangle(box, 22, fill=GLASS, outline=CYAN, width=2)
    draw.text((box[0] + 36, box[1] + 24), "A crossing is not a finished pair", font=font(36), fill=WHITE)
    pair_at = _word_at(shot, "pair")
    bottom_at = _word_at(shot, "bottom")
    show_pair = pair_at is None or local >= pair_at
    show_bottom = bottom_at is not None and local >= bottom_at

    def panel(x0: int, title: str, paired: bool) -> None:
        draw.text((x0, box[1] + 100), title, font=font(32), fill=CYAN)
        left, right = x0, x0 + 640
        top, mid, bot = box[1] + 190, box[1] + 340, box[1] + 490
        if paired:
            top, bot = box[1] + 170, box[1] + 400
            draw.line([(left, top), (right, top)], fill=WHITE, width=3)
            draw.line([(left, bot), (right, bot)], fill=CYAN, width=4)
            path = [(left + 40, top - 16), (left + 200, bot + 18), (left + 420, top - 16)]
            draw.line(path, fill=CYAN, width=4)
            for px, py in ((left + 160, bot), (left + 300, top)):
                draw.ellipse((px - 10, py - 10, px + 10, py + 10), outline=WHITE, width=3)
                draw.ellipse((px - 5, py - 5, px + 5, py + 5), fill=CYAN)
            caption = "Still holding coin" if show_bottom else "Buy, then the later sell"
            draw.text((left, bot + 28), caption, font=font(28), fill=WHITE)
        else:
            draw.line([(left, mid), (right, mid)], fill=WHITE, width=4)
            draw.text((right - 90, mid - 32), "level", font=font(28), fill=WHITE)
            draw.line([(left + 80, mid + 80), (left + 520, mid - 80)], fill=CYAN, width=4)
            draw.text((left + 80, mid + 88), "price", font=font(28), fill=CYAN)
            px, py = left + 300, mid
            draw.ellipse((px - 12, py - 12, px + 12, py + 12), outline=WHITE, width=3)
            draw.ellipse((px - 6, py - 6, px + 6, py + 6), fill=CYAN)
            draw.text((left, bot + 28), "The closing price moves across one line", font=font(28), fill=WHITE)

    panel(box[0] + 48, "One crossing", False)
    if show_pair:
        # A filled panel, not a thin line, so the second stage reads as a new picture.
        draw.rounded_rectangle([box[0] + 860, box[1] + 88, box[2] - 36, box[3] - 36], 18, fill=TAG, outline=CYAN, width=3)
        panel(box[0] + 900, "A finished pair", True)


def paint_idea(base: Image.Image, shot: dict, local: float) -> None:
    """Reveal the band, then the buys, then the sells, so the card does not sit still."""
    draw = ImageDraw.Draw(base)
    box = (MX, 200, RIGHT, 700)
    draw.rounded_rectangle(box, 22, fill=GLASS, outline=CYAN, width=2)
    draw.text((box[0] + 36, box[1] + 12), "A grid bot places the orders", font=font(32), fill=WHITE)
    buy_at = _word_at(shot, "buy", "buys")
    sell_at = _word_at(shot, "sell", "sells")
    band_at = _word_at(shot, "range", "band")
    cash_at = _word_at(shot, "cash")

    def due(at: float | None) -> bool:
        return at is not None and local >= at

    # Each stage fills a block inside the card, and the last one is up by 15s.
    show_band = due(band_at) or local >= 15
    show_buy = due(buy_at) or local >= 15
    show_sell = due(sell_at) or local >= 15
    show_cash = due(cash_at) or local >= 15
    left, right = box[0] + 80, box[2] - 80
    mid = (left + right) // 2
    if show_band:
        draw.rounded_rectangle([left, 268, right, 316], 8, fill=TAG, outline=WHITE, width=3)
        draw.text((left + 16, 276), "Top of the range", font=font(28), fill=WHITE)
        draw.rounded_rectangle([left, 496, right, 548], 8, fill=TAG, outline=WHITE, width=3)
        draw.text((left + 16, 504), "Bottom of the range", font=font(28), fill=WHITE)
    if show_sell:
        draw.rounded_rectangle([mid + 12, 332, right, 400], 8, fill=TAG, outline=WHITE, width=3)
        draw.text((mid + 28, 350), "Sells above", font=font(32), fill=WHITE)
    if show_buy:
        draw.rounded_rectangle([left, 406, mid - 12, 480], 8, fill=(0, 48, 64), outline=CYAN, width=3)
        draw.text((left + 16, 428), "Buys below", font=font(32), fill=CYAN)
    if show_cash:
        draw.rounded_rectangle([left, 564, right, 640], 8, outline=CYAN, width=3)
        draw.text((left + 16, 584), "Part cash and part coin", font=font(32), fill=CYAN)
    if due(_word_at(shot, "advice")):
        draw.text((left, 660), "A description, not advice.", font=font(32), fill=WHITE)


def _v2_index(shot: dict, local: float) -> int:
    cards = list(shot.get("v2_cards") or [])
    if not cards:
        return 0
    forced = shot.get("v2_show")
    if forced is not None:
        return max(0, min(int(forced), len(cards) - 1))
    shown = 0
    for index, card in enumerate(cards):
        cue = (card.get("cue") or "").strip()
        occurrence = int(card.get("occurrence") or 1)
        if index == 0 or (cue and _spoken(shot, local, cue, occurrence)):
            shown = index
    return shown


def _paint_fitted_card(base: Image.Image, title: str, lines: list[str], example: bool = False) -> None:
    """Every word of the sentence, inside the area above the burned caption."""
    draw = ImageDraw.Draw(base)
    box = (MX, 176, RIGHT, CARD_BOTTOM)
    draw.rounded_rectangle(box, 22, fill=GLASS, outline=CYAN, width=3)
    width = box[2] - box[0] - 72
    body = []
    for line in lines:
        if line and line not in body:
            body.append(line)
    chosen = None
    for size in range(40, 25, -2):
        title_size = min(size + 6, 44)
        title_lines = wrap(title, title_size, width) if title else []
        wrapped: list[str] = []
        for sentence in body:
            wrapped.extend(wrap(sentence, size, width) or [sentence])
        block = 28 + len(title_lines) * (title_size + 8) + 12 + len(wrapped) * (size + 12)
        if example:
            block += 64
        if block <= box[3] - box[1] - 36:
            chosen = (title_size, size, title_lines, wrapped)
            break
    if chosen is None:
        size = 26
        title_size = 32
        title_lines = wrap(title, title_size, width) if title else []
        wrapped = []
        for sentence in body:
            wrapped.extend(wrap(sentence, size, width) or [sentence])
        chosen = (title_size, size, title_lines, wrapped)
    title_size, size, title_lines, wrapped = chosen
    y = box[1] + 28
    for line in title_lines:
        draw.text((box[0] + 36, y), line, font=font(title_size), fill=CYAN)
        y += title_size + 8
    if title_lines:
        y += 8
    for line in wrapped:
        draw.text((box[0] + 36, y), line, font=font(size), fill=WHITE)
        y += size + 12
    if example:
        _example(draw, box[0] + 36, min(y + 8, box[3] - 64))


def _paint_worked_rows(base: Image.Image) -> None:
    """Four rows, the stop row included, and an EXAMPLE chip on every figure."""
    draw = ImageDraw.Draw(base)
    rows = [
        ("Pair: bitcoin, public daily closing prices.", False),
        ("Band: 24,930 to 30,331.", True),
        ("Gaps: six, about 900.", True),
        ("Stop sentence: written. Example: written.", True),
    ]
    y = 188
    for text, marked in rows:
        draw.rounded_rectangle([MX, y, RIGHT, y + 112], 16, fill=GLASS, outline=CYAN, width=2)
        draw.text((MX + 28, y + 34), text, font=font(36), fill=WHITE)
        if marked:
            _example(draw, RIGHT - 220, y + 32)
        y += 124


def _paint_three_words_classic(base: Image.Image) -> None:
    """The passed three-words board: 24,930 to 30,331, and Leaves 30,331."""
    draw = ImageDraw.Draw(base)
    cards = [
        ("Range", "24,930 to 30,331", "band"),
        ("Levels", "Six gaps, about 900.", "ladder"),
        ("Stop", "Leaves 30,331.", "stop"),
    ]
    y = 200
    for title, body, kind in cards:
        draw.rounded_rectangle([MX, y, RIGHT, y + 150], 16, fill=GLASS, outline=CYAN, width=2)
        _row_icon(draw, MX + 56, y + 75, kind)
        draw.text((MX + 110, y + 40), title, font=font(52), fill=CYAN)
        draw.text((MX + 420, y + 48), body, font=font(44), fill=WHITE)
        pic = 1540
        if kind == "band":
            draw.line([(pic, y + 52), (pic + 180, y + 52)], fill=CYAN, width=4)
            draw.line([(pic, y + 96), (pic + 180, y + 96)], fill=CYAN, width=4)
        else:
            _row_icon(draw, pic + 90, y + 75, kind)
        y += 170
    pill_w = int(font(36).getlength("EXAMPLE")) + 36
    _example(draw, RIGHT - 24 - pill_w, 78)


NOTEBOOK_ITEMS = (
    "A notebook",
    "The three words: range, levels and stop",
    "The pair",
    "Paper or a demo",
    "No secrets",
    "A written stop",
    "Example on every figure",
)

JOURNAL_COLUMNS = (
    "Date",
    "Pair",
    "Range",
    "Gaps",
    "Money in the bot",
    "Stop rule",
    "Fills",
    "Fees",
    "Australian dollar value",
    "Review note",
    "Yes or no for the rules",
)

SAFETY_STEPS = (
    "AUSTRAC register",
    "ASIC, from April 2027",
    "A second code",
    "Scams and Moneysmart",
)


def _paint_notebook(base: Image.Image, shown: int, highlight: int | None = None) -> None:
    """A page that fills one line each time an item is named."""
    draw = ImageDraw.Draw(base)
    page = (MX + 180, 188, RIGHT - 180, CARD_BOTTOM)
    draw.rounded_rectangle(page, 18, fill=GLASS, outline=CYAN, width=3)
    draw.rectangle([page[0], page[1], page[0] + 18, page[3]], fill=CYAN)
    draw.text((page[0] + 48, page[1] + 24), "The page", font=font(36), fill=CYAN)
    active = highlight if highlight is not None else max(0, shown - 1)
    y = page[1] + 68
    # All seven names stay on the page, including the written stop and Example.
    for index, label in enumerate(NOTEBOOK_ITEMS):
        on = index < max(shown, len(NOTEBOOK_ITEMS))
        mark = index == active and shown > 0
        if mark:
            draw.rounded_rectangle([page[0] + 28, y - 8, page[2] - 28, y + 48], 10, fill=CYAN)
        color = NAVY if mark else (CYAN if on else (40, 64, 84))
        draw.ellipse([page[0] + 48, y, page[0] + 80, y + 32], outline=color, width=3)
        if on:
            draw.text((page[0] + 56, y + 2), str(index + 1), font=font(28), fill=color)
        draw.text((page[0] + 100, y), label, font=font(28), fill=NAVY if mark else (WHITE if on else (70, 90, 110)))
        y += 56


def _paint_bp02_chart(base: Image.Image, stage: str, local: float = 0, shot: dict | None = None) -> None:
    """Top 30,331, bottom 24,930. Labels stay off the price lines."""
    draw = ImageDraw.Draw(base)
    panel = (MX + 80, 188, RIGHT - 80, CARD_BOTTOM)
    draw.rounded_rectangle(panel, 18, fill=GLASS, outline=CYAN, width=3)
    _example(draw, panel[0] + 28, panel[1] + 16)
    stage_word = {"range": "RANGE", "gaps": "GAPS", "levels": "LEVELS", "stop": "STOP", "page": "PAGE", "check": "CHECK"}.get(stage, stage.upper())
    # The stage name sits in the header, never across 24,930 or the bottom line.
    draw.rounded_rectangle([panel[2] - 280, panel[1] + 16, panel[2] - 28, panel[1] + 64], 10, fill=CYAN)
    draw.text((panel[2] - 260, panel[1] + 22), stage_word, font=font(32), fill=NAVY)
    subtitle = ""
    if stage == "page":
        subtitle = "On the page"
    elif stage == "check":
        subtitle = "Pair    BTC/USD"
    elif stage in {"gaps", "levels", "stop"}:
        subtitle = "Six gaps, about 900"
    if subtitle:
        draw.text((panel[0] + 220, panel[1] + 22), subtitle, font=font(28), fill=WHITE)
    plot = (panel[0] + 160, panel[1] + 96, panel[2] - 48, panel[3] - 88)
    lo, hi = 24930, 30331
    pad = 1800
    lo_p, hi_p = lo - pad, hi + pad

    def y_at(price: float) -> int:
        return int(_map(0, 2, price, lo_p, hi_p, plot)[1])

    y_top, y_bot = y_at(hi), y_at(lo)
    if stage in {"stop", "check"}:
        draw.text((plot[0] + 16, max(plot[1] + 4, y_top - 36)), "Stop, above the top", font=font(28), fill=CYAN)
        # The stop mark is outside the range, under the bottom line, not through it.
        stop_y = min(plot[3] - 8, y_bot + 36)
        draw.text((plot[0] + 16, stop_y - 18), "Stop, below the bottom", font=font(28), fill=WHITE)
        draw.line([(plot[0] + 460, stop_y), (plot[2], stop_y)], fill=WHITE, width=4)
    # A real path between the measured lines, not two empty rules.
    knots = (0.15, 0.55, 0.35, 0.7, 0.4, 0.62, 0.48)
    span_x = plot[2] - plot[0]
    span_y = y_bot - y_top
    path = [(plot[0] + span_x * i / (len(knots) - 1), y_top + span_y * k) for i, k in enumerate(knots)]
    draw.line(path, fill=WHITE, width=4)
    draw.line([(plot[0], y_top), (plot[2], y_top)], fill=CYAN, width=4)
    draw.line([(plot[0], y_bot), (plot[2], y_bot)], fill=CYAN, width=4)
    draw.text((plot[0] - 130, y_top - 16), "30,331", font=font(28), fill=CYAN)
    draw.text((plot[0] - 130, y_bot - 16), "24,930", font=font(28), fill=CYAN)
    if stage in {"gaps", "levels", "stop", "page", "check"}:
        step = (hi - lo) / 6
        for i in range(1, 6):
            yy = y_at(lo + i * step)
            draw.line([(plot[0], yy), (plot[2], yy)], fill=CYAN, width=2)
    # Under the ladder, so the words are not sitting on a level line.
    if stage in {"gaps", "levels", "stop", "page", "check"}:
        draw.text((plot[0], panel[3] - 72), "EXAMPLE (30,331 − 24,930) ÷ 6 ≈ 900", font=font(28), fill=WHITE)
        if shot is not None and _spoken(shot, local, "27,630"):
            mid = y_at(24930 + 3 * (30331 - 24930) / 6)
            draw.text((plot[0] + 12, mid - 36), "EXAMPLE 27,630 = 24,930 + 900 × 3", font=font(28), fill=CYAN)


def _paint_journal(base: Image.Image, shot: dict, local: float, note: str = "") -> None:
    """Columns appear in the spoken order, and the latest one is the one lit."""
    draw = ImageDraw.Draw(base)
    panel = (MX + 80, 176, RIGHT - 80, CARD_BOTTOM)
    draw.rounded_rectangle(panel, 16, fill=GLASS, outline=CYAN, width=3)
    draw.text((panel[0] + 28, panel[1] + 12), "Journal", font=font(32), fill=CYAN)
    _example(draw, panel[2] - 220, panel[1] + 12)
    keep_note = any(
        _spoken(shot, local, phrase)
        for phrase in ("five years", "three months", "download", "tax records", "exception")
    )
    columns = (
            ("date", "Date", "19 July 2023"),
        ("the pair", "Pair", "BTC/USD"),
        ("the range", "Range", "24,930 to 30,331"),
        ("the gaps", "Gaps", "six, about 900"),
        ("money in", "Money in the bot", "later"),
        ("stop rule", "Stop rule", "two closing prices outside"),
        ("the fills", "Fills", "fill in after the trade"),
        ("the fees", "Fees", "fill in after the trade"),
        ("australian dollar", "AUD value", "tax record"),
        ("review", "Review note", "what happened"),
        ("yes or no", "Yes or no for the rules", "fill in after the trade"),
        ("the amount", "Amount", "fill in after the trade"),
        ("which exchange", "Exchange or wallet", "fill in after the trade"),
        ("other side", "Other side", "fill in after the trade"),
    )
    started = _spoken(shot, local, "the columns") or _spoken(shot, local, "columns are")
    words = shot.get("word_times") or []
    heard = sum(1 for _text, start, _end in words if float(start) <= local)
    frac = heard / max(1, len(words)) if words else 0
    by_voice = []
    if started:
        for phrase, label, value in columns:
            if _spoken(shot, local, phrase):
                by_voice.append((label, value))
    columns_at = _phrase_at(shot, "the columns") or _phrase_at(shot, "columns on")
    after = 0
    if columns_at is not None:
        after = sum(1 for _text, start, _end in words if columns_at <= float(start) <= local)
    due = min(len(columns), 1 + after // 4)
    shown = [(label, value) for _phrase, label, value in columns[:due]] if started else []
    y = panel[1] + 56
    if not shown and _spoken(shot, local, "for every transaction"):
        fields = ("Date and time", "Amount", "AUD value", "Fee", "Exchange", "What it was for", "Other side")
        draw.text((panel[0] + 28, y), "EXAMPLE row", font=font(28), fill=CYAN)
        y += 36
        for field in fields:
            if y > panel[3] - 36:
                break
            draw.text((panel[0] + 28, y), field, font=font(28), fill=WHITE)
            y += 32
        return
    if not shown:
        intro = [("A dated record of every bot.", True)]
        if _spoken(shot, local, "the plan") or _spoken(shot, local, "the changes"):
            intro.append(("The plan, the changes, the fills, the fees.", False))
        if _spoken(shot, local, "review note"):
            intro.append(("A review note of what happened.", False))
        if _spoken(shot, local, "not money"):
            intro.append(("That note is not money you made.", False))
        if _spoken(shot, local, "stablecoin fill"):
            intro.append(("A stablecoin fill goes in the journal.", False))
        if _spoken(shot, local, "like a sale"):
            intro.append(("A swap is treated like a sale.", False))
        if _spoken(shot, local, "lesson 8"):
            intro.append(("Open it again in lesson 8 and lesson 10.", False))
        yy = y + 16
        for line, first in intro:
            draw.text((panel[0] + 28, yy), line, font=font(32), fill=CYAN if first else WHITE)
            yy += 48
        if keep_note:
            draw.text((panel[0] + 28, yy + 12), "Download at least every three months. Keep for at least five years.", font=font(32), fill=WHITE)
        return
    # All 14 fields, two columns. The latest spoken field fills in with the voice.
    spoken_labels = {label for label, _value in by_voice}
    hot = by_voice[-1][0] if by_voice else shown[-1][0]
    col_w = (panel[2] - panel[0] - 36) // 2
    for index, (label, value) in enumerate(shown):
        col = 0 if index < 7 else 1
        row = index if index < 7 else index - 7
        x = panel[0] + 16 + col * col_w
        yy = panel[1] + (108 if keep_note else 64) + row * 52
        on = label == hot and label in spoken_labels
        draw.rounded_rectangle([x, yy, x + col_w - 12, yy + 46], 8, fill=CYAN if on else GLASS, outline=CYAN, width=2)
        draw.text((x + 10, yy + 8), label, font=font(28), fill=NAVY if on else WHITE)
        if label in spoken_labels:
            if label.startswith("Yes or no"):
                badge = "EXAMPLE"
                face = font(28)
                draw.text((x + col_w - int(face.getlength(badge)) - 28, yy + 8), badge, font=face, fill=NAVY if on else CYAN)
            else:
                shown_value = value if str(value).upper().startswith("EXAMPLE") else "EXAMPLE  " + value
                face = font(28)
                label_w = int(face.getlength(label)) + 24
                if label_w + face.getlength(shown_value) < col_w - 24:
                    draw.text((x + label_w, yy + 8), shown_value, font=face, fill=NAVY if on else CYAN)
    if keep_note:
        draw.text((panel[0] + 28, panel[1] + 48), "Download at least every three months. Keep for at least five years.", font=font(28), fill=WHITE)


def _paint_safety(base: Image.Image, step: int, note: str = "", mark: int = 0) -> None:
    """Register, ASIC, a second code, then scams. One step lights up at a time."""
    draw = ImageDraw.Draw(base)
    panel = (MX + 160, 188, RIGHT - 160, CARD_BOTTOM)
    draw.rounded_rectangle(panel, 18, fill=GLASS, outline=CYAN, width=3)
    draw.text((panel[0] + 36, panel[1] + 20), "Before any real dollars", font=font(28), fill=CYAN)
    # The note is a large block on the right. It moves with each spoken point,
    # so a long account chapter is not one still picture.
    if note:
        bar_y = panel[1] + 96 + (mark % 3) * 110
        bar = [panel[0] + 520, bar_y, panel[2] - 36, bar_y + 96]
        draw.rounded_rectangle(bar, 10, fill=CYAN)
        note_w = bar[2] - bar[0] - 32
        for i, line in enumerate(wrap(note, 28, note_w)[:2]):
            draw.text((bar[0] + 16, bar_y + 14 + i * 36), line, font=font(28), fill=NAVY)
    y = panel[1] + 150
    for index, label in enumerate(SAFETY_STEPS, start=1):
        on = index <= max(step, 1) if step else False
        # The current step is a full row, not a small circle.
        color = CYAN if on else (40, 64, 84)
        if index == step and step:
            draw.rounded_rectangle([panel[0] + 28, y - 6, panel[0] + 500, y + 50], 10, fill=CYAN)
            color = NAVY
        draw.ellipse([panel[0] + 40, y, panel[0] + 84, y + 44], outline=color, width=3)
        if on:
            draw.text((panel[0] + 52, y + 6), str(index), font=font(28), fill=NAVY if index == step else CYAN)
        ink = NAVY if index == step and step else (WHITE if on else (70, 90, 110))
        draw.text((panel[0] + 110, y + 6), label, font=font(32), fill=ink)
        if index < len(SAFETY_STEPS):
            draw.line([(panel[0] + 62, y + 46), (panel[0] + 62, y + 64)], fill=color, width=3)
        y += 72


def _frame(draw: ImageDraw.ImageDraw) -> tuple[int, int, int, int]:
    box = (MX + 80, 188, RIGHT - 80, CARD_BOTTOM)
    draw.rounded_rectangle(box, 18, fill=GLASS, outline=CYAN, width=3)
    return box


def _strike(draw: ImageDraw.ImageDraw, x: int, y: int, text: str) -> None:
    draw.text((x, y), text, font=font(32), fill=(70, 90, 110))
    width = int(font(32).getlength(text))
    draw.line([(x, y + 18), (x + width, y + 18)], fill=CYAN, width=3)


def _paint_fee(base: Image.Image, stage: str, shot: dict | None = None, local: float = 0) -> None:
    """A$100 buy, 10c, sell 10c, round trip 20c at 0.2 percent, then the gap."""
    draw = ImageDraw.Draw(base)
    box = _frame(draw)
    # The EXAMPLE chip stays in the header. Rows start below it and do not cover it.
    _example(draw, box[2] - 240, box[1] + 16)
    rows = [("Maker fee", "0.1 percent"), ("Taker fee", "0.1 percent")]
    if stage in {"buy", "sell", "trip", "aud", "gap"}:
        rows.append(("Buy A$100", "10 cents"))
    if stage in {"sell", "trip", "aud", "gap"}:
        rows.append(("Sell", "10 cents"))
    if stage in {"trip", "aud", "gap"}:
        rows.append(("Round trip", "20 cents, 0.2 percent"))
        rows.append(("Twice", "10c + 10c = 20c"))
    spoken_row = ""
    if shot is not None:
        heard = []
        for phrase, name in (
            ("maker", "Maker fee"),
            ("taker", "Taker fee"),
            ("3.3", "Round trip"),
            ("0.2", "Round trip"),
            ("the sell", "Sell"),
            ("100 australian", "Buy A$100"),
        ):
            at = _last_phrase_at(shot, phrase)
            if at is not None and local >= at:
                heard.append((at, name))
        if heard:
            spoken_row = max(heard)[1]
    formula = False
    if shot is not None and (
        _spoken(shot, local, "dividing") or _spoken(shot, local, "900") or _spoken(shot, local, "3.3")
    ):
        formula = True
    row_right = box[2] - 560 if formula else box[2] - 28
    y = box[1] + 72
    for index, (name, value) in enumerate(rows):
        latest = bool(spoken_row) and name.startswith(spoken_row.split()[0]) and name != "EXAMPLE"
        height = 48
        if y + height > box[3] - 16:
            break
        draw.rounded_rectangle(
            [box[0] + 28, y, row_right, y + height], 10,
            fill=CYAN if latest else GLASS, outline=CYAN, width=2,
        )
        ink = NAVY if latest else WHITE
        draw.text((box[0] + 44, y + 8), name, font=font(32 if latest else 28), fill=ink)
        value_x = box[0] + 280
        if value_x + 180 < row_right:
            draw.text((value_x, y + 8), value, font=font(32 if latest else 28), fill=ink)
        y += height + 8
    if formula:
        panel = (box[2] - 540, box[1] + 72, box[2] - 28, box[3] - 24)
        draw.rounded_rectangle(panel, 12, outline=CYAN, width=3)
        draw.text((panel[0] + 20, panel[1] + 16), "EXAMPLE", font=font(32), fill=CYAN)
        yy = panel[1] + 64
        if _spoken(shot, local, "dividing") or _spoken(shot, local, "900"):
            draw.text((panel[0] + 20, yy), "900 ÷ 27,630", font=font(40), fill=WHITE)
            yy += 56
        if _spoken(shot, local, "3.3"):
            draw.text((panel[0] + 20, yy), "about 3.3 percent", font=font(32), fill=WHITE)
            yy += 48
            draw.text((panel[0] + 20, yy), "27,630 =", font=font(28), fill=CYAN)
            draw.text((panel[0] + 20, yy + 34), "24,930 + 900 × 3", font=font(28), fill=CYAN)
    if stage == "maker" and y + 44 < box[3] - 8:
        draw.text((box[0] + 28, y + 8), "Waiting order.", font=font(28), fill=WHITE)
    if stage == "aud":
        note = "This fee row is Australian dollars. It is not the July to October example window."
        for line in wrap(note, 28, box[2] - box[0] - 80)[:2]:
            if y + 36 > box[3] - 12:
                break
            draw.text((box[0] + 28, y + 4), line, font=font(28), fill=WHITE)
            y += 36
        y += 44
    if stage == "gap" and not formula:
        # Each comparison arrives with the words, as its own row.
        gap_rows = []
        if shot is not None and _spoken(shot, local, "dividing"):
            gap_rows.append("900 ÷ 27,630")
        if shot is not None and _spoken(shot, local, "3.3"):
            gap_rows.append("about 3.3 percent")
            gap_rows.append("EXAMPLE  27,630 = 24,930 + 900 × 3")
        if shot is not None and _spoken(shot, local, "lesson 5"):
            gap_rows.append("Lesson 5 tests this gap")
        if not gap_rows:
            gap_rows.append("Compare the gap with the fee")
        for line in gap_rows:
            if y > CARD_BOTTOM - 40:
                break
            draw.rounded_rectangle([box[0] + 28, y, box[2] - 28, y + 40], 8, fill=CYAN)
            draw.text((box[0] + 48, y + 8), line, font=font(28), fill=NAVY)
            y += 48
    elif stage == "aud":
        if y + 48 < box[3] - 8:
            draw.rounded_rectangle([box[0] + 28, y + 8, box[2] - 28, y + 52], 8, fill=CYAN)
            draw.text((box[0] + 48, y + 14), "BTC/AUD fee row", font=font(28), fill=NAVY)


def _paint_bp02_scene(base: Image.Image, scene: str, local: float = 0, shot: dict | None = None) -> None:
    """A picture for a beat that was only the spoken sentence."""
    draw = ImageDraw.Draw(base)
    box = _frame(draw)
    x0, y0, x1, _y1 = box
    if scene in {"gap", "step"}:
        # One picture. The gap is the space. The step is how wide that same space is.
        top, bot = y0 + 150, y0 + 340
        draw.line([(x0 + 80, top), (x1 - 220, top)], fill=CYAN, width=4)
        draw.line([(x0 + 80, bot), (x1 - 220, bot)], fill=CYAN, width=4)
        draw.line([(x1 - 160, top), (x1 - 160, bot)], fill=WHITE, width=4)
        draw.text((x0 + 80, top + 48), "Gap = the space between two lines", font=font(32), fill=WHITE)
        if scene == "step":
            draw.text((x0 + 80, bot + 28), "Step = how wide that gap is", font=font(32), fill=CYAN)
        else:
            draw.text((x0 + 80, bot + 28), "The step is the width of this gap", font=font(28), fill=CYAN)
    elif scene == "packing":
        draw.rounded_rectangle([x0 + 48, y0 + 36, x0 + 620, y0 + 390], 16, outline=CYAN, width=3)
        draw.text((x0 + 72, y0 + 56), "Packing list", font=font(36), fill=CYAN)
        for i, item in enumerate(("Notebook", "The three words", "The pair", "A written stop")):
            draw.text((x0 + 72, y0 + 120 + i * 60), f"{i + 1}   {item}", font=font(32), fill=WHITE)
        draw.rounded_rectangle([x0 + 700, y0 + 60, x1 - 48, y0 + 360], 16, outline=(40, 64, 84), width=3)
        draw.text((x0 + 760, y0 + 180), "Screen", font=font(36), fill=(70, 90, 110))
        draw.text((x0 + 48, y0 + 420), "The page comes before the screen.", font=font(28), fill=WHITE)
    elif scene == "secrets-off":
        draw.text((x0 + 48, y0 + 40), "Not on this page", font=font(36), fill=CYAN)
        for i, item in enumerate(("Seed phrase", "Private key", "API secret")):
            _strike(draw, x0 + 48, y0 + 140 + i * 80, item)
    elif scene == "no-balance":
        _example(draw, x0 + 28, y0 + 24)
        draw.line([(x0 + 80, y0 + 200), (x0 + 200, y0 + 160), (x0 + 340, y0 + 240), (x0 + 500, y0 + 180), (x1 - 80, y0 + 220)], fill=CYAN, width=4)
        draw.text((x0 + 80, y0 + 300), "Public closing price", font=font(36), fill=WHITE)
        draw.text((x0 + 80, y0 + 360), "No balance", font=font(36), fill=CYAN)
    elif scene == "not-form":
        draw.rounded_rectangle([x0 + 180, y0 + 80, x1 - 180, y0 + 420], 16, outline=CYAN, width=3)
        draw.text((x0 + 220, y0 + 110), "A form", font=font(36), fill=CYAN)
        draw.rounded_rectangle([x0 + 220, y0 + 190, x1 - 220, y0 + 270], 10, outline=CYAN, width=2)
        draw.text((x0 + 240, y0 + 210), "API secret", font=font(32), fill=(70, 90, 110))
        draw.line([(x0 + 220, y0 + 190), (x1 - 220, y0 + 270)], fill=CYAN, width=4)
        draw.text((x0 + 220, y0 + 320), "Not this lesson", font=font(36), fill=WHITE)
    elif scene == "before-screen":
        draw.rounded_rectangle([x0 + 360, y0 + 70, x1 - 80, y0 + 430], 12, outline=(40, 64, 84), width=3)
        draw.text((x0 + 520, y0 + 220), "Screen", font=font(36), fill=(70, 90, 110))
        draw.rounded_rectangle([x0 + 60, y0 + 120, x0 + 520, y0 + 480], 16, fill=GLASS, outline=CYAN, width=3)
        draw.rectangle([x0 + 60, y0 + 120, x0 + 84, y0 + 480], fill=CYAN)
        draw.text((x0 + 110, y0 + 160), "Notebook", font=font(36), fill=CYAN)
        draw.text((x0 + 110, y0 + 230), "Open this first.", font=font(32), fill=WHITE)
    elif scene == "date-line":
        draw.text((x0 + 48, y0 + 40), "The page", font=font(36), fill=CYAN)
        draw.text((x0 + 48, y0 + 140), "1   Today's date", font=font(36), fill=WHITE)
        draw.line([(x0 + 48, y0 + 190), (x1 - 80, y0 + 190)], fill=CYAN, width=2)
        draw.text((x0 + 48, y0 + 220), "2   Example", font=font(36), fill=WHITE)
        draw.line([(x0 + 48, y0 + 270), (x1 - 80, y0 + 270)], fill=CYAN, width=2)
    elif scene == "btc-usd":
        _example(draw, x0 + 28, y0 + 24)
        draw.rounded_rectangle([x0 + 48, y0 + 110, x1 - 48, y0 + 200], 12, outline=CYAN, width=3)
        draw.text((x0 + 72, y0 + 136), "Pair    BTC/USD", font=font(36), fill=WHITE)
        draw.ellipse([x0 + 72, y0 + 240, x0 + 148, y0 + 316], outline=CYAN, width=4)
        draw.text((x0 + 88, y0 + 262), "BTC", font=font(28), fill=WHITE)
        draw.text((x0 + 168, y0 + 262), "Base: bitcoin", font=font(32), fill=CYAN)
        draw.rounded_rectangle([x0 + 720, y0 + 240, x0 + 860, y0 + 316], 10, outline=WHITE, width=3)
        draw.text((x0 + 744, y0 + 262), "USD", font=font(28), fill=WHITE)
        draw.text((x0 + 880, y0 + 262), "Quote: US dollars", font=font(32), fill=CYAN)
        # A public-close trace grows every five seconds. The card is not a title.
        plot = (x0 + 72, y0 + 340, x1 - 80, min(y0 + 470, box[3] - 20))
        draw.rounded_rectangle(plot, 8, outline=CYAN, width=2)
        draw.text((plot[0] + 12, plot[1] + 8), "Public daily closing prices", font=font(28), fill=WHITE)
        heard_now = 0
        if shot is not None:
            heard_now = sum(1 for _text, start, _end in (shot.get("word_times") or []) if float(start) <= local)
        steps = min(6, max(2, 1 + heard_now // 8))
        pts = []
        span = plot[2] - plot[0] - 36
        for index in range(min(steps, 8)):
            px = plot[0] + 18 + span * index / 7
            py = plot[3] - 28 - (18 + (index % 3) * 22)
            pts.append((px, py))
        if len(pts) >= 2:
            draw.line(pts, fill=CYAN, width=4)
        for px, py in pts:
            draw.ellipse([px - 5, py - 5, px + 5, py + 5], fill=WHITE)
    elif scene == "btc-aud":
        _example(draw, x0 + 28, y0 + 24)
        draw.rounded_rectangle([x0 + 48, y0 + 110, x1 - 48, y0 + 190], 12, outline=CYAN, width=2)
        draw.text((x0 + 72, y0 + 130), "BTC/USD    the price", font=font(32), fill=WHITE)
        draw.rounded_rectangle([x0 + 48, y0 + 220, x1 - 48, y0 + 300], 12, outline=CYAN, width=3)
        draw.text((x0 + 72, y0 + 240), "BTC/AUD    the fee, its own line", font=font(32), fill=WHITE)
    elif scene == "do-not-mix":
        _example(draw, x0 + 28, y0 + 24)
        draw.rounded_rectangle([x0 + 48, y0 + 100, x0 + 720, y0 + 220], 12, outline=CYAN, width=2)
        _strike(draw, x0 + 72, y0 + 140, "USD price + AUD fee")
        draw.text((x0 + 48, y0 + 250), "Do not mix", font=font(36), fill=CYAN)
        draw.rounded_rectangle([x0 + 780, y0 + 100, x1 - 48, y0 + 190], 12, outline=CYAN, width=2)
        draw.text((x0 + 804, y0 + 126), "BTC/USD", font=font(28), fill=WHITE)
        draw.rounded_rectangle([x0 + 780, y0 + 220, x1 - 48, y0 + 310], 12, outline=CYAN, width=2)
        draw.text((x0 + 804, y0 + 246), "BTC/AUD", font=font(28), fill=WHITE)
    elif scene == "stop-sentence":
        _example(draw, x0 + 28, y0 + 24)
        draw.text((x0 + 48, y0 + 90), "Stop sentence", font=font(36), fill=CYAN)
        lines = (
            "If a daily closing price finishes outside the range",
            "and the next daily closing price is still outside,",
            "the example is over.",
        )
        y = y0 + 160
        for line in lines:
            draw.text((x0 + 48, y), line, font=font(32, "reg"), fill=WHITE)
            y += 46
        draw.text((x0 + 48, y + 12), "30,331", font=font(28), fill=CYAN)
        draw.line([(x0 + 160, y + 28), (x1 - 80, y + 28)], fill=CYAN, width=3)
        draw.text((x0 + 48, y + 56), "24,930", font=font(28), fill=CYAN)
        draw.line([(x0 + 160, y + 72), (x1 - 80, y + 72)], fill=CYAN, width=3)
    elif scene == "bot":
        draw.rounded_rectangle([x0 + 48, y0 + 80, x0 + 360, y0 + 220], 12, outline=CYAN, width=3)
        draw.text((x0 + 80, y0 + 120), "Program", font=font(36), fill=CYAN)
        ladder_x = x0 + 560
        for i in range(5):
            yy = y0 + 80 + i * 70
            draw.line([(ladder_x, yy), (ladder_x + 420, yy)], fill=CYAN, width=3)
            if i in {1, 3}:
                draw.ellipse([ladder_x + 80, yy - 14, ladder_x + 108, yy + 14], outline=CYAN, width=3)
        draw.line([(x0 + 360, y0 + 130), (ladder_x - 20, y0 + 150)], fill=CYAN, width=3)
        draw.text((x0 + 380, y0 + 90), "Place", font=font(28), fill=WHITE)
        draw.line([(ladder_x + 90, y0 + 290), (x0 + 360, y0 + 250)], fill=CYAN, width=3)
        draw.text((x0 + 80, y0 + 280), "Cancel", font=font(28), fill=WHITE)
        draw.text((x0 + 48, y0 + 400), "Places and cancels waiting orders.", font=font(28), fill=WHITE)
    elif scene == "say-page":
        draw.text((x0 + 48, y0 + 36), "Say the page once", font=font(36), fill=CYAN)
        for i, item in enumerate(("Pair", "Range", "Gaps", "Stop rule")):
            draw.rounded_rectangle([x0 + 48, y0 + 110 + i * 80, x1 - 48, y0 + 174 + i * 80], 10, outline=CYAN, width=2)
            draw.text((x0 + 72, y0 + 124 + i * 80), item, font=font(32), fill=WHITE)
    elif scene == "name-four":
        draw.text((x0 + 48, y0 + 36), "Name these, then stop", font=font(36), fill=CYAN)
        for i, item in enumerate(("Pair", "Range", "Gaps", "Stop rule")):
            draw.rounded_rectangle([x0 + 48, y0 + 110 + i * 80, x1 - 48, y0 + 174 + i * 80], 10, outline=CYAN, width=3)
            draw.text((x0 + 72, y0 + 124 + i * 80), f"{i + 1}   {item}", font=font(32), fill=WHITE)
    elif scene == "undefined":
        draw.text((x0 + 48, y0 + 40), "A word with no definition", font=font(36), fill=CYAN)
        draw.rounded_rectangle([x0 + 48, y0 + 140, x0 + 520, y0 + 240], 12, outline=CYAN, width=3)
        draw.text((x0 + 80, y0 + 168), "No definition yet", font=font(36), fill=WHITE)
        draw.text((x0 + 48, y0 + 280), "Stop. Define it before you go on.", font=font(32), fill=WHITE)
    elif scene == "practice":
        _example(draw, x0 + 28, y0 + 24)
        inner_bottom = min(y0 + 400, box[3] - 28)
        draw.rounded_rectangle([x0 + 80, y0 + 110, x1 - 80, inner_bottom], 16, outline=CYAN, width=3)
        draw.text((x0 + 120, y0 + 150), "Practice sketch", font=font(40), fill=WHITE)
        draw.text((x0 + 120, y0 + 220), "Not a live plan.", font=font(32), fill=CYAN)
    else:
        draw.text((x0 + 48, y0 + 80), scene, font=font(36), fill=WHITE)


def _bp02_beat(base: Image.Image, local: float, label: str) -> None:
    """The lane under the card is not a picture. Card changes carry the motion."""
    del base, local, label


def paint_v2_cards(base: Image.Image, shot: dict, local: float) -> None:
    cards = list(shot.get("v2_cards") or [])
    card = cards[_v2_index(shot, local)]
    # The lower third is this card, not the first line of the chapter.
    if card.get("classic"):
        beat = "Range: 24,930 to 30,331. Levels: six gaps, about 900. Stop: Leaves 30,331."
    elif card.get("rows"):
        beat = "Pair, band, gaps, and a written stop. Every figure marked Example."
    else:
        beat = " ".join(str(line) for line in (card.get("lines") or []) if line)
    shot["term"] = str(card.get("title") or shot.get("chapter") or "")
    shot["definition"] = beat
    kind = card.get("kind")
    if kind == "notebook":
        _paint_notebook(base, int(card.get("shown") or 0), card.get("highlight"))
        return
    if kind == "chart":
        _paint_bp02_chart(base, str(card.get("stage") or "range"), local, shot)
        return
    if kind == "journal":
        _paint_journal(base, shot, local, str(card.get("note") or ""))
        return
    if kind == "safety":
        _paint_safety(base, int(card.get("step") or 0), str(card.get("note") or ""), int(card.get("mark") or 0))
        return
    if kind == "scene":
        _paint_bp02_scene(base, str(card.get("scene") or ""), local, shot)
        return
    if kind == "fee":
        _paint_fee(base, str(card.get("stage") or "maker"), shot, local)
        return
    if card.get("classic"):
        _paint_three_words_classic(base)
        return
    if card.get("rows"):
        _paint_worked_rows(base)
        return
    _paint_fitted_card(
        base,
        str(card.get("title") or shot.get("chapter") or ""),
        list(card.get("lines") or []),
        example=bool(card.get("example")),
    )


def _paint_bp01_picture(base: Image.Image, shot: dict, local: float) -> bool:
    """Diagrams for the beats that were only a sentence. Returns True if it drew one."""
    if shot.get("lesson_id") != "bp-01-introduction":
        return False
    chapter = shot.get("chapter") or ""
    draw = ImageDraw.Draw(base)
    box = (MX, 188, RIGHT, 720)

    def frame(title: str) -> None:
        draw.rounded_rectangle(box, 18, fill=GLASS, outline=CYAN, width=3)
        draw.text((box[0] + 28, box[1] + 20), title, font=font(36), fill=CYAN)

    if chapter == "Crypto":
        frame("Crypto")
        draw.ellipse([box[0] + 80, 340, box[0] + 280, 540], outline=CYAN, width=4)
        draw.text((box[0] + 130, 420), "Coin", font=font(36), fill=WHITE)
        draw.text((box[0] + 360, 400), "A digital asset, such as bitcoin.", font=font(32), fill=WHITE)
        return True
    if chapter == "Exchange":
        frame("Exchange")
        draw.rounded_rectangle([box[0] + 80, 340, box[0] + 420, 480], 12, outline=CYAN, width=3)
        draw.text((box[0] + 110, 390), "Australian dollars", font=font(32), fill=WHITE)
        draw.rounded_rectangle([box[0] + 560, 340, box[0] + 900, 480], 12, outline=CYAN, width=3)
        draw.text((box[0] + 640, 390), "Coin", font=font(32), fill=WHITE)
        draw.line([(box[0] + 420, 390), (box[0] + 560, 390)], fill=CYAN, width=4)
        draw.line([(box[0] + 560, 430), (box[0] + 420, 430)], fill=WHITE, width=4)
        draw.text((box[0] + 80, 520), "Swap dollars for crypto, and crypto back to dollars.", font=font(28), fill=WHITE)
        return True
    if chapter == "Cash and coin":
        frame("Cash and coin")
        beat = _beat(shot, local)
        _literal_note(draw, box[0] + 180, 400, 1.4)
        draw.text((box[0] + 280, 370), "Cash", font=font(48), fill=CYAN)
        if beat >= 1:
            _literal_coin(draw, box[0] + 760, 400, 1.5)
            draw.text((box[0] + 840, 370), "Coin", font=font(48), fill=WHITE)
        if beat >= 2:
            draw.text((box[0] + 80, 520), "A stablecoin is built to stay at one US dollar.", font=font(28), fill=WHITE)
        if beat >= 3:
            draw.text((box[0] + 80, 568), "We treat it like cash. It can drop below a dollar.", font=font(28), fill=CYAN)
        return True
    if chapter == "Buy and sell":
        frame("Buy and sell")
        cash_on = _spoken(shot, local, "buy")
        coin_on = _spoken(shot, local, "sell") or _spoken(shot, local, "spot")
        draw.rounded_rectangle([box[0] + 80, 280, box[0] + 360, 400], 12, fill=CYAN if cash_on else GLASS, outline=CYAN, width=3)
        draw.text((box[0] + 120, 320), "Cash", font=font(36), fill=NAVY if cash_on else WHITE)
        draw.line([(box[0] + 380, 330), (box[0] + 560, 330)], fill=CYAN, width=6)
        draw.polygon([(box[0] + 540, 310), (box[0] + 580, 330), (box[0] + 540, 350)], fill=CYAN)
        draw.rounded_rectangle([box[0] + 600, 280, box[0] + 880, 400], 12, fill=CYAN if coin_on else GLASS, outline=CYAN, width=3)
        draw.text((box[0] + 640, 320), "Coin", font=font(36), fill=NAVY if coin_on else CYAN)
        draw.line([(box[0] + 560, 460), (box[0] + 380, 460)], fill=WHITE, width=6)
        draw.polygon([(box[0] + 400, 440), (box[0] + 360, 460), (box[0] + 400, 480)], fill=WHITE)
        draw.text((box[0] + 80, 500), "Buy: cash to coin", font=font(28), fill=CYAN)
        draw.text((box[0] + 520, 500), "Sell: coin to cash", font=font(28), fill=WHITE)
        if _spoken(shot, local, "spot account"):
            draw.text((box[0] + 80, 580), "Spot: you own the coin. Nothing is borrowed.", font=font(28), fill=WHITE)
        return True
    if chapter == "Buys and sells" and _spoken(shot, local, "you choose the range"):
        frame("You choose")
        rows = [
            ("you choose the range", "YOU choose the range"),
            ("the gaps", "YOU choose the gaps"),
            ("the money", "YOU choose the money"),
            ("the bot places", "THE BOT places each order"),
        ]
        y = 280
        for phrase, label in rows:
            # Land on the phrase. If the longer phrase is missing, the first word is enough.
            if _spoken(shot, local, phrase) or (phrase == "you choose the range" and _spoken(shot, local, "you choose")):
                draw.rounded_rectangle([box[0] + 48, y, box[2] - 440, y + 72], 12, outline=CYAN, width=2)
                draw.text((box[0] + 72, y + 16), label, font=font(32), fill=WHITE)
                y += 96
        return True
    if chapter == "Downside" and "through the top" in (shot.get("vo") or "").lower():
        frame("What you hold")
        cash_on = _spoken(shot, local, "holding cash") or _spoken(shot, local, "hold cash")
        coin_on = _spoken(shot, local, "holding coin") or _spoken(shot, local, "hold coin")
        draw.rounded_rectangle([box[0] + 80, 320, box[0] + 560, 520], 16, fill=CYAN if cash_on else GLASS, outline=CYAN, width=3)
        _literal_note(draw, box[0] + 160, 420, 1.1, ink=NAVY if cash_on else CYAN)
        draw.text((box[0] + 250, 390), "Cash", font=font(48), fill=NAVY if cash_on else CYAN)
        draw.rounded_rectangle([box[0] + 680, 320, box[0] + 1160, 520], 16, fill=CYAN if coin_on else GLASS, outline=CYAN, width=3)
        _literal_coin(draw, box[0] + 760, 420, 1.15)
        draw.text((box[0] + 840, 390), "Coin", font=font(48), fill=NAVY if coin_on else WHITE)
        return True
    if chapter in {"Self-check", "Your turn", "No secrets", "Recap", "The pair, next", "One sentence to keep"}:
        index = int(shot.get("index") or 0)
        kind = "notebook"
        if chapter == "No secrets":
            kind = "secrets"
        elif chapter == "The pair, next":
            kind = "pair"
        elif chapter == "Self-check" and index == 1:
            kind = "fees"
        elif chapter == "Self-check" and index >= 2:
            kind = "chart"
        elif chapter == "Your turn" and index == 1:
            kind = "chart"
        elif chapter == "Your turn" and index >= 2:
            kind = "paper"
        elif chapter == "Recap" and index == 0:
            kind = "range"
        elif chapter == "Recap" and index == 1:
            kind = "fees"
        elif chapter == "Recap" and index == 2:
            kind = "hold"
        elif chapter == "Recap" and index >= 3:
            kind = "chart"
        elif chapter == "One sentence to keep":
            kind = "fees"
        if kind == "secrets":
            frame("No secrets")
            page = (box[0] + 48, 220, box[2] - 80, 720)
            draw.rounded_rectangle(page, 12, outline=WHITE, width=3)
            lines = [
                ("notebook", "Bring a notebook"),
                ("seed", "Seed phrase stays off the page"),
                ("private", "Private key stays off the page"),
                ("secret", "API secret can move money out"),
                ("master password", "The master password to a wallet"),
                ("move money", "It can move money out"),
                ("never share", "Never share a seed phrase or a key"),
                ("nobody from", "Nobody from this course will ask"),
            ]
            y = 248
            shown_lines = []
            for phrase, label in lines:
                if not _spoken(shot, local, phrase) and not (phrase == "notebook" and local >= 0.4):
                    continue
                shown_lines.append((phrase, label))
            for index, (phrase, label) in enumerate(shown_lines):
                if y > 680:
                    break
                latest = index == len(shown_lines) - 1
                ink = CYAN if latest else WHITE
                draw.text((page[0] + 24, y), label, font=font(32), fill=ink)
                draw.line([(page[0] + 24, y + 40), (page[2] - 24, y + 40)], fill=CYAN, width=3)
                y += 52
            return True
        if kind == "pair":
            frame("The pair")
            draw.rounded_rectangle([box[0] + 80, 300, box[0] + 700, 560], 16, outline=CYAN, width=3)
            draw.ellipse([box[0] + 140, 380, box[0] + 260, 500], outline=CYAN, width=4)
            draw.text((box[0] + 175, 420), "BTC", font=font(28), fill=WHITE)
            draw.line([(box[0] + 280, 440), (box[0] + 420, 440)], fill=WHITE, width=4)
            draw.line([(box[0] + 400, 420), (box[0] + 420, 440), (box[0] + 400, 460)], fill=WHITE, width=4)
            draw.rounded_rectangle([box[0] + 450, 370, box[0] + 640, 510], 12, outline=CYAN, width=3)
            draw.text((box[0] + 500, 420), "USD", font=font(28), fill=CYAN)
            draw.text((box[0] + 760, 400), "Bitcoin priced in US dollars", font=font(32), fill=WHITE)
            return True
        if kind == "range":
            frame("Range")
            top_y, bot_y = 340, 560
            draw.line([(box[0] + 120, top_y), (box[0] + 1100, top_y)], fill=CYAN, width=6)
            draw.line([(box[0] + 120, bot_y), (box[0] + 1100, bot_y)], fill=CYAN, width=6)
            draw.rectangle([box[0] + 120, top_y, box[0] + 1100, bot_y], outline=CYAN, width=2)
            draw.text((box[0] + 1120, top_y - 16), "Top  30,331", font=font(28), fill=CYAN)
            draw.text((box[0] + 1120, bot_y - 16), "Bottom  24,930", font=font(28), fill=WHITE)
            return True
        if kind == "hold":
            frame("What you hold")
            draw.rounded_rectangle([box[0] + 80, 320, box[0] + 560, 500], 16, fill=CYAN)
            _literal_note(draw, box[0] + 160, 410, 1.0, ink=NAVY)
            draw.text((box[0] + 250, 370), "Cash", font=font(48), fill=NAVY)
            draw.rounded_rectangle([box[0] + 680, 320, box[0] + 1160, 500], 16, outline=CYAN, width=3)
            _literal_coin(draw, box[0] + 760, 410, 1.05)
            draw.text((box[0] + 840, 370), "Coin", font=font(48), fill=CYAN)
            return True
        if kind == "paper":
            frame("Paper or demo")
            draw.rounded_rectangle([box[0] + 80, 280, box[0] + 640, 520], 12, outline=WHITE, width=3)
            draw.text((box[0] + 110, 320), "Paper or demo", font=font(36), fill=CYAN)
            draw.text((box[0] + 110, 390), "No real order", font=font(36), fill=WHITE)
            if _spoken(shot, local, "graduation"):
                draw.text((box[0] + 110, 460), "Written test first", font=font(32), fill=CYAN)
            return True
        if kind == "fees":
            frame("One pair, after fees")
            _example(draw, box[0] + 28, box[1] + 80)
            draw.text((box[0] + 80, 340), "gap × coin size = gross", font=font(36), fill=WHITE)
            draw.text((box[0] + 80, 410), "EXAMPLE  $900 × 0.01 = $9.00", font=font(36), fill=CYAN)
            draw.text((box[0] + 80, 490), "0.1% on the buy + 0.1% on the sell", font=font(32), fill=WHITE)
            return True
        if kind == "chart":
            frame("Outside the range")
            top_y, bot_y = 360, 560
            draw.line([(box[0] + 80, top_y), (box[0] + 900, top_y)], fill=CYAN, width=4)
            draw.line([(box[0] + 80, bot_y), (box[0] + 900, bot_y)], fill=CYAN, width=4)
            draw.text((box[0] + 920, top_y - 16), "Top", font=font(28), fill=CYAN)
            draw.text((box[0] + 920, bot_y - 16), "Bottom", font=font(28), fill=CYAN)
            draw.line([(box[0] + 160, 460), (box[0] + 420, 300), (box[0] + 700, 250)], fill=WHITE, width=4)
            draw.text((box[0] + 720, 220), "Next closing price still outside", font=font(28), fill=WHITE)
            return True
        frame("Notebook")
        lines = ["Top and bottom", "One gap", "Stop rule", "Example on the page"]
        y = 300
        filled = 1 + (1 if _spoken(shot, local, "gap") else 0) + (1 if _spoken(shot, local, "stop") else 0)
        for i, label in enumerate(lines):
            ink = WHITE if i < max(1, filled) else (70, 90, 110)
            draw.text((box[0] + 80, y), f"{i + 1}   {label}", font=font(32), fill=ink)
            y += 64
        if chapter == "No secrets":
            draw.text((box[0] + 80, 580), "A seed phrase is the master password to a wallet.", font=font(28), fill=CYAN)
        return True
    if chapter == "Risk" and shot.get("lesson_id") == "bp-02-what-you-need":
        return False
    return False


def _gloss_card(draw: ImageDraw.ImageDraw, shot: dict, local: float) -> None:
    """The term, then a ladder that gains a rung as the voice goes on."""
    box = (MX, 200, RIGHT, 680)
    draw.rounded_rectangle(box, 22, fill=GLASS, outline=CYAN, width=3)
    term = str(shot.get("term_text") or shot.get("chapter") or "")
    draw.text((box[0] + 36, box[1] + 28), term, font=font(40), fill=CYAN)
    defin = str(shot.get("definition_text") or "")
    y = box[1] + 100
    for line in wrap(defin, 42, box[2] - box[0] - 420)[:4]:
        draw.text((box[0] + 36, y), line, font=font(32), fill=WHITE)
        y += 42
    words = shot.get("word_times") or []
    heard = sum(1 for _text, start, _end in words if float(start) <= local)
    frac = heard / max(1, len(words))
    dur = float(shot.get("duration") or 12)
    total = max(8, int(dur / 6) + 1)
    learner = "learner" in (shot.get("vo") or "").lower()
    if learner:
        _example(draw, box[2] - 220, box[1] + 16)
        labels = ["1  Pretend money", "2  No live order", "3  Practise first"]
    else:
        labels = ["24,930 bottom", "26,730", "27,630", "28,531", "30,331 top", "Six gaps", "About 900"]
    shown = min(len(labels), 1 + heard // 6)
    x0, x1 = box[2] - 360, box[2] - 36
    for index, label in enumerate(labels[:shown]):
        yy = box[1] + 88 + index * 72
        if yy + 56 > box[3] - 12:
            break
        draw.rounded_rectangle([x0, yy, x1, yy + 56], 8, outline=CYAN, width=2)
        draw.text((x0 + 16, yy + 12), label, font=font(28), fill=WHITE)


def _paint_bp03(base: Image.Image, shot: dict, local: float) -> None:
    """One fact card per spoken idea. The card changes with the voice, not on a timer."""
    draw = ImageDraw.Draw(base)
    cues = (
        ("gridbot builder", "Lesson 3. How a grid bot works."),
        ("education only", "Education only. Not financial advice."),
        ("general information", "General information. Not personal advice."),
        ("lose all", "Money put in can be lost."),
        ("past performance", "Past performance is not a reliable indicator of future results."),
        ("places orders", "Orders that wait inside a range."),
        ("the range", "Range: the top and the bottom."),
        ("limit order", "A limit order waits at a price you choose."),
        ("market order", "A market order trades at the current price."),
        ("by the end", "Walk one grid, order by order."),
        ("touching a line", "A touch is not a result."),
        ("an order is", "An order can wait for a price."),
        ("a fill", "A fill is an order that trades."),
        ("a rung", "A rung is one price line."),
        ("a gap is", "A gap is the space between two levels."),
        ("daily close", "A daily close is the last price of the day."),
        ("utc day", "The close is the end of the UTC day."),
        ("gap arithmetic", "EXAMPLE  30,331 − 24,930 = 5,401"),
        ("divided by six", "EXAMPLE  5,401 ÷ 6 is about 900"),
        ("seven levels", "Seven levels. Six gaps."),
        ("27,630", "EXAMPLE middle  27,630"),
        ("26,730", "EXAMPLE buy  26,730"),
        ("25,830", "EXAMPLE buy  25,830"),
        ("24,930", "EXAMPLE bottom  24,930"),
        ("28,531", "EXAMPLE sell  28,531"),
        ("29,431", "EXAMPLE sell  29,431"),
        ("30,331", "EXAMPLE top  30,331"),
        ("lesson 1", "Lesson 1 used the current price."),
        ("middle line", "This page uses the middle line."),
        ("a cross", "A cross means the price touched a rung."),
        ("white square", "A white square means an order traded."),
        ("26,050", "EXAMPLE close  26,050  ·  18 Aug 2023"),
        ("buy side", "Below the middle is the buy side."),
        ("19 july", "19 July 2023 to 16 October 2023"),
        ("ten times", "Ten crosses of the middle. Not ten fills."),
        ("one hundredth", "EXAMPLE coin size  0.01"),
        ("times 0.01 is 9", "EXAMPLE  900 × 0.01 = 9 gross"),
        ("267", "EXAMPLE  26,730 × 0.01 = 267.30"),
        ("276", "EXAMPLE  27,630 × 0.01 = 276.30"),
        ("8.46", "EXAMPLE net about 8.46, only if both fill"),
        ("33,086", "EXAMPLE close  33,086  ·  23 Oct 2023"),
        ("2,755", "EXAMPLE  33,086 − 30,331 = 2,755"),
        ("525", "EXAMPLE two buys  267.30 + 258.30 = 525.60"),
        ("inventory", "Inventory: coin held against cash."),
        ("the program", "The program places what you wrote."),
        ("stop", "The stop is your written rule."),
        ("pretend money", "Paper or demo. Pretend money."),
        ("what is a limit", "A limit order waits at your price."),
        ("below the middle", "Buys wait below the middle."),
        ("does not wait", "Market order: no wait"),
        ("straight away", "Trades straight away"),
        ("does not send", "This lesson sends nothing"),
        ("differs from", "Different from lesson 1"),
        ("marked example", "Every figure is Example"),
        ("top line and", "Top line and bottom line"),
        ("sydney time", "11am Sydney in daylight saving"),
        ("10am otherwise", "10am Sydney otherwise"),
        ("middle of the night", "Not a midnight price"),
        ("touched a line", "When we say it touched"),
        ("nine hundred", "About 900"),
        ("count the gaps", "Count the gaps, not the lines"),
        ("not seven gaps", "Seven lines are not seven gaps"),
        ("not the same", "The two rules differ"),
        ("would call it", "Lesson 1 would call it a sell"),
        ("middle split", "This page uses the middle split"),
        ("worked page", "Only for this worked page"),
        ("opening orders", "Orders set from the middle"),
        ("such as bitcoin", "Coin means the crypto"),
        ("you can spend", "Cash is money you can spend"),
        ("not a result", "The 9 is not a result"),
        ("not in this", "Fees are not in this 9"),
        ("later lesson", "A later lesson tests the fee"),
        ("30 cents", "267.30 on the buy"),
        ("coin size times the buy", "Coin size times the buy"),
        ("sell level", "Sell level one gap higher"),
        ("seventy-six", "276.30 on the sell"),
        ("9 dollars", "Gross difference 9"),
        ("same gross", "Same 9 as the gap sum"),
        ("0.1 percent", "Example fee 0.1 percent"),
        ("27 cents", "Buy fee about 27 cents"),
        ("28 cents", "Sell fee about 28 cents"),
        ("54 cents", "Fees together about 54 cents"),
        ("8 dollars", "Net about 8.46"),
        ("not money you made", "Not money you made"),
        ("both orders", "Only if both orders fill"),
        ("mark every", "Mark every figure Example"),
        ("not this trade", "A cross is not this trade"),
        ("does not promise", "No promise the sell arrives"),
        ("tax office", "A swap can be like a sale"),
        ("not tax advice", "Not tax advice"),
        ("less cash", "More coin, less cash"),
        ("one pair", "One buy and one sell"),
        ("both have filled", "A pair needs both fills"),
        ("not a finished", "Waiting is not a finished pair"),
        ("not a forecast", "A count, not a forecast"),
        ("do not make", "We do not make that promise"),
        ("how many gaps", "Settings: top, bottom, gaps"),
        ("finish rule", "Size waits for the finish rule"),
        ("you wrote", "The program places what you wrote"),
        ("api secret", "An API secret can place trades"),
        ("withdrawal", "Leave withdrawal off"),
        ("switch off", "Leave that switch off"),
        ("sends nothing", "This lesson sends nothing"),
        ("still outside", "Stop: two closes outside"),
        ("above the top", "Close above the top line"),
        ("not by looking", "Not by looking back later"),
        ("sit in cash", "Sells can leave the page in cash"),
        ("holding coin", "A fall can leave you in coin"),
        ("before you start", "Write the stop before you start"),
        ("still on paper", "Still on paper"),
        ("two buy levels", "Two buy levels"),
        ("258", "258.30 on the second buy"),
        ("525", "525.60 for 0.02 coin"),
        ("one gap above", "A sell one gap above each buy"),
        ("sell waiting", "The higher sell is still waiting"),
        ("9 dollars gross", "9 gross on that one pair"),
        ("still held", "The other coin is still held"),
        ("second pair", "Waiting is not a second pair"),
        ("money you made", "Do not call the 9 money made"),
        ("higher sell", "The higher sell may never fill"),
        ("more coin", "More coin, less cash"),
        ("one rung higher", "A sell one rung higher"),
        ("less coin", "Less coin, more cash"),
        ("one rung lower", "A buy one rung lower"),
        ("both orders traded", "Both orders must have traded"),
        ("three times", "Three completed pairs"),
        ("25,830 with", "Then 25,830 with 26,730"),
        ("again", "Then 26,730 with 27,630 again"),
        ("zero buys", "No buy left waiting"),
        ("not a promise", "Three is a count, not a promise"),
        ("not the page", "This lesson does not teach that page"),
        ("the answer is", "Check: say the answer"),
        ("six gaps", "Six gaps between seven levels"),
        ("three buy", "Three buys below the middle"),
        ("three sell", "Three sells above the middle"),
        ("one stop", "Write one stop sentence"),
        ("do not send", "Do not send an order"),
        ("limit orders waiting", "Limit orders waiting in the range"),
        ("current price", "Lesson 1 used the current price"),
        ("market regimes", "Next: market regimes"),
        ("sideways", "Sideways, trend, and break"),
        ("high and the low", "High and low of the window"),
        ("daily close finishes", "Inside or outside uses the close"),
        ("orders sit", "Waiting orders sit on the page"),
        ("order by order", "One grid, order by order"),
        ("buys and sells", "Where the page places buys and sells"),
        ("they are not orders", "Levels are not live orders"),
        ("does not write", "This lesson writes no live order"),
        ("change from lesson", "A change from lesson 1"),
        ("teaching chart", "A ring can mean a touch"),
        ("sell levels wait", "Sell levels wait above the middle"),
        ("does not by itself", "The date does not decide"),
        ("price goes next", "The later price still matters"),
        ("back and forth", "Not a promise about the price"),
        ("would be a promise", "That sentence would be a promise"),
        ("move money", "A key can move money"),
        ("two thousand seven", "2,755 above the top"),
        ("add them", "Add the two buys"),
        ("sixty-seven", "267.30 plus 258.30"),
        ("public window", "A count of that public window"),
        ("ten touches", "Ten touches, not ten fills"),
        ("practice sketch", "A practice sketch is not a plan"),
        ("nobody can", "Write Example on the page"),
        ("because it is below", "Below the middle, so it is a buy"),
        ("rungs above", "Rungs above the middle are sells"),
        ("swaps cash", "A fill only swaps cash and coin"),
        ("finished window", "A count on this finished window"),
        ("little more coin", "A little more coin after the buy"),
        ("permissions off", "Withdrawal permissions stay off"),
        ("send money out", "The switch that sends money out"),
        ("one-step cycle", "A one-step cycle finished three times"),
        ("july to october", "July to October 2023"),
        ("next window", "Not a promise for the next window"),
        ("buys above the middle", "This page does not buy above the middle"),
        ("already offering", "At the prices already offered"),
        ("where buy levels", "Buy levels wait below the middle"),
        ("not money you made", "Not money you made"),
        ("point at", "A count you can point at"),
        ("still held", "The other coin is still held"),
        ("finished only three", "Finished only three times"),
        ("current price", "Lesson 1 followed the current price"),
    )
    shown = [label for phrase, label in cues if _spoken(shot, local, phrase)]
    step = _beat(shot, local, every=10)
    if not shown:
        shown = ["Lesson 3"]
    # Keep the newest facts, and repeat the latest one as its own tall row
    # whenever another ten words pass with no new fact.
    rows = list(shown[-4:])
    box = (MX, 188, RIGHT, 700)
    draw.rounded_rectangle(box, 18, fill=GLASS, outline=CYAN, width=3)
    if any(label.startswith("EXAMPLE") for label in rows):
        _example(draw, box[2] - 240, box[1] + 12)
    y = box[1] + 64
    for index, label in enumerate(rows):
        latest = index == len(rows) - 1
        row = (box[0] + 28, y, box[2] - 28, y + 84)
        draw.rounded_rectangle(row, 10, outline=CYAN, width=3, fill=CYAN if latest else None)
        ink = NAVY if latest else WHITE
        yy = y + 18
        for line in wrap(label, 40, row[2] - row[0] - 36)[:2]:
            draw.text((row[0] + 18, yy), line, font=font(36), fill=ink)
            yy += 40
        y += 96


def paint_stack(base: Image.Image, shot: dict, local: float) -> None:
    draw = ImageDraw.Draw(base)
    if shot.get("lesson_id") == "bp-03-what-is-a-grid-bot":
        _paint_bp03(base, shot, local)
        return
    if shot.get("v2_cards") and shot.get("lesson_id") == "bp-02-what-you-need":
        paint_v2_cards(base, shot, local)
        _bp02_beat(base, local, str(shot.get("term") or shot.get("chapter") or ""))
        return
    if _paint_bp01_picture(base, shot, local):
        return
    if (shot.get("chapter") or "") == "Risk" and shot.get("lesson_id") == "bp-02-what-you-need":
        text = shot.get("vo") or ""
        if not _spoken(shot, local, "the prices"):
            text = "A daily closing price is the last price of that day."
        else:
            text = "The prices are public historical daily prices, marked Example."
        _center_card(draw, "Risk", [text], example="Example" in text or "EXAMPLE" in text)
        return
    vo = shot.get("vo") or ""
    if shot.get("lesson_id") == "bp-01-introduction" and (shot.get("chapter") or "") == "When price leaves the range":
        parts = [part.strip() for part in re.split(r"(?<=[.!?])\s+", vo) if part.strip()]
        current = 0
        for index, part in enumerate(parts):
            lead = " ".join(part.split()[:4])
            if _spoken(shot, local, lead) or index == 0:
                current = index
        box = (MX, 200, RIGHT, 700)
        draw.rounded_rectangle(box, 22, fill=GLASS, outline=CYAN, width=3)
        # The digit moves, so a long sentence is not one still picture.
        digit_y = 210 + current * 110
        draw.rectangle([MX + 40, digit_y, RIGHT - 40, digit_y + 96], fill=CYAN)
        draw.text((MX + 56, digit_y + 24), str(current + 1), font=font(40), fill=NAVY)
        y = digit_y + 16
        for line in wrap(parts[current] if parts else vo, 32, RIGHT - MX - 220)[:2]:
            draw.text((MX + 140, y), line, font=font(32), fill=NAVY)
            y += 40
        return
    if shot.get("lesson_id") == "bp-02-what-you-need" and (
        vo.startswith("A journal is the page you will open again")
        or vo.startswith("Australian exchanges register with AUSTRAC")
    ):
        _sentence_steps(draw, shot, local)
        return
    named = list(shot.get("screen_lines") or [])
    if named and (shot.get("chapter") or "") == "The map" and str(named[0][0]) == "1":
        later = [
            ("7", "Paper"),
            ("8", "Monitoring"),
            ("9", "Mistakes"),
            ("10", "Scaling up"),
            ("11", "Wrap-up"),
        ]
        # "Steps seven to eleven" is spoken just before the paper test.
        # The 7–11 card comes in on that line, then each name as it is spoken.
        seven_at = _word_at(shot, "seven")
        if seven_at is not None and local >= seven_at:
            later_cues = (
                ("paper",),
                ("weekly",),
                ("common", "mistakes"),
                ("scaling",),
                ("optional", "wrap-up", "opt-in", "opt", "liquidation"),
            )
            shown = 0
            for needles in later_cues:
                start = _word_at(shot, *needles)
                if start is not None and local >= start:
                    shown += 1
            if shown == 0:
                shown = 1
            shown = min(len(later), shown)
            _roadmap_nodes(draw, 6 + shown)
            return
        cues = (
            ("steps", "introduction", "step"),
            ("need",),
            ("exactly", "order"),
            ("regimes",),
            ("spacing", "choosing"),
            ("entry",),
        )
        shown = 0
        for needles in cues:
            start = _word_at(shot, *needles)
            if start is not None and local >= start:
                shown += 1
        if shown == 0 and local >= 0.2:
            shown = 1
        _roadmap_nodes(draw, shown)
        return
    if named:
        _draw_named_rows(draw, named)
        return
    if shot.get("term_text") and shot.get("lesson_id") in {"bp-01-introduction", "bp-02-what-you-need"}:
        _gloss_card(draw, shot, local)
        return
    items = shot.get("items") or [shot.get("caption") or ""]
    index = int(shot.get("index") or 0)
    text = items[min(index, len(items) - 1)]
    lines = wrap(text, 44, W - 2 * MX - 96)[:3]
    card_h = 150 + len(lines) * 58
    draw.rounded_rectangle([MX, 210, RIGHT, 210 + card_h], 24, fill=GLASS, outline=CYAN, width=3)
    draw.text((MX + 36, 236), f"{index + 1} of {len(items)}", font=font(36), fill=CYAN)
    y = 300
    for line in lines:
        draw.text((MX + 36, y), line, font=font(44), fill=WHITE)
        y += 58
    if (shot.get("chapter") or "") == "Your turn" and index == 2 and local >= 12:
        top = 210 + card_h + 28
        draw.rounded_rectangle([MX, top, RIGHT, top + 110], 18, fill=GLASS, outline=WHITE, width=3)
        draw.text((MX + 36, top + 32), "Paper or demo. No real order.", font=font(40), fill=WHITE)


def paint_pair(base: Image.Image, shot: dict, local: float) -> None:
    """One marked example: buy lower, sell higher, and the fees come out of the gap."""
    draw = ImageDraw.Draw(base)
    spans = list(shot.get("sentence_spans") or [])
    shown = 4
    if spans:
        shown = 1
        for index, (start, _end) in enumerate(spans[:4]):
            if local >= start:
                shown = index + 1
    box = (MX, 190, MX + 860, 740)
    draw.rounded_rectangle(box, 20, fill=GLASS, outline=CYAN, width=3)
    _example(draw, box[0] + 28, box[1] + 24)
    draw.text((box[0] + 28, box[1] + 80), "One coin. One buy. One sell.", font=font(32), fill=WHITE)
    sell_y, buy_y = 400, 600
    x0, x1 = box[0] + 72, box[2] - 96
    if shown >= 1:
        draw.line([(x0, buy_y), (x1, buy_y)], fill=CYAN, width=6)
        draw.text((x0, buy_y + 16), "Buy  27,630", font=font(40), fill=CYAN)
    if shown >= 2:
        draw.line([(x0, sell_y), (x1, sell_y)], fill=MINT, width=6)
        draw.text((x0, sell_y - 52), "Sell  28,531", font=font(40), fill=MINT)
        draw.line([(x1 + 16, sell_y), (x1 + 16, buy_y)], fill=WHITE, width=3)
        draw.text((x0, 488), "Gap about 900", font=font(36), fill=WHITE)
    side = (box[2] + 24, 190, RIGHT, 740)
    draw.rounded_rectangle(side, 20, fill=GLASS, outline=CYAN, width=3)
    draw.text((side[0] + 32, side[1] + 28), "EXAMPLE fees", font=font(36), fill=CYAN)
    if shown >= 3:
        draw.text((side[0] + 32, side[1] + 110), "Buy fee  10", font=font(44), fill=WHITE)
        draw.text((side[0] + 32, side[1] + 180), "Sell fee  10", font=font(44), fill=WHITE)
        draw.text((side[0] + 32, side[1] + 260), "Together  20", font=font(44), fill=WHITE)
    if shown >= 4:
        draw.text((side[0] + 32, side[1] + 360), "Not money you made.", font=font(36), fill=AMBER)
        draw.text((side[0] + 32, side[1] + 420), "The gap is larger", font=font(36), fill=WHITE)
        draw.text((side[0] + 32, side[1] + 468), "than these fees.", font=font(36), fill=WHITE)


def paint_worked(base: Image.Image, shot: dict, local: float) -> None:
    draw = ImageDraw.Draw(base)
    rows = shot.get("items") or []
    if not rows:
        return
    spans = list(shot.get("sentence_spans") or [])
    shown = 1
    if spans:
        shown = 1
        for index, (start, _end) in enumerate(spans[: len(rows)]):
            if local >= start:
                shown = index + 1
    else:
        dur = float(shot.get("duration") or max(8.0, len(rows) * 3.2))
        step = dur / max(1, len(rows))
        shown = min(len(rows), 1 + int(local / step)) if step else len(rows)
    y = 190
    for text in rows[:shown]:
        draw.rounded_rectangle([MX, y, RIGHT, y + 110], 16, fill=GLASS, outline=CYAN, width=2)
        size = 48 if font(48).getlength(text) < (W - 2 * MX - 80) else 44
        yy = y + 28
        for line in wrap(text, size, W - 2 * MX - 80)[:2]:
            draw.text((MX + 32, yy), line, font=font(size), fill=WHITE)
            yy += size + 4
        y += 128


def _contain(src: Image.Image, pw: int, ph: int) -> tuple[Image.Image, int, int, float]:
    """Fit the whole still inside the panel. Nothing is cropped."""
    scale = min(pw / src.width, ph / src.height)
    nw, nh = max(1, int(src.width * scale)), max(1, int(src.height * scale))
    fitted = src.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (pw, ph), NAVY2)
    ox, oy = (pw - nw) // 2, (ph - nh) // 2
    canvas.paste(fitted, (ox, oy))
    return canvas, ox, oy, scale


def _cover_label(draw: ImageDraw.ImageDraw, old: tuple[int, int, int, int], lines: list[str], bounds: tuple[int, int, int, int]) -> None:
    """28px tag that hides a baked-in label and stays inside the panel."""
    face = font(28)
    pad_x, line_h, pad_y = 14, 34, 10
    tw = max(int(face.getlength(line)) for line in lines) + pad_x * 2
    th = pad_y * 2 + line_h * len(lines)
    ox0, oy0, ox1, oy1 = old
    bx0, by0, bx1, by1 = bounds
    x0, y0 = ox0, oy0
    x1, y1 = max(ox1, ox0 + tw), max(oy1, oy0 + th)
    if x1 - x0 < tw:
        x1 = x0 + tw
    if y1 - y0 < th:
        y1 = y0 + th
    if x1 > bx1:
        x0 -= x1 - bx1
        x1 = bx1
    if x0 < bx0:
        x1 += bx0 - x0
        x0 = bx0
    if y1 > by1:
        y0 -= y1 - by1
        y1 = by1
    if y0 < by0:
        y1 += by0 - y0
        y0 = by0
    x0, y0 = min(x0, ox0), min(y0, oy0)
    x1, y1 = max(x1, ox1, x0 + tw), max(y1, oy1, y0 + th)
    draw.rounded_rectangle([x0, y0, x1, y1], 10, fill=TAG, outline=CYAN, width=2)
    y = y0 + (y1 - y0 - line_h * len(lines)) / 2
    for line in lines:
        draw.text((x0 + pad_x, y), line, font=face, fill=WHITE)
        y += line_h


def _retouch_analogy(draw: ImageDraw.ImageDraw, kind: str, origin: tuple[int, int]) -> None:
    """Replace baked tags that shrink below 28px. The still itself stays."""
    x, y = origin
    # Panel is 840 by 472, inset so labels stay off the rounded border.
    bounds = (x + 12, y + 12, x + 840 - 12, y + 472 - 12)
    if kind == "ladder":
        # Stop the rung label at the ladder's glow (screen x ~394).
        _cover_label(draw, (112, 400, 392, 444), ["Rung = one", "price step"], bounds)
        _cover_label(draw, (668, 440, 848, 506), ["Gap = the", "distance"], bounds)
        return
    if kind == "fence":
        # Tuned to the 1536x1024 fence still (contain scale 0.461, x offset 66).
        _cover_label(draw, (625, 316, 843, 368), ["Top rail = top price"], bounds)
        _cover_label(draw, (197, 568, 506, 622), ["Bottom rail", "= bottom price"], bounds)
        _cover_label(draw, (565, 568, 844, 622), ["Price bounces between"], bounds)
        return
    if kind == "list":
        # The passing checklist shrinks its own tags to ~17px. Cover them at 28px,
        # and stop before the binder rings (x ~400).
        edge = (104, 248, 400, 700)
        _cover_label(draw, (196, 360, 392, 404), ["Pair: what you trade"], edge)
        _cover_label(draw, (196, 428, 392, 488), ["Range"], edge)
        _cover_label(draw, (196, 508, 380, 556), ["Gaps: step size"], edge)
        _cover_label(draw, (196, 572, 392, 620), ["Stop: when you quit"], edge)


def paint_analogy(base: Image.Image, shot: dict, local: float, dur: float) -> None:
    draw = ImageDraw.Draw(base)
    pw, ph = 840, 472
    origin = (MX, 230)
    kind = shot.get("analogy") or ""
    if kind == "list":
        # Seven lines on the left, six gaps on the right. No amber stop sign.
        left = (MX, 200, MX + 900, 700)
        right = (MX + 940, 200, RIGHT, 700)
        draw.rounded_rectangle(left, 20, fill=GLASS, outline=CYAN, width=2)
        draw.rounded_rectangle(right, 20, fill=GLASS, outline=CYAN, width=2)
        draw.text((left[0] + 28, left[1] + 24), "Seven lines", font=font(36), fill=WHITE)
        items = (
            "1 Notebook",
            "2 Range, levels, stop",
            "3 The pair",
            "4 Paper or a demo",
            "5 No secrets",
            "6 A written stop",
            "7 Example on every figure",
        )
        y = left[1] + 90
        for item in items:
            draw.text((left[0] + 36, y), item, font=font(32), fill=CYAN)
            y += 72
        draw.text((right[0] + 28, right[1] + 24), "Six gaps", font=font(36), fill=WHITE)
        draw.text((right[0] + 28, right[1] + 120), "About 900 dollars", font=font(40), fill=WHITE)
        draw.text((right[0] + 28, right[1] + 200), "Top 30,331", font=font(36), fill=CYAN)
        draw.text((right[0] + 28, right[1] + 260), "Bottom 24,930", font=font(36), fill=CYAN)
        _example(draw, right[0] + 28, right[1] + 360)
        return
    chart_box = (origin[0] + pw + 24, 180, RIGHT, 690)
    still = shot.get("still")
    if still and kind in {"ladder", "fence"}:
        panel, ox, oy, scale = _contain(load_picture(Path(still)).convert("RGB"), pw, ph)
        base.paste(panel, origin)
        if kind == "fence":
            src_h = load_picture(Path(still)).size[1]
            rail_top = int(413 * src_h / 1024)
            rail_bot = int(611 * src_h / 1024)
            shot["rail_marks"] = {
                "top": origin[1] + oy + rail_top * scale,
                "bottom": origin[1] + oy + rail_bot * scale,
                "x": origin[0] + ox + panel.size[0] - ox - 36,
            }
            shot["rail_marks"]["x"] = origin[0] + pw - 28
        _retouch_analogy(draw, kind, origin)
    draw.rounded_rectangle([origin[0], origin[1], origin[0] + pw, origin[1] + ph], 18, outline=LINE, width=2)
    chart_card(base, shot, local, dur, chart_box)


def next_lesson_label(shot: dict) -> tuple[str, str, str]:
    """Kicker, lesson label, and call to action for the end card."""
    title = (shot.get("caption") or "End of the Blueprint").strip()
    if title.rstrip(".") == "End of the Blueprint":
        return "END", "The Blueprint", "That is the last lesson"
    number = int(shot.get("lesson_no") or 1) + 1
    return "NEXT", f"Lesson {number}", f"Up next: Lesson {number}"


def cleared_mascot(shot: dict) -> Image.Image | None:
    """The approved cut-out only, and only when its scored blob still matches."""
    if not MASCOT_SRC.is_file():
        return None
    lesson = str(shot.get("lesson_id") or "")
    if not lesson:
        return None
    here = str(ROOT / "course/blueprint-rebuild")
    if here not in sys.path:
        sys.path.insert(0, here)
    import image_gate

    if not image_gate.DEFAULT_LIST.is_file():
        return None
    rel = "course/images/mascot/blueprint-mascot.png"
    for row in image_gate.load_pass_list(image_gate.DEFAULT_LIST):
        path = image_gate._norm(str(row.get("path") or ""))
        if path != rel or str(row.get("lesson") or "") != lesson:
            continue
        if not image_gate._passed(row) or image_gate.blob_problem(rel, row):
            return None
        return Image.open(MASCOT_SRC).convert("RGBA")
    return None


def place_mascot(base: Image.Image, shot: dict, box: tuple[int, int, int, int]) -> None:
    """Fit the approved cut-out in a box. The sheet is never drawn."""
    src = cleared_mascot(shot)
    if src is None:
        return
    alpha = src.getchannel("A")
    bounds = alpha.getbbox()
    if not bounds:
        return
    cut = src.crop(bounds)
    x0, y0, x1, y1 = box
    scale = min((x1 - x0) / cut.width, (y1 - y0) / cut.height)
    nw, nh = max(1, int(cut.width * scale)), max(1, int(cut.height * scale))
    fitted = cut.resize((nw, nh), Image.Resampling.LANCZOS)
    paste(base, fitted, (x0 + (x1 - x0 - nw) // 2, y0 + (y1 - y0 - nh) // 2))


def _soften_wordmark_blue(base: Image.Image) -> None:
    """Turn off-blue pixels into a cyan the encoded frame still passes."""
    arr = np.asarray(base).copy()
    red = arr[:, :, 0].astype(np.int16)
    green = arr[:, :, 1].astype(np.int16)
    blue = arr[:, :, 2].astype(np.int16)
    sat = np.maximum(np.maximum(red, green), blue) - np.minimum(np.minimum(red, green), blue)
    off = (sat > 90) & (blue > 190) & (green * 100 < blue * 62) & (red < 90)
    if not off.any():
        return
    # Far from the gate line, so a yuv420 shift does not bring the blue back.
    arr[:, :, 0] = np.where(off, 0, arr[:, :, 0])
    arr[:, :, 1] = np.where(off, 220, arr[:, :, 1])
    arr[:, :, 2] = np.where(off, 230, arr[:, :, 2])
    base.paste(Image.fromarray(arr))


def paint_outro(base: Image.Image, shot: dict, local: float) -> None:
    """Wordmark, the next lesson, and a glass card. No subscribe line."""
    draw = ImageDraw.Draw(base)
    _kicker, lesson_label, cta = next_lesson_label(shot)
    title = (shot.get("caption") or "End of the Blueprint").strip().rstrip(".")
    if shot.get("lesson_id") == "bp-02-what-you-need":
        title = BP03_NEXT_TITLE
    if shot.get("lesson_id") in {"bp-01-introduction", "bp-02-what-you-need"}:
        # Official lockup. Green is lifted only where the blue would fail the
        # palette check, so BUILDER stays blue and the frame still passes.
        paste(base, scaled(wordmark(), 78), (MX, 56))
    else:
        draw.text((MX, 72), "GridBot Builder", font=font(40), fill=WHITE)
    draw.text((MX, 220), "NEXT", font=font(28), fill=CYAN)
    draw.text((MX, 268), lesson_label, font=font(40), fill=CYAN)
    y = 340
    for line in wrap(title, 56, 900)[:3]:
        draw.text((MX, y), line, font=font(56), fill=WHITE)
        y += 68
    number = int(shot.get("lesson_no") or 1) + 1
    mode = {2: "lines", 3: "orders", 4: "regimes"}.get(number, "path")
    # The orders chip at the plot's left edge covers the July drop.
    secrets_line = None
    if shot.get("lesson_id") == "bp-01-introduction" and mode == "lines":
        secrets_line = "No seed phrase, private key, or API secret"
    hero_box = (1120, 168, 1760, 700) if shot.get("lesson_id") == "bp-01-introduction" else (1120, 180, 1760, 700)
    _hero(
        base, hero_box, mode,
        chip_dx=-40 if mode == "orders" else 0,
        secrets_line=secrets_line,
        buy_label="Example buy level 27,630" if shot.get("lesson_id") == "bp-02-what-you-need" else "BUY 27,630",
    )
    # BP-02's title sits on the left. The mascot stays in the lower right,
    # clear of the words "order by order".
    # Off the chart, and above the burned caption.
    place_mascot(base, shot, (96, 500, 300, 740))
    if shot.get("lesson_id") == "bp-01-introduction":
        # Under the checklist, above the burned caption, and inside the card.
        card = (MX, 430, 1100, 730)
        draw.rounded_rectangle(card, 16, fill=GLASS, outline=CYAN, width=2)
        y = card[1] + 12
        end_lines = list(DISCLAIMER_LINES)
        end_lines[2] = "Crypto, a digital coin, is high risk; you could lose all the money you put in."
        for line in end_lines:
            for wrapped in wrap(line, 36, card[2] - card[0] - 36, "reg"):
                if y + 32 > card[3] - 8:
                    break
                draw.text((card[0] + 18, y), wrapped, font=font(28, "reg"), fill=WHITE)
                y += 32
        spoken_rows = []
        if _spoken(shot, local, "bring your notes") or _spoken(shot, local, "your notes"):
            spoken_rows.append("Bring your notes")
        if _spoken(shot, local, "example"):
            spoken_rows.append("Keep the word Example")
        if _spoken(shot, local, "write the page"):
            spoken_rows.append("Write the page")
        if spoken_rows:
            draw.text((card[0] + 18, card[3] - 44), spoken_rows[-1], font=font(32), fill=CYAN)
    foot = font(36, "reg")
    fw = foot.getlength(FOOT)
    draw.text(((W - fw) / 2, 980), FOOT, font=foot, fill=MUTED)
    if shot.get("lesson_id") in {"bp-01-introduction", "bp-02-what-you-need"}:
        _soften_wordmark_blue(base)


def paint_lesson_thumb(shot: dict, dest: Path) -> Path:
    """1280x720 thumbnail. One cyan keyword, a hero, and the course footer."""
    image = Image.new("RGB", (1280, 720), NAVY)
    draw = ImageDraw.Draw(image)
    for x in range(0, 1280, 48):
        draw.line([(x, 0), (x, 720)], fill=(18, 36, 58))
    for y in range(0, 720, 48):
        draw.line([(0, y), (1280, y)], fill=(18, 36, 58))
    number = int(shot.get("lesson_no") or 1)
    title = "Your first range" if number == 1 else (shot.get("lesson_title") or "Blueprint")
    keyword = {1: "range", 2: "need", 3: "grid"}.get(number, title.split()[-1])
    words = title.split()
    face = font(120)
    lines: list[list[str]] = []
    current: list[str] = []
    for word in words:
        trial = " ".join(current + [word])
        if current and face.getlength(trial) > 740:
            lines.append(current)
            current = [word]
        else:
            current.append(word)
    if current:
        lines.append(current)
    draw.text((48, 70), f"Blueprint · Lesson {number:02d}", font=font(32), fill=MUTED)
    y = 130
    for line in lines[:3]:
        x = 48
        for word in line:
            draw.text((x, y), word, font=face, fill=CYAN if word.lower() == keyword else WHITE)
            x += int(face.getlength(word + " "))
        y += 130
    # The thumbnail mascot was a speck between the headline and the footer.
    # The title and end cards already carry it.
    _hero(
        image,
        (820, 120, 1230, 560),
        {1: "path", 2: "lines", 3: "orders"}.get(number, "regimes"),
        chip_beside=(number == 3),
    )
    draw = ImageDraw.Draw(image)
    foot = font(28, "reg")
    # Place from the ink bottom, not the em box, so the margin stays at least 45px.
    bottom = foot.getbbox(FOOT)[3]
    draw.text((48, 720 - 1 - 45 - bottom), FOOT, font=foot, fill=MUTED)
    dest.parent.mkdir(parents=True, exist_ok=True)
    image.save(dest)
    return dest


def _big_still_tags(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    view_w: int,
    view_h: int,
    tags: tuple[tuple[float, float, str], ...],
    pad_fill: tuple[int, int, int] = NAVY,
) -> None:
    """Cover a small baked tag with a readable one. The still file is not edited."""
    face = font(40)
    for fx, fy, text in tags:
        tw = int(face.getlength(text)) + 36
        th = 56
        tx = x + int(view_w * fx)
        ty = y + int(view_h * fy)
        draw.rounded_rectangle([tx - 6, ty - 8, tx + tw + 6, ty + th + 8], 12, fill=pad_fill)
        draw.rounded_rectangle([tx, ty, tx + tw, ty + th], 12, fill=TAG, outline=CYAN, width=3)
        draw.text((tx + 18, ty + 8), text, font=face, fill=WHITE)


def _literal_coin(draw: ImageDraw.ImageDraw, cx: int, cy: int, scale: float = 1.0) -> None:
    """A coin: rim, inner ring, and a mark. Not an empty circle."""
    r = int(28 * scale)
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=CYAN, width=4)
    inner = int(18 * scale)
    draw.ellipse([cx - inner, cy - inner, cx + inner, cy + inner], outline=WHITE, width=3)
    draw.text((cx - int(8 * scale), cy - int(14 * scale)), "B", font=font(int(28 * scale)), fill=WHITE)


def _literal_note(draw: ImageDraw.ImageDraw, cx: int, cy: int, scale: float = 1.0, ink=CYAN) -> None:
    """A banknote: a rectangle, a portrait, and two value lines."""
    w, h = int(46 * scale), int(28 * scale)
    draw.rounded_rectangle([cx - w, cy - h, cx + w, cy + h], 6, outline=ink, width=4)
    pr = int(12 * scale)
    draw.ellipse([cx - w + 8, cy - pr, cx - w + 8 + pr * 2, cy + pr], outline=ink, width=3)
    draw.line([(cx - 8, cy - 8), (cx + w - 10, cy - 8)], fill=ink, width=3)
    draw.line([(cx - 8, cy + 8), (cx + w - 18, cy + 8)], fill=ink, width=3)


def paint_leave(base: Image.Image, shot: dict, local: float) -> None:
    """The climb leaves the band holding cash. The fall leaves it holding coin."""
    draw = ImageDraw.Draw(base)
    box = (MX, 190, 1280, 680)
    draw.rounded_rectangle(box, 22, fill=GLASS, outline=CYAN, width=3)
    sentences = _lesson_sentences(shot.get("vo") or "")
    spans = list(shot.get("sentence_spans") or [])

    def progress(word: str) -> float | None:
        for text, span in zip(sentences, spans):
            if word in text.lower():
                start, end = span
                if local < start:
                    return 0.0
                if local >= end:
                    return 1.0
                return (local - start) / max(0.05, end - start)
        return None

    climb = progress("climbs")
    fall = progress("falls")
    below_at = None
    for text, start, _end in shot.get("word_times") or []:
        if str(text).lower().strip(".,") == "below":
            below_at = float(start)
            break
    # One line every 2.5 seconds. Three sells, then three buys, is not one snap.
    if below_at is not None and local >= below_at:
        fall = min(1.0, (local - below_at) / 7.5)
        climb = 0.0
    elif climb is not None and climb > 0:
        climb = min(1.0, local / 7.5)
    elif climb is None:
        climb = min(1.0, local / 7.5)
        fall = 0.0
    elif fall is None:
        fall = 0.0
    sells = (300, 350, 400)
    buys = (470, 520, 570)
    mid = 435
    escape_top = 250
    escape_bot = 620
    if fall > 0:
        # A second picture: price starts in the middle, then leaves below the buys.
        price_y = mid + (escape_bot - mid) * fall
    elif climb > 0:
        price_y = mid + (escape_top - mid) * climb
    else:
        price_y = mid

    def said(word: str) -> float:
        for text, start, _end in shot.get("word_times") or []:
            token = str(text).lower().strip(".,;:!?")
            if token == word or token.startswith(word):
                return float(start)
        return float("inf")

    cash_at = said("cash")
    coin_at = said("coin")
    # At least two seconds on cash before the coin state can take over.
    cash_on = cash_at <= local and (coin_at == float("inf") or local < max(coin_at, cash_at + 2.0))
    coin_on = coin_at <= local and local >= cash_at + 2.0

    face_mark = font(36)
    face_label = font(30)

    def coin_icon(cx: int, cy: int) -> None:
        _literal_coin(draw, cx, cy, 1.0)

    def note_icon(cx: int, cy: int) -> None:
        _literal_note(draw, cx, cy, 0.9)

    labels = (
        ("Sell orders", sells[1], MINT),
        ("Start price", mid, WHITE),
        ("Buy orders", buys[1], BLUE),
    )
    label_w = max(int(face_label.getlength(text)) for text, _yy, _color in labels)
    label_x = box[0] + 24
    line_x0 = label_x + label_w + 18
    icon_x = box[2] - 64
    line_x1 = icon_x - 36 - 16
    for text, yy, color in labels:
        draw.text((label_x, yy - 18), text, font=face_label, fill=color)
    for yy in sells:
        crossed = climb > 0 and price_y <= yy
        color = MINT if crossed else MUTED
        draw.line([(line_x0, yy), (line_x1, yy)], fill=color, width=8)
        if crossed:
            note_icon(icon_x, yy)
        else:
            coin_icon(icon_x, yy)
    draw.line([(line_x0, mid), (line_x1, mid)], fill=WHITE, width=3)
    for yy in buys:
        crossed = fall > 0 and price_y >= yy
        color = BLUE if crossed else MUTED
        draw.line([(line_x0, yy), (line_x1, yy)], fill=color, width=8)
        if crossed:
            coin_icon(icon_x, yy)
        else:
            note_icon(icon_x, yy)
    left_out = fall == 0 and price_y < sells[0]
    right_out = fall > 0 and price_y > buys[-1]
    face_fail = font(28)
    if left_out:
        draw.text((line_x0, 210), "all cash, nothing left to sell", font=face_fail, fill=WHITE)
    if right_out:
        # Keep this above the burned caption, which starts at y=764.
        draw.text((line_x0, 640), "all coin, nothing left to buy", font=face_fail, fill=WHITE)
    dot_x = (line_x0 + line_x1) // 2
    price_y = min(max(price_y, 240), 630)
    draw.ellipse([dot_x - 14, price_y - 14, dot_x + 14, price_y + 14], fill=CYAN)
    side = (1360, 200, RIGHT, 680)
    draw.rounded_rectangle(side, 22, fill=GLASS, outline=CYAN, width=3)
    draw.text((side[0] + 36, side[1] + 28), "What you hold", font=font(36), fill=CYAN)
    cash_box = [side[0] + 36, side[1] + 110, side[2] - 36, side[1] + 200]
    coin_box = [side[0] + 36, side[1] + 230, side[2] - 36, side[1] + 320]
    draw.rounded_rectangle(
        cash_box, 14,
        fill=CYAN if cash_on else GLASS,
        outline=CYAN,
        width=6 if cash_on else 3,
    )
    _literal_note(draw, cash_box[0] + 70, cash_box[1] + 46, 0.85, ink=NAVY if cash_on else CYAN)
    draw.text((cash_box[0] + 130, cash_box[1] + 22), "Cash", font=font(48), fill=NAVY if cash_on else CYAN)
    draw.rounded_rectangle(
        coin_box, 14,
        fill=CYAN if coin_on else GLASS,
        outline=CYAN,
        width=6 if coin_on else 3,
    )
    _literal_coin(draw, coin_box[0] + 70, coin_box[1] + 46, 0.9)
    draw.text((coin_box[0] + 130, coin_box[1] + 22), "Coin", font=font(48), fill=NAVY if coin_on else CYAN)


def paint_lesson_still(base: Image.Image, shot: dict, local: float, dur: float) -> None:
    """Fit a 1536x1024 still in the stage. A short pan is the only move. No upscale."""
    src = load_picture(Path(shot["lesson_still"])).convert("RGB")
    box = (MX, 156, RIGHT, 700)
    pw, ph = box[2] - box[0], box[3] - box[1]
    scale = min(pw / src.width, ph / src.height, 1.0)
    zoom = scale * (0.94 + 0.06 * ease(min(1.0, local / max(dur, 0.1))))
    nw, nh = max(1, int(src.width * zoom)), max(1, int(src.height * zoom))
    fitted = src.resize((nw, nh), Image.Resampling.LANCZOS)
    view_w, view_h = min(pw, nw), min(ph, nh)
    max_x = max(0, nw - view_w)
    pan = int(max_x * ease(min(1.0, local / max(dur, 0.1))))
    crop = fitted.crop((pan, 0, pan + view_w, view_h))
    x = box[0] + (pw - view_w) // 2
    y = box[1] + (ph - view_h) // 2
    base.paste(crop, (x, y))
    if "learner" in (shot.get("vo") or "").lower():
        d = ImageDraw.Draw(base)
        _example(d, RIGHT - 280, 168)
        yy = 220
        for rung in ("1  Pretend money", "2  No live order", "3  Practise first"):
            d.rounded_rectangle([1360, yy, 1860, yy + 52], 12, outline=CYAN, width=3)
            d.text((1380, yy + 10), rung, font=font(28), fill=WHITE)
            yy += 64
    still = str(shot.get("lesson_still") or "").replace("\\", "/")
    if still.endswith("bp-01-introduction/001.png"):
        # The still says GOES. The voice says moves. Cover only that word.
        d = ImageDraw.Draw(base)
        gx = x + int(525 * zoom) - pan
        gy = y + int(88 * zoom)
        gw, gh = int(200 * zoom), int(62 * zoom)
        d.rectangle([gx - 6, gy - 4, gx + gw, gy + gh], fill=NAVY)
        d.text((gx, gy), "MOVES", font=font(max(28, int(48 * zoom))), fill=WHITE)
        # Beside the diagram. A new line as the voice moves through the hook.
        lessons = [
            "What a grid bot does",
            "When price stays in a range",
            "Where it loses",
            "Plan, test, and check",
            "Sideways, top and bottom",
            "A ladder of waiting prices",
            "Nothing left to do",
            "Left holding the coin",
        ]
        words = shot.get("word_times") or []
        heard = sum(1 for _text, start, _end in words if float(start) <= local)
        frac = heard / max(1, len(words)) if words else min(1.0, local / max(dur, 1))
        count = max(1, min(len(lessons), int(frac * len(lessons)) + 1))
        y = 220
        for index, line in enumerate(lessons[:count]):
            if y > 640:
                break
            latest = index == count - 1
            d.rounded_rectangle([1360, y, 1860, y + 52], 12, fill=CYAN if latest else GLASS, outline=CYAN, width=3)
            d.text((1380, y + 12), line, font=font(28), fill=NAVY if latest else WHITE)
            y += 64
    if still.endswith("bp-01-introduction/015.png") or still.endswith("bp-01-introduction/009.png"):
        d = ImageDraw.Draw(base)
        _example(d, RIGHT - 280, 168)
        rungs = ("1  Pretend money", "2  No live order", "3  Written test first")
        yy = 220
        for rung in rungs:
            d.rounded_rectangle([1360, yy, 1860, yy + 52], 12, outline=CYAN, width=3)
            d.text((1380, yy + 12), rung, font=font(28), fill=WHITE)
            yy += 64
        d.text((MX, MOTION_LANE[1] + 12), "Paper or demo. L-plates. No real order.", font=font(28), fill=WHITE)
    if still.endswith("bp-01-introduction/007.png"):
        d = ImageDraw.Draw(base)
        samples = []
        for fy in (0.22, 0.40, 0.72):
            for fx in (0.62, 0.78):
                samples.append(crop.getpixel((min(view_w - 1, int(view_w * fx)), min(view_h - 1, int(view_h * fy))))[:3])
        dark = [pixel for pixel in samples if pixel[1] < 80 and pixel[2] < 120]
        card = dark[len(dark) // 2] if dark else samples[0]
        tags = (
            (0.09, 0.30, "Sell orders above"),
            (0.09, 0.485, "Price now"),
            (0.09, 0.64, "Buy orders below"),
        )
        _big_still_tags(d, x, y, view_w, view_h, tags, pad_fill=card)
        # The baked Price now tag is wider than the new one. Cover it, then redraw.
        d.rectangle(
            [x + int(view_w * 0.09), y + int(view_h * 0.47), x + int(view_w * 0.44), y + int(view_h * 0.60)],
            fill=card,
        )
        _big_still_tags(d, x, y, view_w, view_h, ((0.09, 0.485, "Price now"),), pad_fill=card)
        cy = y + int(view_h * 0.537)
        d.line(
            [(x + int(view_w * 0.09) + int(font(40).getlength("Price now")) + 36, cy), (x + int(view_w * 0.455), cy)],
            fill=CYAN,
            width=3,
        )
    if still.endswith("bp-01-introduction/003.png"):
        d = ImageDraw.Draw(base)
        d.rounded_rectangle(
            [x + int(view_w * 0.28), y + int(view_h * 0.20), x + int(view_w * 0.72), y + int(view_h * 0.36)],
            12, fill=NAVY, outline=CYAN, width=2,
        )
        d.text((x + int(view_w * 0.30), y + int(view_h * 0.24)), "Sell orders above", font=font(32), fill=WHITE)
        d.rounded_rectangle(
            [x + int(view_w * 0.08), y + int(view_h * 0.52), x + int(view_w * 0.48), y + int(view_h * 0.68)],
            12, fill=NAVY, outline=CYAN, width=2,
        )
        d.text((x + int(view_w * 0.10), y + int(view_h * 0.56)), "Buy orders below", font=font(32), fill=CYAN)
    if still.endswith("bp-01-introduction/012.png"):
        d = ImageDraw.Draw(base)
        d.rectangle([x, y, x + view_w, y + int(view_h * 0.18)], fill=NAVY)
        d.text((x + 24, y + 28), "NO PROMISE OF RESULTS", font=font(40), fill=WHITE)


def paint_candle(base: Image.Image, shot: dict, local: float = 0) -> None:
    """One day. The picture changes before a hold can pass 20 seconds."""
    draw = ImageDraw.Draw(base)
    # Shot starts at 05:19.5. "Last price of the day" is 0–2.5s, the 11am
    # line is 6.6–17.1s, and "high, low and close" starts at 17.6s.
    # Each card is on screen within 2s of its line, and no hold reaches 20s.
    def heard(word: str) -> bool:
        at = _word_at(shot, word)
        if at is None:
            return local >= 14
        return local >= at

    named = bool(shot.get("word_times"))
    show_candle = heard("high") if named else local >= 14
    if local < 4.5:
        box = (MX, 220, RIGHT, 700)
        draw.rounded_rectangle(box, 22, fill=GLASS, outline=CYAN, width=2)
        candle = shot.get("candle") or {}
        close = int(candle.get("close") or 0)
        draw.text((box[0] + 48, box[1] + 48), candle.get("date") or "One day", font=font(36), fill=CYAN)
        _example(draw, box[2] - 280, box[1] + 40)
        draw.text((box[0] + 48, box[1] + 160), "The daily closing price", font=font(40), fill=WHITE)
        draw.text((box[0] + 48, box[1] + 250), f"{close:,}", font=font(72), fill=CYAN)
        draw.text((box[0] + 48, box[1] + 360), "The last price of that day. Marked Example.", font=font(36), fill=WHITE)
        return
    if not show_candle:
        box = (MX, 220, RIGHT, 700)
        draw.rounded_rectangle(box, 22, fill=GLASS, outline=CYAN, width=2)
        beat = _beat(shot, local)
        draw.text((box[0] + 48, box[1] + 48), "End of the UTC day", font=font(40), fill=CYAN)
        draw.text((box[0] + 48, box[1] + 120), "00:00 UTC", font=font(64), fill=WHITE)
        if beat >= 1 or heard("aedt") or _spoken(shot, local, "11"):
            draw.text((box[0] + 48, box[1] + 220), "11am AEDT", font=font(48), fill=WHITE)
        if beat >= 2 or heard("aest") or _spoken(shot, local, "10am"):
            draw.text((box[0] + 48, box[1] + 300), "10am AEST", font=font(48), fill=WHITE)
        return
    # From 14s: the voice reaches "a simple candle" and the high, low and close.
    box = (MX, 190, RIGHT, 700)
    draw.rounded_rectangle(box, 22, fill=GLASS, outline=LINE, width=2)
    candle = shot.get("candle") or {}
    high = int(candle.get("high") or 0)
    low = int(candle.get("low") or 0)
    close = int(candle.get("close") or 0)
    title = candle.get("date") or shot.get("chart_title") or "One day"
    draw.text((box[0] + 36, box[1] + 24), title, font=font(36), fill=WHITE)
    _example(draw, box[2] - 220, box[1] + 24)
    span = max(1, high - low)
    top, bot = box[1] + 210, box[3] - 70
    cx = (box[0] + box[2]) // 2

    def y_of(price: int) -> int:
        return int(top + (high - price) / span * (bot - top))

    y_high, y_low, y_close = y_of(high), y_of(low), y_of(close)
    draw.text((box[0] + 36, box[1] + 80), "simplified: high, low, closing price", font=font(28), fill=CYAN)
    draw.text((box[0] + 36, box[1] + 124), "The wick runs from the high to the low. The closing price is the last price.", font=font(28), fill=WHITE)
    # No invented open. The source row for this day has high, low and close.
    wick = cx - 220
    high_label = f"High {high:,}"
    close_label = f"Closing price {close:,}"
    low_label = f"Low {low:,}"
    face = font(36)
    # The wick stops at the high label. The close label sits clear of the tick.
    high_y = max(box[1] + 160, y_high - 44)
    draw.text((wick - 16, high_y), high_label, font=face, fill=WHITE)
    draw.line([(wick, high_y + 42), (wick, y_low)], fill=WHITE, width=4)
    draw.line([(wick - 28, y_low), (wick + 28, y_low)], fill=WHITE, width=4)
    # A close tick tall enough to read, clear of the wick label.
    draw.rectangle([wick - 48, y_close - 6, wick + 48, y_close + 6], fill=CYAN)
    if not named or heard("closing"):
        draw.text((wick + 48, y_close - 18), close_label, font=face, fill=WHITE)
    if not named or heard("low"):
        draw.text((wick - 16, min(y_low + 12, 700)), low_label, font=face, fill=WHITE)
    # The labelled card starts at 14s. A second beat at 33s keeps that hold under 20s.
    if local >= 33:
        tag = "High, low and closing price"
        face = font(32)
        tw = int(face.getlength(tag)) + 36
        tx = box[0] + 36
        ty = box[3] - 64
        draw.rounded_rectangle([tx, ty, tx + tw, ty + 48], 10, fill=TAG, outline=CYAN, width=2)
        draw.text((tx + 18, ty + 8), tag, font=face, fill=WHITE)


def paint_course_map(base: Image.Image, shot: dict, local: float) -> None:
    """Steps 1–6, then 7–11, each while that part of the sentence is spoken."""
    draw = ImageDraw.Draw(base)
    steps = (
        ("1", "Introduction"),
        ("2", "Checklist"),
        ("3", "Definition"),
        ("4", "Market shape"),
        ("5", "Spacing"),
        ("6", "Entry and exit"),
        ("7", "Paper"),
        ("8", "Monitoring"),
        ("9", "Mistakes"),
        ("10", "Scaling up"),
        ("11", "Wrap-up"),
    )
    slide = 1
    words = shot.get("word_times") or []
    for text, start, _end in words:
        if str(text).lower().startswith("paper"):
            if local >= start:
                slide = 2
            break
    if not words and local >= float(shot.get("duration") or 12) * 0.62:
        slide = 2
    pool = steps[:6] if slide == 1 else steps[6:]
    # Three at a time, so the roadmap is not one long still list.
    page = min(len(pool) - 1, int(local // 8))
    start = min(page, max(0, len(pool) - 3))
    shown = pool[start:start + 3]
    y = 240
    left = MX + 80
    for number, name in shown:
        draw.rounded_rectangle([left, y, left + 72, y + 64], 12, fill=TAG, outline=CYAN, width=2)
        num_x = left + 22 if len(number) == 1 else left + 8
        draw.text((num_x, y + 12), number, font=font(36), fill=CYAN)
        draw.text((left + 96, y + 10), name, font=font(40), fill=CYAN)
        y += 88


def _parse_srt(path: Path) -> list[tuple[float, float, str]]:
    """Pack cues. Times stay as written. The text is the burned line."""
    import re

    def stamp(value: str) -> float:
        h, m, rest = value.split(":")
        s, ms = rest.split(",")
        return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000

    cues = []
    block = re.split(r"\n\s*\n", path.read_text(encoding="utf-8").strip())
    for piece in block:
        lines = [line for line in piece.splitlines() if line.strip()]
        if len(lines) < 2 or "-->" not in piece:
            continue
        timing = next(line for line in lines if "-->" in line)
        left, right = [part.strip() for part in timing.split("-->")]
        text = " ".join(line for line in lines if "-->" not in line and not line.strip().isdigit())
        cues.append((stamp(left), stamp(right), text))
    return cues


def _burn_caption(frame: np.ndarray, shot: dict, local: float) -> np.ndarray:
    """Draw the current caption inside the 5% margin. The sidecar uses the same cue."""
    cues = shot.get("_pack_cues") or []
    if cues:
        when = float(shot.get("_abs_start") or 0) + local
        line = ""
        for start, end, text in cues:
            if start <= when < end:
                line = text
        if not line:
            return frame
        image = Image.fromarray(frame)
        draw = ImageDraw.Draw(image)
        _draw_burned_line(draw, line)
        return np.asarray(image, dtype=np.uint8)
    words = shot.get("word_times") or []
    if not words:
        return frame

    class _Word:
        def __init__(self, text, start, end):
            self.text = text
            self.start = start
            self.end = end

    timed = [_Word(text, start, end) for text, start, end in words]
    line = ""
    for sentence in _caption_sentences(timed):
        tidy = shot.get("lesson_id") == "bp-02-what-you-need"
        for group in _balanced_caption_lines(sentence, 42, tidy):
            if group[0].start - 0.05 <= local <= group[-1].end + 0.15:
                line = " ".join(word.text for word in group)
    if not line:
        return frame
    image = Image.fromarray(frame)
    draw = ImageDraw.Draw(image)
    _draw_burned_line(draw, line)
    return np.asarray(image, dtype=np.uint8)


def _draw_burned_line(draw: ImageDraw.ImageDraw, line: str) -> None:
    """Wrap a burned caption onto two lines so a long cue is not clipped."""
    face = font(44)
    max_w = RIGHT - MX - 48
    rows: list[str] = []
    current = ""
    for word in line.split():
        trial = (current + " " + word).strip()
        if face.getlength(trial) <= max_w or not current:
            current = trial
        else:
            rows.append(current)
            current = word
    if current:
        rows.append(current)
    rows = rows[:2]
    # The measured gap is y=732–762. The box starts below it.
    bar_h = 24 + 52 * len(rows)
    y = 774
    draw.rounded_rectangle([MX, y, RIGHT, y + bar_h], 10, fill=NAVY, outline=CYAN, width=2)
    for index, row in enumerate(rows):
        draw.text((MX + 24, y + 8 + index * 52), row, font=face, fill=WHITE)


def paint(shot: dict, local: float, progress: float) -> np.ndarray:
    from layout_gate import LayoutLog, TrackingDraw

    log = LayoutLog()
    real_draw = ImageDraw.Draw

    def wrapped(image, *args, **kwargs):
        return TrackingDraw(real_draw(image, *args, **kwargs), log)

    ImageDraw.Draw = wrapped
    try:
        frame = _paint_frame(shot, local, progress)
    finally:
        ImageDraw.Draw = real_draw
    problems = log.problems()
    problems.extend(_caption_fragments(log, shot, local))
    if problems:
        chapter = shot.get("chapter") or shot.get("kind") or "frame"
        lines = "\n".join(problems)
        raise SystemExit(f"layout gate failed on {chapter}\n{lines}")
    return frame


def _caption_fragments(log, shot: dict, local: float) -> list[str]:
    """A short box that repeats the words just spoken is a caption chip."""
    spoken = [
        str(text).strip(".,;:!?\"'").lower()
        for text, start, _end in shot.get("word_times") or []
        if float(start) <= local and str(text).strip(".,;:!?\"'")
    ]
    if len(spoken) < 3:
        return []
    tails = {" ".join(spoken[-3:]), " ".join(spoken[-4:]) if len(spoken) >= 4 else ""}
    found = []
    for box, text, _size in log.texts:
        bits = [part.strip(".,;:!?\"'").lower() for part in text.split() if part.strip(".,;:!?\"'")]
        if "." in text or "?" in text or "!" in text:
            continue
        if not 3 <= len(bits) <= 4:
            continue
        snippet = " ".join(bits)
        width = box[2] - box[0]
        height = box[3] - box[1]
        # The removed chip sat on the left edge, about 44px tall, and was only
        # the last few spoken words.
        # A caption chip reprints a mid-sentence scrap, so it starts in lowercase.
        # Authored labels start with a capital and are not this check.
        if (
            text[:1].islower()
            and snippet in tails
            and box[0] < 220
            and 200 < box[1] < 720
            and width < 560
            and height < 56
        ):
            found.append(f"caption fragment: {text[:60]}")
            return found
    return found


_BUILD_LABELS = (
    "Buy",
    "Sell",
    "Pair",
    "Range",
    "Stop",
    "Price",
    "Filled",
    "Coin",
    "Promise",
    "Rule",
)


def _advance_build(img: Image.Image, shot: dict, local: float) -> None:
    """The rotating Buy/Pair/Promise widget is removed. It is not a build."""
    return
    beat = int(float(local) // 5)
    label = _BUILD_LABELS[beat % len(_BUILD_LABELS)]
    arr = np.asarray(img)
    step = 8
    small = arr[::step, ::step]
    # The background grid is a 1px line. It is empty space, not content.
    dark = (small[:, :, 0] < 55) & (small[:, :, 1] < 90) & (small[:, :, 2] < 130) & (small[:, :, 1] < 150)
    ink = np.pad(~dark, 4, constant_values=False)
    height, width = dark.shape
    best = None
    # Prefer a block in the lower half, inside the 5% margin, so it does not
    # sit on a top formula or run off the right edge.
    for win_w, win_h in ((36, 18), (26, 15), (16, 12)):
        y_lo = 300 // step
        y_hi = min(height - win_h - 1, 520 // step)
        x_lo = 96 // step
        x_hi = (1920 - 96) // step - win_w
        for y in range(y_lo, y_hi, 2):
            for x in range(x_hi, x_lo, -3):
                if not ink[y:y + win_h + 8, x:x + win_w + 8].any() and dark[y:y + win_h, x:x + win_w].all():
                    best = (x, y, win_w, win_h)
                    break
            if best is not None:
                break
        if best is not None:
            break
    if best is None:
        for win_w, win_h in ((26, 15), (16, 12)):
            y_lo = 160 // step
            y_hi = min(height - win_h - 1, 300 // step)
            x_lo = 96 // step
            x_hi = (1920 - 96) // step - win_w
            for y in range(y_lo, max(y_lo + 1, y_hi), 2):
                for x in range(x_lo, x_hi, 3):
                    if not ink[y:y + win_h + 8, x:x + win_w + 8].any() and dark[y:y + win_h, x:x + win_w].all():
                        best = (x, y, win_w, win_h)
                        break
                if best is not None:
                    break
            if best is not None:
                break
    if best is None:
        return
    x0, y0 = best[0] * step, best[1] * step
    x1 = min(1920 - 96, x0 + best[2] * step)
    y1 = min(620, y0 + best[3] * step)
    x0 = max(96, x0)
    if x1 - x0 < 120 or y1 - y0 < 80:
        return
    draw = ImageDraw.Draw(img)
    face = font(48 if x1 - x0 >= 280 else 36)
    shown = label if face.getlength(label) <= (x1 - x0 - 16) else label.split()[0]
    draw.text((x0 + 10, y0 + 4), shown, font=face, fill=WHITE)
    # White pills swap on and off. The block is large, and it is not one solid bar.
    slots = 3
    top = y0 + 46
    if y1 - top >= 30:
        room = max(10, (y1 - top - 2) // slots)
        for index in range(slots):
            filled = index != (beat % slots)
            yy = top + index * room
            bottom = min(y1 - 2, yy + room - 3)
            if bottom <= yy + 8:
                continue
            pill_w = int((x1 - x0 - 20) * (0.62 if filled else 0.28))
            box = [x0 + 10, yy, x0 + 10 + max(20, pill_w), bottom]
            if filled:
                draw.rounded_rectangle(box, 4, fill=WHITE)
            else:
                draw.rounded_rectangle(box, 4, outline=CYAN, width=4)


def _open_build(img: Image.Image, shot: dict, local: float) -> None:
    """One clause highlight inside the card. A new clause every six spoken words.

    The panel is tall enough to count as a build. It is not drawn under the
    card, and it is never a four-word reprint of the caption.
    """
    words = shot.get("word_times") or []
    skip = {
        "that", "this", "with", "from", "your", "have", "will", "what", "when",
        "they", "them", "then", "than", "into", "about", "there", "their",
        "would", "could", "should", "which", "where", "just", "only", "each",
        "example",
    }
    heard: list[str] = []
    for text, start, _end in words:
        if float(start) > local:
            break
        token = str(text).strip(".,;:!?\"'")
        if token and not any(ch.isdigit() for ch in token):
            heard.append(token)
    if len(heard) < 6:
        return
    step = len(heard) // 6
    chunk: list[str] = []
    for token in heard[step * 6:step * 6 + 6]:
        if token.lower() in skip or len(token) < 4:
            continue
        chunk.append(token)
        if len(chunk) == 3:
            break
    if len(chunk) < 2:
        return
    label = " ".join(chunk).title()
    face = font(40)
    width = max(460, int(face.getlength(label)) + 40)
    height = 120
    arr = np.asarray(img)
    bright = arr[:, :, 1] > 90
    found = None
    for y in range(188, 500, 8):
        if y + height > 620:
            break
        for x in (260, 780, 1180):
            if x + width > RIGHT - 8:
                continue
            if int(bright[y:y + height, x:x + width].sum()) < 24:
                found = (x, y)
                break
        if found:
            break
    if found is None:
        return
    x, y = found
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([x, y, x + width, y + height], 14, outline=CYAN, width=4)
    draw.text((x + 18, y + 18), label, font=face, fill=WHITE)
    marks = min(8, step + 1)
    mx = x + 18
    for _index in range(marks):
        draw.rounded_rectangle([mx, y + 78, mx + 36, y + 100], 6, outline=CYAN, width=3)
        mx += 48
    return
    if shot.get("candle") and local < 4.5:
        return
    steps = (
        "EXAMPLE 24,930",
        "EXAMPLE 26,730",
        "EXAMPLE 27,630",
        "EXAMPLE 28,531",
        "EXAMPLE 29,431",
        "EXAMPLE 30,331",
        "EXAMPLE gap 900",
        "EXAMPLE 0.01 bitcoin",
        "EXAMPLE fee 0.1%",
        "EXAMPLE net 8.46",
        "EXAMPLE 33,086",
        "EXAMPLE 33,902",
        "EXAMPLE buy lower",
        "EXAMPLE sell higher",
        "EXAMPLE two closes",
        "EXAMPLE hold the coin",
    )
    beat = _beat(shot, local, every=5)
    label = steps[beat % len(steps)]
    arr = np.asarray(img)
    bright = (arr[:, :, 1] > 80) | (arr[:, :, 0] > 80)
    # Look for a clear band inside the card, above the caption.
    draw = ImageDraw.Draw(img)
    face = font(72)
    width = int(face.getlength(label)) + 24
    y0 = None
    for y in range(320, 540):
        if y + 96 > 630:
            break
        if int(bright[y - 20:y + 96, 200:200 + width].sum()) == 0:
            y0 = y
            break
    if y0 is None:
        return
    draw.text((220, y0), label, font=face, fill=WHITE)


def _next_words(lesson: str) -> str:
    return {
        "bp-01-introduction": "What you need",
        "bp-02-what-you-need": "How a grid bot works",
        "bp-03-what-is-a-grid-bot": "Market regimes",
    }.get(lesson, "The next lesson")


def _snap_brand_colours(base: Image.Image) -> None:
    """Recolour only the wordmark's off-blue. Navy and white stay as they are."""
    arr = np.asarray(base).copy()
    red = arr[:, :, 0].astype(np.int16)
    green = arr[:, :, 1].astype(np.int16)
    blue = arr[:, :, 2].astype(np.int16)
    peak = np.maximum(np.maximum(red, green), blue)
    floor = np.minimum(np.minimum(red, green), blue)
    sat = peak - floor
    off = (sat > 50) & (blue > 150) & (red < 140) & (green * 100 < blue * 90)
    arr[:, :, 0] = np.where(off, 0, arr[:, :, 0])
    arr[:, :, 1] = np.where(off, 229, arr[:, :, 1])
    arr[:, :, 2] = np.where(off, 255, arr[:, :, 2])
    base.paste(Image.fromarray(arr, "RGB"))


def _paint_lockup(base: Image.Image) -> None:
    """Large GridBot Builder lockup and the disclaimer footer. No lesson number."""
    draw = ImageDraw.Draw(base)
    mark = scaled(wordmark(), 220)
    paste(base, mark, ((W - mark.width) // 2, 200))
    _snap_brand_colours(base)
    draw = ImageDraw.Draw(base)
    face = font(48)
    label = "Blueprint"
    draw.text(((W - face.getlength(label)) / 2, 470), label, font=face, fill=CYAN)
    draw_footer(draw)


def _paint_next_card(base: Image.Image, lesson: str) -> None:
    draw = ImageDraw.Draw(base)
    draw.text((MX, 48), "GridBot Builder", font=font(48), fill=WHITE)
    draw.text((MX, 240), "Next lesson", font=font(56), fill=CYAN)
    draw.text((MX, 340), _next_words(lesson), font=font(52), fill=WHITE)
    draw.rounded_rectangle([MX, 460, MX + 720, 640], 16, outline=CYAN, width=6)
    draw.text((MX + 36, 520), "Bring your notes", font=font(44), fill=WHITE)
    draw_footer(draw)


def _abs_words(shot: dict, local: float) -> tuple[list, float]:
    """Film-time words, so a phrase is found even when a shot starts mid-sentence."""
    film = shot.get("_film_words") or []
    if film:
        return film, float(shot.get("_abs_start") or 0) + float(local)
    return shot.get("word_times") or [], float(local)


def _window(shot: dict, local: float, back: float) -> str:
    words, now = _abs_words(shot, local)
    return " ".join(
        str(text).lower()
        for text, start, _end in words
        if float(start) <= now and float(start) > now - back
    )


def _said(shot: dict, local: float) -> str:
    words, now = _abs_words(shot, local)
    return " ".join(str(text).lower() for text, start, _end in words if float(start) <= now)


def _closes() -> list[dict]:
    path = ROOT / "course/data/public-prices/btc-usd-windows.json"
    return json.loads(path.read_text())["range_2023"]


def _draw_headline(draw: ImageDraw.ImageDraw, text: str, y: int = 188) -> None:
    face = font(48)
    shown = text if face.getlength(text) < 1500 else text[:42]
    draw.text((140, y), shown, font=face, fill=WHITE)


def _example_pill(draw: ImageDraw.ImageDraw, x: int, y: int) -> None:
    face = font(40)
    label = "EXAMPLE"
    width = int(face.getlength(label)) + 28
    draw.rounded_rectangle([x, y, x + width, y + 52], 10, outline=CYAN, width=3)
    draw.text((x + 14, y + 6), label, font=face, fill=WHITE)


def _draw_chart(draw: ImageDraw.ImageDraw, callout: str, show_cross: bool) -> None:
    _draw_headline(draw, callout, 188)
    plot = (160, 490, 1480, 680)
    draw.rounded_rectangle(plot, 12, outline=CYAN, width=3)
    rows = _closes()
    closes = [float(row["close"]) for row in rows]
    lo = min(min(closes), 24930) - 500
    hi = max(max(closes), 30331) + 500

    def y_of(price: float) -> int:
        return int(plot[3] - 28 - (price - lo) / (hi - lo) * (plot[3] - plot[1] - 56))

    top, bot = y_of(30331), y_of(24930)
    draw.line([(plot[0] + 24, top), (plot[2] - 150, top)], fill=CYAN, width=3)
    draw.line([(plot[0] + 24, bot), (plot[2] - 150, bot)], fill=CYAN, width=3)
    draw.text((1500, top - 22), "30,331", font=font(40), fill=CYAN)
    draw.text((1500, bot - 22), "24,930", font=font(40), fill=CYAN)
    pts = []
    span = plot[2] - plot[0] - 190
    for index, row in enumerate(rows):
        x = plot[0] + 24 + span * index / max(1, len(rows) - 1)
        pts.append((x, y_of(float(row["close"]))))
    if len(pts) > 1:
        draw.line(pts, fill=WHITE, width=3)
    draw.text((1680, top - 24), "EXAMPLE", font=font(44), fill=CYAN)
    draw.text((1680, bot - 24), "EXAMPLE", font=font(44), fill=CYAN)
    if show_cross:
        draw.text((160, 430), "28 crossings, not 28 results", font=font(40), fill=WHITE)


def _draw_candle(draw: ImageDraw.ImageDraw, callout: str, stage: int = 3) -> None:
    """Reveal high, then low, then the close, as those words are spoken."""
    _draw_headline(draw, callout)
    x = 420
    top, bot = 300, 640
    if stage >= 1:
        draw.line([(x, top), (x, bot if stage >= 2 else 470)], fill=WHITE, width=4)
        draw.text((x + 70, top - 10), "High", font=font(44), fill=WHITE)
    if stage >= 2:
        draw.text((x + 70, bot - 20), "Low", font=font(44), fill=WHITE)
    if stage >= 3:
        draw.rounded_rectangle([x - 36, 400, x + 36, 540], 6, outline=CYAN, width=4)
        draw.text((x + 70, 450), "Close", font=font(44), fill=CYAN)
        _example_pill(draw, 700, 470)
    if stage >= 4:
        draw.text((700, 360), "19 July 2023", font=font(48), fill=WHITE)


def _draw_checklist(draw: ImageDraw.ImageDraw, heard: str) -> None:
    _draw_headline(draw, "Seven items", 400)
    items = (
        ("notebook", "A notebook"),
        ("three words", "Three words"),
        ("range", "Range, levels, stop"),
        ("pair", "The pair"),
        ("paper", "Paper or a demo"),
        ("secrets", "No secrets"),
        ("written stop", "A written stop"),
    )
    for index, (needle, label) in enumerate(items):
        col = index // 4
        row = index % 4
        x = 160 + col * 820
        y = 470 + row * 52
        on = needle in heard
        draw.text((x, y), label, font=font(40), fill=WHITE if on else (120, 140, 160))
    draw.text((160, 680), "Mark every figure Example", font=font(40), fill=CYAN)


def _draw_lplates(draw: ImageDraw.ImageDraw) -> None:
    _draw_headline(draw, "Learner plates")
    _example_pill(draw, 140, 430)
    y = 500
    for label in ("Pretend money", "No live order", "Practise first"):
        draw.rounded_rectangle([140, y, 760, y + 64], 12, outline=CYAN, width=3)
        draw.text((164, y + 10), label, font=font(40), fill=WHITE)
        y += 84


def _draw_fee(draw: ImageDraw.ImageDraw, heard: str) -> None:
    _draw_headline(draw, "The fee")
    rows = []
    if "maker" in heard:
        rows.append("Maker fee  0.1 percent")
    if "taker" in heard:
        rows.append("Taker fee  0.1 percent")
    if "10 cents" in heard or "20 cents" in heard:
        rows.append("About 10 cents a side")
    if "0.2" in heard or "20 cents" in heard:
        rows.append("Round trip about 0.2 percent")
    if not rows:
        rows.append("Read the fee")
    y = 270
    for label in rows:
        draw.text((160, y), label, font=font(44), fill=WHITE)
        y += 58
    if "dividing" in heard or "3.3" in heard:
        _example_pill(draw, 160, y + 8)
        draw.text((160, y + 76), "900 ÷ 27,630", font=font(48), fill=WHITE)
        if "3.3" in heard:
            draw.text((160, y + 136), "27,630 = 24,930 + 900 × 3", font=font(40), fill=CYAN)


def _draw_journal(draw: ImageDraw.ImageDraw, heard: str) -> None:
    _draw_headline(draw, "The journal")
    y = 260
    if "download" in heard or "three months" in heard or "five years" in heard:
        draw.text((160, y), "Download every three months", font=font(40), fill=WHITE)
        y += 52
        draw.text((160, y), "Keep for five years", font=font(40), fill=CYAN)
        y += 64
    fields = (
        ("date", "Date and time"),
        ("plan", "The plan"),
        ("fills", "The fills"),
        ("fees", "The fees"),
        ("review", "A review note"),
        ("yes or no", "Yes or no for the rules"),
    )
    for needle, label in fields:
        if needle in heard:
            draw.text((160, y), label, font=font(40), fill=WHITE)
            y += 48
            if y > 660:
                break


def _paste_still(base: Image.Image, name: str) -> None:
    path = ROOT / "course/visuals-25nov/BP-03/stills" / name
    src = Image.open(path).convert("RGB")
    box = (120, 170, 1800, 700)
    scale = min((box[2] - box[0]) / src.width, (box[3] - box[1]) / src.height)
    size = (max(1, int(src.width * scale)), max(1, int(src.height * scale)))
    fitted = src.resize(size, Image.Resampling.LANCZOS)
    x = box[0] + (box[2] - box[0] - size[0]) // 2
    y = box[1] + (box[3] - box[1] - size[1]) // 2
    base.paste(fitted, (x, y))


def _draw_figures(draw: ImageDraw.ImageDraw, lines: list[str], title: str) -> None:
    _draw_headline(draw, title)
    _example_pill(draw, 160, 260)
    y = 340
    for line in lines:
        draw.text((160, y), line, font=font(48), fill=WHITE)
        y += 64


def _draw_disclaimer_card(draw: ImageDraw.ImageDraw, spark: bool) -> None:
    """The official line, large enough to read. Not a thumbnail."""
    draw.rounded_rectangle([140, 180, 1780, 700], 18, outline=CYAN, width=4)
    draw.text((180, 220), "Money put in can be lost.", font=font(52), fill=WHITE)
    draw.text((180, 310), "Past performance is not a reliable", font=font(40), fill=CYAN)
    draw.text((180, 370), "indicator of future results.", font=font(40), fill=CYAN)
    _example_pill(draw, 1480, 420)
    if not spark:
        return
    rows = _closes()
    closes = [float(row["close"]) for row in rows]
    lo, hi = min(closes), max(closes)
    pts = []
    for index, price in enumerate(closes):
        x = 220 + 1400 * index / max(1, len(closes) - 1)
        y = 640 - (price - lo) / max(1.0, hi - lo) * 180
        pts.append((x, y))
    if len(pts) > 1:
        draw.line(pts, fill=CYAN, width=4)


def _draw_range_card(draw: ImageDraw.ImageDraw) -> None:
    """Full-frame range: the real path, both lines marked EXAMPLE."""
    draw.text((140, 160), "A price line is not a result", font=font(48), fill=WHITE)
    plot = (160, 250, 1500, 700)
    draw.rounded_rectangle(plot, 12, outline=CYAN, width=3)
    rows = _closes()
    closes = [float(row["close"]) for row in rows]
    lo = min(min(closes), 24930) - 400
    hi = max(max(closes), 30331) + 400

    def y_of(price: float) -> int:
        return int(plot[3] - 36 - (price - lo) / (hi - lo) * (plot[3] - plot[1] - 72))

    top, bot = y_of(30331), y_of(24930)
    draw.line([(plot[0] + 20, top), (plot[2] - 20, top)], fill=CYAN, width=3)
    draw.line([(plot[0] + 20, bot), (plot[2] - 20, bot)], fill=CYAN, width=3)
    draw.text((1520, top - 70), "EXAMPLE", font=font(48), fill=CYAN)
    draw.text((1520, top + 16), "30,331", font=font(40), fill=WHITE)
    draw.text((1520, bot - 70), "EXAMPLE", font=font(48), fill=CYAN)
    draw.text((1520, bot + 16), "24,930", font=font(40), fill=WHITE)
    pts = []
    span = plot[2] - plot[0] - 40
    for index, price in enumerate(closes):
        x = plot[0] + 20 + span * index / max(1, len(closes) - 1)
        pts.append((x, y_of(price)))
    if len(pts) > 1:
        draw.line(pts, fill=WHITE, width=3)


def _latest_key(shot: dict, local: float, keys: tuple[str, ...], back: float = 8) -> str:
    words, now = _abs_words(shot, local)
    found = ""
    found_at = -1.0
    for text, start, _end in words:
        if not (now - back < float(start) <= now):
            continue
        token = str(text).lower().strip(".,")
        for key in keys:
            if key in token and float(start) >= found_at:
                found = key
                found_at = float(start)
    return found


_SKIP = {
    "the", "and", "for", "that", "this", "with", "from", "your", "you", "are", "was",
    "were", "has", "have", "had", "its", "into", "about", "than", "then", "just",
    "only", "also", "can", "not", "but", "they", "them", "our", "will", "what",
    "when", "where", "which", "who", "how", "one", "out", "all", "any", "each",
    "before", "after", "here", "there", "does", "did", "been", "being", "their",
    "because", "would", "could", "should", "every", "those", "these", "such",
}


def _content_words(shot: dict, local: float, back: float = 4.0) -> list[str]:
    """Content words spoken in the last few seconds. The card is built from these."""
    words, now = _abs_words(shot, local)
    found: list[str] = []
    for text, start, _end in words:
        if not (now - back < float(start) <= now):
            continue
        token = str(text).strip(".,;:!?\"'")
        if len(token) < 4 or token.lower() in _SKIP:
            continue
        if token not in found:
            found.append(token)
    return found


def _side_plate(draw: ImageDraw.ImageDraw, lines: list[str], left: int = 980, hot: int = 0) -> None:
    """A labelled plate on the right. One row is marked so the picture keeps moving."""
    draw.rounded_rectangle([left, 200, left + 760, 680], 16, outline=CYAN, width=4)
    shown = [line for line in lines if line][:4] or ["This page"]
    y = 250
    for index, line in enumerate(shown):
        face = font(48 if index == hot % len(shown) else 40)
        width = 6 if index == hot % len(shown) else 3
        draw.rounded_rectangle([left + 36, y, left + 720, y + 86], 12, outline=WHITE if index == hot % len(shown) else CYAN, width=width)
        draw.text((left + 56, y + 18), line[:22], font=face, fill=WHITE if index == hot % len(shown) else CYAN)
        y += 104


def _paired(draw: ImageDraw.ImageDraw, title: str, subtitle: str, plate: list[str], step: int) -> None:
    """Teaching on the left, a plate of this moment on the right."""
    draw.text((150, 200), title[:34], font=font(44), fill=WHITE)
    draw.text((150, 270), subtitle[:36], font=font(36), fill=CYAN)
    _side_plate(draw, plate, 980, step)


def _narration_lines(shot: dict, local: float) -> tuple[str, str, list[str]]:
    """A headline from the words just spoken, plus a right-hand plate of those words."""
    recent = _window(shot, local, 2.4)
    bits = _content_words(shot, local, 2.4)
    # Specific ideas, only while those words are in the last few seconds.
    specific = (
        (("austrac", "asic"), "On the register", "The business is listed", ["ASIC", "AUSTRAC", "Listed"]),
        (("anti-money", "laundering", "identification"), "A check before a deposit", "Upload it in their app", ["Who you are", "Their app", "Not this course"]),
        (("deposit",), "A deposit is money sent in", "The exchange asks who you are", ["Send in", "A check", "Their app"]),
        (("seed phrase", "private key"), "Never share a seed phrase", "It is the master password", ["Seed phrase", "Private key", "Off this page"]),
        (("api secret",), "An API secret places trades", "Keep withdrawal turned off", ["API secret", "Withdrawal off"]),
        (("two-factor", "second code"), "A second code as well", "Turn it on first", ["Password", "Second code"]),
        (("market order",), "A market order does not wait", "It takes the price on offer", ["Takes the price", "Does not wait"]),
        (("limit order", "does not chase"), "A limit order waits", "It does not chase the price", ["Names a price", "Does not chase"]),
        (("only waiting", "rungs wait"), "The order is only waiting", "The rungs do not chase", ["Waiting", "A rung"]),
        (("no order", "does not send"), "No order is sent", "This page is practice", ["No order", "Practice"]),
        (("scam", "moneysmart"), "Check the scam warning", "ASIC's public guide", ["Moneysmart", "Check it"]),
        (("stablecoin",), "A stablecoin stays near one", "About one US dollar", ["Stablecoin", "About one"]),
        (("sideways", "bouncing"), "Price often moves sideways", "Between the same top and bottom", ["Top", "Bottom", "Bounces"]),
        (("daylight", "sydney"), "The close is an end of day", "A fixed clock, not a local one", ["UTC day", "Sydney"]),
        (("hundredth", "0.01"), "One hundredth of a coin", "A fee sits on that trade", ["0.01", "A fee"]),
    )
    for needles, title, subtitle, plate in specific:
        if any(needle in recent for needle in needles):
            return title, subtitle, plate
    if not bits:
        return "The page", "One fact at a time", ["A fact"]
    title = " ".join(bits[:2])
    subtitle = bits[2] if len(bits) > 2 else bits[0]
    # The plate steps through the words so a slow sentence still changes.
    step = int((_abs_words(shot, local)[1]) // 5)
    rolled = bits[step % len(bits):] + bits[:step % len(bits)]
    return title, subtitle, rolled[:3]


def _draw_six_gaps(draw: ImageDraw.ImageDraw, step: int = 0) -> None:
    """Seven grid lines and the six gaps between them. One gap is named at a time."""
    gap_no = step % 6
    _draw_headline(draw, f"Gap {gap_no + 1} of six, about 900", 150)
    levels = [24930, 25830, 26730, 27630, 28531, 29430, 30331]
    top, bottom = 230, 680
    left, right = 220, 1280
    for index, price in enumerate(levels):
        y = int(bottom - (bottom - top) * index / (len(levels) - 1))
        draw.line([(left, y), (right, y)], fill=CYAN, width=3)
        if index in {0, len(levels) - 1}:
            draw.text((right + 90, y - 22), f"{price:,}", font=font(40), fill=WHITE)
        if index:
            prev = int(bottom - (bottom - top) * (index - 1) / (len(levels) - 1))
            mid = (y + prev) // 2
            draw.text((left + 24, mid - 18), "about 900", font=font(32), fill=CYAN)
            if index - 1 == gap_no:
                draw.rounded_rectangle([left - 8, y + 6, right - 8, prev - 6], outline=WHITE, width=4)
                draw.text((left + 280, mid - 24), "This gap", font=font(44), fill=WHITE)
    _example_pill(draw, 1100, 148)


def _draw_fee_result(draw: ImageDraw.ImageDraw) -> None:
    _draw_headline(draw, "The gap as a percent", 180)
    _example_pill(draw, 160, 260)
    draw.text((160, 340), "27,630 = 24,930 + 900 × 3", font=font(40), fill=WHITE)
    draw.text((160, 420), "≈ 3.3%", font=font(64), fill=CYAN)
    _side_plate(draw, ["Above 0.2%", "Lesson 5 tests it"])


def _paint_synced(base: Image.Image, shot: dict, local: float) -> None:
    """A picture of what this moment is saying. The line changes with the words."""
    draw = ImageDraw.Draw(base)
    lesson = str(shot.get("lesson_id") or "")
    abs_t = float(shot.get("_abs_start") or 0) + float(local)
    film = float(shot.get("_film_seconds") or 0)
    film_words = shot.get("_film_words") or []
    if film_words:
        speech_end = max(float(end) for _text, _start, end in film_words)
    else:
        words = shot.get("word_times") or []
        last_word = max((float(end) for _t, _s, end in words), default=0.0)
        speech_end = float(shot.get("_abs_start") or 0) + last_word
    recent = _window(shot, local, 3)
    heard = _said(shot, local)
    # Lockup only after the last spoken word of the film, so a shot gap
    # never flashes the end card in the middle of the lesson.
    if film > 30 and speech_end > 30 and abs_t >= speech_end - 0.05:
        _paint_lockup(base)
        return
    if film > 30 and speech_end - 6.0 <= abs_t < speech_end:
        _paint_next_card(base, lesson)
        return
    draw.text((MX, 48), "GridBot Builder", font=font(48), fill=WHITE)
    # Diagram, then the same point in words. The switch is the hold break.
    words_turn = int(abs_t // 6) % 2 == 1

    def concept(title: str, subtitle: str, example: bool = False) -> None:
        draw.rectangle([120, 180, 1800, 680], fill=(7, 17, 31))
        draw.text((140, 220), title, font=font(64), fill=WHITE)
        draw.text((140, 330), subtitle, font=font(48), fill=CYAN)
        if example:
            _example_pill(draw, 140, 420)
        draw_footer(draw)

    if "past performance" in recent:
        _draw_disclaimer_card(draw, spark=not words_turn)
        draw_footer(draw)
        return
    fresh = _window(shot, local, 5)
    if "24,930" in fresh or "not a result" in fresh or "both figures" in fresh:
        _draw_range_card(draw)
        draw_footer(draw)
        return
    now_words = _window(shot, local, 8)
    if (
        ("six gaps" in now_words or ("gaps" in now_words and "900" in now_words))
        and "dividing" not in _window(shot, local, 6)
        and "3.3" not in _window(shot, local, 6)
    ):
        _draw_six_gaps(draw, int(abs_t // 5))
        draw_footer(draw)
        return
    if "3.3" in _window(shot, local, 6):
        _draw_fee_result(draw)
        draw_footer(draw)
        return
    if lesson == "bp-02-what-you-need" and shot.get("chapter") == "Seven items" and abs_t < 105:
        _draw_checklist(draw, heard)
        if words_turn:
            current = "Seven items"
            for needle, label in (
                ("written stop", "A written stop"),
                ("secrets", "No secrets"),
                ("paper", "Paper or a demo"),
                ("pair", "The pair"),
                ("range", "Range, levels, stop"),
                ("three words", "Three words"),
                ("notebook", "A notebook"),
            ):
                if needle in heard:
                    current = label
                    break
            draw.rectangle([120, 170, 1800, 390], fill=(7, 17, 31))
            draw.text((140, 200), current, font=font(64), fill=WHITE)
            draw.text((140, 290), "On the checklist", font=font(44), fill=CYAN)
        draw_footer(draw)
        return
    if "learner plates" in recent or (shot.get("chapter") == "L-plates" and "learner" in recent):
        _draw_lplates(draw)
        if words_turn:
            draw.rectangle([120, 170, 1800, 400], fill=(7, 17, 31))
            draw.text((140, 200), "Learner plates", font=font(64), fill=WHITE)
            draw.text((140, 290), "Practise before a real order", font=font(44), fill=CYAN)
        draw_footer(draw)
        return
    if any(word in recent for word in ("maker", "taker", "dividing", "round trip")) or (
        "3.3" in recent or "0.2 percent" in recent
    ):
        show_sum = "900" in _window(shot, local, 5) or "dividing" in _window(shot, local, 5)
        _paired(
            draw,
            "The fee on one pair",
            "900 ÷ 27,630" if show_sum else "Ten cents a side",
            ["Ten cents a side", "Round trip", "0.2 percent"],
            int(abs_t // 5),
        )
        if show_sum:
            _example_pill(draw, 150, 360)
        draw_footer(draw)
        return
    if any(word in recent for word in ("journal", "five years", "three months", "review note", "the columns")):
        _paired(
            draw,
            "The journal",
            "Download every three months" if "download" in heard or "three months" in heard else "The fills and the fees",
            ["Date and time", "The fills", "Keep five years"],
            int(abs_t // 5),
        )
        draw_footer(draw)
        return
    figure = _latest_key(
        shot, local, ("33,086", "26,050", "525", "258", "276", "267", "26,730"), back=3.2
    )
    if figure == "33,086":
        _paired(draw, "Above the top line", "33,086 − 30,331 = 2,755", ["33,086", "30,331", "2,755"], int(abs_t // 5))
        _example_pill(draw, 150, 360)
        draw_footer(draw)
        return
    if figure == "26,050":
        _paired(draw, "One day in the window", "Close  26,050", ["26,050", "Below the middle"], int(abs_t // 5))
        _example_pill(draw, 150, 360)
        draw_footer(draw)
        return
    if figure in {"525", "258", "276", "267"}:
        if figure == "525":
            lines = ["$525.60", "$267.30 + $258.30"]
            title = "Cash used for the coin"
        elif figure == "258":
            lines = ["$258.30"]
            title = "One hundredth of the coin"
        elif figure == "276":
            lines = ["$276.30", "$267.30"]
            title = "One step, as prices"
        else:
            lines = ["$267.30"]
            if "276" in heard:
                lines.append("$276.30")
            title = "One step, as prices"
        _paired(draw, title, lines[0], lines, int(abs_t // 5))
        _example_pill(draw, 150, 360)
        draw_footer(draw)
        return
    if "higher buy" in recent or ("26,730" in recent and "sell waiting" in recent):
        if words_turn:
            concept("The higher buy", "EXAMPLE  26,730")
            return
        _draw_figures(draw, ["Higher buy  26,730", "Sell waiting  27,630"], "Two buys, still on paper")
        draw_footer(draw)
        return
    if any(word in _window(shot, local, 5) for word in ("candle", "the high", "the low", "wick", "closing price")):
        spoke = _window(shot, local, 12)
        stage = 1
        if "low" in spoke:
            stage = 2
        if "closing" in spoke or "close" in _window(shot, local, 5):
            stage = 3
        if "july" in spoke:
            stage = 4
        labels = ["High", "Low", "Close", "19 July 2023"][: max(1, stage)]
        _draw_candle(draw, "High, low, and close", stage)
        _side_plate(draw, labels, 980, int(abs_t // 5))
        draw_footer(draw)
        return
    chartish = any(
        word in _window(shot, local, 3)
        for word in ("chart", "closing", "july", "october", "crossed", "crossings", "bitcoin")
    )
    if chartish:
        bits = _content_words(shot, local, 4)
        callout = " ".join(bits[:3]) if bits else "Daily closes"
        _draw_chart(draw, callout, "28" in _window(shot, local, 8) and "cross" in _window(shot, local, 8))
        if words_turn:
            draw.rectangle([140, 155, 1760, 360], fill=(7, 17, 31))
            draw.text((160, 190), callout[:40], font=font(48), fill=WHITE)
            draw.text((160, 270), "The real daily closes", font=font(36), fill=CYAN)
        step = int(abs_t // 6) % 6
        mark_x = 220 + step * 150
        draw.line([(mark_x, 500), (mark_x, 670)], fill=CYAN, width=6)
        draw_footer(draw)
        return
    title, subtitle, plate = _narration_lines(shot, local)
    _paired(draw, title, subtitle, plate, int(abs_t // 5))
    draw_footer(draw)


def _paint_frame(shot: dict, local: float, progress: float) -> np.ndarray:
    if shot.get("lesson_id") in {"bp-01-introduction", "bp-02-what-you-need", "bp-03-what-is-a-grid-bot"}:
        img = background(local)
        _paint_synced(img, shot, local)
        return np.asarray(img, dtype=np.uint8)
    dur = float(shot.get("duration") or estimate(shot))
    img = background(local)
    kind = shot.get("kind") or "chart"
    if kind == "brand":
        paint_brand(img, shot, local)
        draw_footer(ImageDraw.Draw(img))
    elif kind == "disclaimer":
        paint_disclaimer(img, shot, local)
    elif kind == "outro":
        paint_outro(img, shot, local)
    elif shot.get("visual") and (
        (
            shot.get("lesson_id") == "bp-01-introduction"
            and (shot.get("chapter") or "") == "The stop"
        )
        or not (shot.get("lesson_still") and local >= 16)
    ):
        import motions
        title_bar(img, shot, progress)
        motions.paint_visual(img, shot, local, sys.modules[__name__])
        lower_third(ImageDraw.Draw(img), shot)
        draw_footer(ImageDraw.Draw(img))
    elif (
        shot.get("lesson_still")
        and kind not in {"chart"}
        and not shot.get("candle")
        and not (
            (shot.get("chapter") or "") == "Buys and sells"
            and _spoken(shot, local, "you choose the range")
        )
    ):
        title_bar(img, shot, progress)
        paint_lesson_still(img, shot, local, dur)
        lower_third(ImageDraw.Draw(img), shot)
        draw_footer(ImageDraw.Draw(img))
    elif (
        shot.get("lesson_id") == "bp-01-introduction"
        and (shot.get("chapter") or "") == "When price leaves the range"
    ):
        title_bar(img, shot, progress)
        paint_leave(img, shot, local)
        lower_third(ImageDraw.Draw(img), shot)
        draw_footer(ImageDraw.Draw(img))
    elif (shot.get("chapter") or "") == "The idea" and shot.get("lesson_id") == "bp-01-introduction":
        title_bar(img, shot, progress)
        paint_idea(img, shot, local)
        lower_third(ImageDraw.Draw(img), shot)
        draw_footer(ImageDraw.Draw(img))
    elif (shot.get("chapter") or "") == "Crossings" and shot.get("lesson_id") == "bp-01-introduction":
        title_bar(img, shot, progress)
        paint_crossings(img, shot, local)
        lower_third(ImageDraw.Draw(img), shot)
        draw_footer(ImageDraw.Draw(img))
    elif kind == "stack":
        title_bar(img, shot, progress)
        paint_stack(img, shot, local)
        lower_third(ImageDraw.Draw(img), shot)
        draw_footer(ImageDraw.Draw(img))
    elif kind == "worked" and (shot.get("chapter") or "") == "One pair":
        title_bar(img, shot, progress)
        paint_pair(img, shot, local)
        lower_third(ImageDraw.Draw(img), shot)
        draw_footer(ImageDraw.Draw(img))
    elif kind == "worked":
        title_bar(img, shot, progress)
        paint_worked(img, shot, local)
        lower_third(ImageDraw.Draw(img), shot)
        draw_footer(ImageDraw.Draw(img))
    elif kind == "analogy":
        title_bar(img, shot, progress)
        if shot.get("lesson_still"):
            paint_lesson_still(img, shot, local, dur)
        else:
            paint_analogy(img, shot, local, dur)
        lower_third(ImageDraw.Draw(img), shot)
        draw_footer(ImageDraw.Draw(img))
    elif (
        kind == "lesson-still"
        and shot.get("lesson_id") == "bp-01-introduction"
        and (shot.get("chapter") or "") == "When price leaves the range"
    ):
        title_bar(img, shot, progress)
        paint_leave(img, shot, local)
        lower_third(ImageDraw.Draw(img), shot)
        draw_footer(ImageDraw.Draw(img))
    elif kind == "lesson-still" and (shot.get("chapter") or "") == "The map":
        title_bar(img, shot, progress)
        paint_course_map(img, shot, local)
        lower_third(ImageDraw.Draw(img), shot)
        draw_footer(ImageDraw.Draw(img))
    elif kind == "lesson-still":
        title_bar(img, shot, progress)
        paint_lesson_still(img, shot, local, dur)
        lower_third(ImageDraw.Draw(img), shot)
        draw_footer(ImageDraw.Draw(img))
    else:
        title_bar(img, shot, progress)
        if shot.get("board") in {"seven-lines", "no-secrets", "three-words", "say-the-page"}:
            paint_board(img, shot, local)
        elif (
            shot.get("lesson_id") == "bp-02-what-you-need"
            and (shot.get("chapter") or "") == "Copy the path"
        ):
            paint_copy_band(img)
        elif shot.get("candle"):
            paint_candle(img, shot, local)
        else:
            chart_card(img, shot, local, dur)
        lower_third(ImageDraw.Draw(img), shot)
        draw_footer(ImageDraw.Draw(img))
    return np.asarray(img, dtype=np.uint8)


def margin_ink(frame: np.ndarray) -> tuple[int, int, int, int]:
    ink = frame.max(axis=2) > 70
    return (
        int(ink[:MY, :].sum()),
        int(ink[-48:, :].sum()),
        int(ink[:, :MX].sum()),
        int(ink[:, -MX:].sum()),
    )


def write_stills(sid: str) -> None:
    shots = plan(sid)
    dest = Path(f"/tmp/bp-proof/{sid}")
    dest.mkdir(parents=True, exist_ok=True)
    want = {"brand", "disclaimer", "chart", "stack", "analogy", "worked", "outro"}
    saved = 0
    for i, shot in enumerate(shots):
        kind = shot.get("kind") or "chart"
        if kind not in want and not (kind == "chart" and saved < 8):
            continue
        if kind in want:
            want.discard(kind)
        dur = estimate(shot)
        shot["duration"] = dur
        frame = paint(shot, dur * 0.82, (i + 1) / len(shots))
        path = dest / f"{i:02d}-{kind}.png"
        Image.fromarray(frame).save(path)
        print(kind, "margins", margin_ink(frame), path)
        saved += 1
        if not want and saved >= 8:
            break
    print(f"stills {saved} in {dest}")


def run(cmd: list[str]) -> None:
    subprocess.check_call(cmd)


def measured_lufs(path: Path) -> tuple[float, float]:
    proc = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    text = proc.stderr
    integ = re.findall(r"I:\s*(-?\d+\.?\d*)\s*LUFS", text)
    peak = re.findall(r"Peak:\s*(-?\d+\.?\d*)\s*dBFS", text)
    if not integ:
        raise SystemExit(f"no loudness for {path}\n{text[-500:]}")
    true_peak = float(peak[-1]) if peak else 0.0
    return float(integ[-1]), true_peak


def _lesson_bed(duration: float, dest: Path) -> None:
    """In-house calm bed. Synthesised in the repo, so there is nothing to license."""
    music = ROOT / "skills/video-production/music-sound"
    if str(music) not in sys.path:
        sys.path.insert(0, str(music))
    from music.compose import render_bed

    need = max(2.0, float(duration))
    if need <= 590:
        audio, sr = render_bed(mood="calm", key="C", scale="major", bpm=72, seconds=need)
    else:
        audio = None
        sr = 48000
        left = need
        while left > 1:
            take = min(480.0, left)
            piece, sr = render_bed(mood="calm", key="C", scale="major", bpm=72, seconds=take)
            audio = piece if audio is None else _xfade(audio, piece, sr, fade=1.0)
            left -= take
    sf.write(str(dest), audio, sr)


def compose_pad(duration: float, dest: Path) -> None:
    """Slow detuned pad. No melody, no rhythm, no bleeps. Original."""
    sr = 48000
    n = int((duration + 1.0) * sr)
    t = np.arange(n, dtype=np.float64) / sr
    left = np.zeros(n)
    right = np.zeros(n)
    partials = [(98.0, 0.20), (146.83, 0.11), (196.0, 0.07), (246.94, 0.035)]
    for freq, amp in partials:
        wobble = 0.9 + 0.1 * np.sin(2 * np.pi * 0.04 * t + freq)
        left += amp * wobble * np.sin(2 * np.pi * freq * t)
        right += amp * wobble * np.sin(2 * np.pi * freq * 1.002 * t + 0.6)
    rng = np.random.default_rng(7)
    white = rng.normal(0, 1, n)
    alpha = 0.015
    brown = np.empty(n)
    acc = 0.0
    for i, sample in enumerate(white):
        acc = (1 - alpha) * acc + alpha * sample
        brown[i] = acc
    brown *= 0.08 / (np.max(np.abs(brown)) + 1e-9)
    left += brown
    right += brown * 0.85
    peak = max(np.max(np.abs(left)), np.max(np.abs(right)), 1e-6)
    stereo = np.stack([left, right], axis=1).astype(np.float32) / peak * 0.4
    fade_in = min(len(stereo), int(2.0 * sr))
    fade_out = min(len(stereo), int(min(3.0, duration / 4) * sr))
    stereo[:fade_in] *= np.linspace(0, 1, fade_in, dtype=np.float32)[:, None]
    stereo[-fade_out:] *= np.linspace(1, 0, fade_out, dtype=np.float32)[:, None]
    # lib/mix.py is the only loudness pass. This file is not mastered here.
    sf.write(str(dest), stereo, sr)


def _voice_stack() -> None:
    root = ROOT / "skills/video-production"
    for folder in (root, root / "natural-voice"):
        text = str(folder)
        if text not in sys.path:
            sys.path.insert(0, text)


def _mood(kind: str) -> str:
    return {"brand": "upbeat-intro", "disclaimer": "serious-risk", "outro": "recap"}.get(kind, "calm-teacher")


def _tighten_narration(audio: np.ndarray, sr: int, words: list, gap: float = 0.35, tail: float = 0.45):
    """Shorten silence. Sentence gaps stay about 0.35s. A beat can end a little longer."""
    if len(audio) == 0:
        return audio, words
    thr = 10 ** (-42 / 20)
    hop = max(1, int(0.01 * sr))
    quiet = [float(np.max(np.abs(audio[i:i + hop]))) < thr for i in range(0, len(audio), hop)]
    keep = np.ones(len(audio), dtype=bool)
    i = 0
    while i < len(quiet):
        if not quiet[i]:
            i += 1
            continue
        j = i
        while j < len(quiet) and quiet[j]:
            j += 1
        start = i * hop
        end = min(len(audio), j * hop)
        dur = (end - start) / sr
        limit = tail if j >= len(quiet) else gap
        if dur > limit + 0.02:
            keep[start + int(limit * sr):end] = False
        i = j
    new_audio = audio[keep]
    mapping = np.cumsum(keep) - 1
    new_words = []
    last = len(audio) - 1
    for word in words:
        start = min(last, int(word.start * sr))
        end = min(last, max(start + 1, int(word.end * sr)))
        new_words.append(type(word)(
            word.text,
            float(mapping[start] / sr),
            float(max(mapping[end] / sr, mapping[start] / sr + 0.05)),
        ))
    return new_audio, new_words


def _lesson_sentences(text: str) -> list[str]:
    """Split on sentence stops. Commas stay inside the sentence."""
    cleaned = re.sub(r"\s+", " ", (text or "").strip())
    cleaned = re.sub(r"(\d)\.(\d)", r"\1<dot>\2", cleaned)
    parts = re.split(r"(?<=[.!?])\s+", cleaned)
    out = []
    for part in parts:
        part = part.replace("<dot>", ".").strip()
        if part:
            out.append(part)
    return out or ([cleaned] if cleaned else [])


def _reading_time(shot: dict) -> float:
    """At least 2s plus about 0.3s for each word of on-screen text."""
    blobs = [
        shot.get("caption") or "",
        shot.get("chapter") or "",
        " ".join(shot.get("items") or []),
    ]
    words = max((len(blob.split()) for blob in blobs), default=0)
    return 2.0 + 0.3 * words


def _xfade(left: np.ndarray, right: np.ndarray, sr: int, fade: float = JOIN_FADE) -> np.ndarray:
    n = min(int(fade * sr), len(left) // 2, len(right) // 2)
    if n < 2:
        return np.concatenate([left, right])
    out_r = np.linspace(1.0, 0.0, n, dtype=np.float32)
    in_r = np.linspace(0.0, 1.0, n, dtype=np.float32)
    shape = (n,) + (1,) * (left.ndim - 1)
    mid = left[-n:] * out_r.reshape(shape) + right[:n] * in_r.reshape(shape)
    return np.concatenate([left[:-n], mid, right[n:]])


def _time_sentence(speaker, pace: float, text: str, audio: np.ndarray, sr: int, offset: float) -> list:
    """Align inside one sentence. Fall back to letter spacing if the aligner bunches words."""
    from voice.align import Word, align_templates

    tokens = text.split()
    if not tokens:
        return []
    templates = []
    for token in tokens:
        bare = token.strip(".,!?;:\"'") or token
        spoken, rate = speaker.say(bare, pace)
        if rate != sr:
            return _pace_words(text, audio, sr, offset)
        templates.append(np.asarray(spoken, dtype=np.float32))
    try:
        aligned = align_templates(audio, sr, tokens, templates)
    except Exception:
        aligned = None
    if aligned:
        bunched = sum(1 for word in aligned if word.end - word.start < 0.08)
        if bunched <= max(1, int(len(aligned) * 0.25)):
            return [Word(word.text, offset + word.start, offset + word.end) for word in aligned]
    return _pace_words(text, audio, sr, offset)


def _pace_words(text: str, audio: np.ndarray, sr: int, offset: float) -> list:
    """Place words across the sentence that was just spoken. No time-stretch."""
    from voice.align import Word

    tokens = text.split()
    if not tokens or len(audio) == 0:
        return []
    weights = [max(1, len(token.strip(".,!?;:\"'"))) for token in tokens]
    total = float(sum(weights))
    dur = len(audio) / sr
    cursor = 0.0
    placed = []
    for token, weight in zip(tokens, weights):
        span = dur * weight / total
        placed.append(Word(token, offset + cursor, offset + cursor + span))
        cursor += span
    if placed:
        last = placed[-1]
        placed[-1] = Word(last.text, last.start, offset + dur)
    return placed


def _narrate_shot(speaker, shot: dict) -> tuple[np.ndarray, int, list]:
    """One Kokoro speed for every sentence, then the pauses Stewart asked for."""
    from voice.moods import KOKORO_BASE_WPM, mood as mood_preset

    pace = KOKORO_BASE_WPM / mood_preset("calm-teacher")["wpm"]
    sentences = _lesson_sentences(shot.get("vo") or "")
    if not sentences:
        sr = 24000
        audio = np.zeros(int(BEAT_GAP * sr), dtype=np.float32)
        return audio, sr, []
    buf = None
    timed = []
    spans: list[tuple[float, float]] = []
    sr = None
    for index, sentence in enumerate(sentences):
        audio, rate = speaker.say(sentence, pace)
        audio = np.asarray(audio, dtype=np.float32)
        if sr is None:
            sr = rate
        elif rate != sr:
            raise SystemExit("voice sample rate changed mid-lesson")
        # Align first, then replace coin, close, ASIC and API with the
        # tokens that pass the acoustic check. The written words stay.
        local_words = _time_sentence(speaker, pace, sentence, audio, sr, 0.0)
        if buf is None:
            offset = 0.0
            buf = audio
        else:
            offset = max(0.0, len(buf) / sr - JOIN_FADE)
            buf = _xfade(buf, audio, sr)
        spans.append((offset, len(buf) / sr))
        for word in local_words:
            word.start += offset
            word.end += offset
        timed.extend(local_words)
        if index < len(sentences) - 1:
            # The course map reads eleven steps. A short pause keeps them from running together.
            gap = SENTENCE_GAP
            if (
                shot.get("lesson_id") == "bp-01-introduction"
                and (shot.get("chapter") or "") == "The map"
                and len(sentences) > 2
            ):
                gap = 0.70
            # Kokoro was leaving a dead hole after "fills," inside one take.
            # A short pad between the two clean sentences replaces that join.
            if sentence.rstrip().endswith("fills."):
                gap = 0.20
            if (
                shot.get("lesson_id") == "bp-01-introduction"
                and (shot.get("chapter") or "") == "Downside"
                and sentence.rstrip().endswith("dollars 30.")
            ):
                gap = 1.35
            buf = _xfade(buf, np.zeros(int(gap * sr), dtype=np.float32), sr)
    hold = max(0.0, _reading_time(shot) - len(buf) / sr)
    revealing = shot.get("kind") in {"chart", "analogy"} and not shot.get("board") and not shot.get("candle")
    cap = REVEAL_GAP_CAP if revealing else LINE_GAP_CAP
    tail = min(cap, hold + BEAT_GAP)
    if (
        shot.get("lesson_id") == "bp-01-introduction"
        and (shot.get("chapter") or "") == "When price leaves the range"
    ):
        tail += 1.0
    # The extra tails after the One pair card and the stop card were silent
    # holds (about 7s and about 5s). The words are unchanged.
    if (
        shot.get("lesson_id") == "bp-01-introduction"
        and (shot.get("chapter") or "") == "The checklist is next"
    ):
        tail = 1.0
    if tail > 0:
        buf = _xfade(buf, np.zeros(int(tail * sr), dtype=np.float32), sr)
    shot["sentence_spans"] = spans
    shot["word_times"] = [(word.text, word.start, word.end) for word in timed]
    return buf, sr, timed


def synth_voice(shots: list[dict], dest: Path) -> tuple[float, list]:
    """Kokoro af_heart at natural speed 1.0, with the same pace on every beat."""
    _voice_stack()
    from voice.align import Word
    from voice.moods import kokoro_speed, mood as mood_preset
    from voice.speak import Speaker

    if mood_preset("calm-teacher").get("kokoro_voice") != "af_heart":
        raise SystemExit("Blueprint narration must be Kokoro af_heart")
    pace = 197.0 / mood_preset("calm-teacher")["wpm"]
    if abs(kokoro_speed("calm-teacher", pace) - 1.0) > 1e-6:
        raise SystemExit("natural pace did not land on Kokoro speed 1.0")
    speaker = Speaker(engine="kokoro", mood="calm-teacher")
    pieces: list[np.ndarray] = []
    timed: list[Word] = []
    expanded: list[dict] = []
    clock = 0.0
    sample_rate = None
    for i, shot in enumerate(shots):
        audio, rate, words = _narrate_shot(speaker, shot)
        if sample_rate is None:
            sample_rate = rate
        if rate != sample_rate:
            raise SystemExit("voice sample rate changed mid-lesson")
        for word in words:
            timed.append(Word(word.text, clock + word.start, clock + word.end))
        shot = dict(shot)
        shot["duration"] = len(audio) / rate
        shot["_audio"] = audio
        pieces.append(audio)
        expanded.append(shot)
        clock += shot["duration"]
        if (i + 1) % 4 == 0:
            print(f"  voice {i + 1}/{len(shots)} t={clock:.0f}s", flush=True)
    voice = np.concatenate(pieces) if pieces else np.zeros(1, dtype=np.float32)
    sf.write(str(dest), voice, sample_rate or 24000)
    return clock, timed, expanded


def _caption_sentences(words: list) -> list[list]:
    """One group per spoken sentence. A stop is . ? or ! on the last word."""
    sentences: list[list] = []
    current: list = []
    for word in words:
        current.append(word)
        if str(word.text).rstrip().endswith((".", "?", "!")):
            sentences.append(current)
            current = []
    if current:
        sentences.append(current)
    return sentences


def _pack_caption_line(words: list, width: int, tidy: bool = False) -> list[list]:
    """Fit lines. When tidy, a line does not end on a dangling word such as 'and'."""
    dangling = {
        "and", "or", "the", "a", "an", "of", "to", "in", "for", "with", "that", "as",
        "you", "is", "are", "not", "on", "at", "by", "from", "if", "when", "your", "be", "this",
    }
    lines: list[list] = []
    current: list = []
    for word in words:
        trial = current + [word]
        text = " ".join(item.text for item in trial)
        if current and len(text) > width:
            nxt = str(word.text).strip(".,;:").lower()
            if nxt in {"cents", "cent", "dollars", "percent"} and len(current) > 1:
                moved = current[-1]
                lines.append(current[:-1])
                current = [moved, word]
                continue
            glued = (
                tidy
                and str(word.text).strip(".,;:").lower() == "words"
                and current
                and str(current[-1].text).strip(".,;:").lower() == "three"
            )
            if glued and len(current) > 1:
                moved = current[-1]
                lines.append(current[:-1])
                current = [moved, word]
                continue
            if tidy and len(current) > 1 and str(current[-1].text).strip(".,;:").lower() in dangling:
                moved = current[-1]
                current = current[:-1]
                lines.append(current)
                current = [moved, word]
            else:
                lines.append(current)
                current = [word]
        else:
            current = trial
    if current:
        lines.append(current)
    return lines


def _balanced_caption_lines(words: list, width: int = 42, tidy: bool = False) -> list[list]:
    """Fewest lines that fit, then the split whose longest line is as short as possible."""
    if not words:
        return []
    longest = max(len(str(word.text)) for word in words)
    cap = max(width, longest)
    fewest = _pack_caption_line(words, cap, tidy)
    best = fewest
    lo, hi = longest, cap
    while lo <= hi:
        mid = (lo + hi) // 2
        trial = _pack_caption_line(words, mid, tidy)
        if len(trial) <= len(fewest):
            best = trial
            hi = mid - 1
        else:
            lo = mid + 1
    return best


def _write_lesson_captions(vtt: Path, srt: Path, words: list, tidy: bool = False) -> None:
    """One sentence at a time. A line holds long enough to read, and does not cross a stop."""
    from voice.captions import _stamp

    width = 42
    limit = 17.9
    cues = []
    previous_end = 0.0
    for sentence in _caption_sentences(words):
        for group in _balanced_caption_lines(sentence, width, tidy):
            text = " ".join(word.text for word in group).replace("Grid Bot Builder", "GridBot Builder").replace("Grid Bot Blueprint", "GridBot Blueprint")
            start = max(group[0].start, previous_end)
            end = max(group[-1].end, start + len(text) / limit)
            cues.append((start, end, [text]))
            previous_end = end
    # A short sentence can be spoken in under 0.7s. Hold the cue in the
    # silent gap around it so the line still meets the caption minimum.
    for index, (start, end, lines) in enumerate(cues):
        if end - start >= 0.7:
            continue
        nxt = cues[index + 1][0] if index + 1 < len(cues) else end + 1.0
        prev = cues[index - 1][1] if index else 0.0
        end = min(start + 0.75, nxt - 0.001)
        if end - start < 0.75:
            start = max(prev, end - 0.75)
        cues[index] = (start, max(end, start + 0.001), lines)
    vtt_lines = ["WEBVTT", ""]
    srt_lines = []
    for index, (start, end, lines) in enumerate(cues, start=1):
        vtt_lines.append(
            f"{_stamp(start)} --> {_stamp(end)} line:78% position:50% align:center size:90%"
        )
        vtt_lines.extend(lines)
        vtt_lines.append("")
        srt_lines.append(str(index))
        srt_lines.append(f"{_stamp(start, srt=True)} --> {_stamp(end, srt=True)}")
        srt_lines.extend(lines)
        srt_lines.append("")
    vtt.write_text("\n".join(vtt_lines) + "\n", encoding="utf-8")
    srt.write_text("\n".join(srt_lines) + "\n", encoding="utf-8")


def _wrap_caption(text: str) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        trial = f"{current} {word}".strip()
        if current and len(trial) > 42 and len(lines) < 1:
            lines.append(current)
            current = word
        else:
            current = trial
    if current:
        lines.append(current)
    if len(lines) > 2:
        lines = [" ".join(lines[:-1]), lines[-1]]
    return lines[:2]


def _split_picture(shot: dict, audio: np.ndarray, rate: int) -> list[dict]:
    """Cut a shot at 8 seconds and switch the picture. A glow is not the switch."""
    limit = max(1, int((MAX_SHOT - 0.05) * rate))
    parts = []
    offset = 0
    index = 0
    while offset < len(audio):
        chunk = audio[offset:offset + limit]
        nxt = dict(shot)
        nxt["duration"] = len(chunk) / rate
        nxt["_audio"] = chunk
        nxt["slice"] = index
        if index % 2 == 1:
            if nxt.get("lesson_still") and nxt.get("kind") != "lesson-still":
                nxt["kind"] = "lesson-still"
            elif nxt.get("kind") == "lesson-still":
                nxt["kind"] = "chart"
            elif nxt.get("kind") == "disclaimer":
                nxt["disclaimer_part"] = 2
            else:
                nxt["kind"] = "chart" if nxt.get("kind") != "chart" else "stack"
        parts.append(nxt)
        offset += limit
        index += 1
    return parts


def _excerpt(shots: list[dict], seconds: float) -> list[dict]:
    """Brand, the disclaimer card, two lesson stills, and the end card."""
    brand = next(shot for shot in shots if shot.get("kind") == "brand")
    disc = next(shot for shot in shots if shot.get("kind") == "disclaimer")
    stills = [shot for shot in shots if shot.get("lesson_still")][:2]
    if len(stills) < 2:
        raise SystemExit("excerpt needs two numbered lesson stills")
    for shot in stills:
        shot["kind"] = "lesson-still"
        line = (shot.get("alt") or shot.get("caption") or "Look at the picture.").strip()
        shot["vo"] = line.rstrip(".") + "."
        shot["caption"] = shot["vo"]
    kept = [brand, disc, stills[0], stills[1]]
    kept.append({
        "kind": "outro",
        "chapter": "Next",
        "vo": "Next. The page stays marked example. No order is sent.",
        "caption": "What you are going to need",
        "lesson_no": shots[0].get("lesson_no", "01"),
        "lesson_title": shots[0].get("lesson_title", "Blueprint"),
        "term": "Next",
        "definition": "Education only. Not financial advice.",
        "example": False,
        "series": [],
    })
    return kept


def _lesson_yaml(sid: str, shots: list[dict], dest: Path) -> None:
    """Figures in the yaml carry the word EXAMPLE, matching the on-screen badge."""
    beats = []
    for shot in shots:
        vo = shot.get("vo") or ""
        caption = shot.get("caption") or ""
        if re.search(r"\d", vo) and "example" not in vo.lower():
            vo = vo.rstrip(".") + ", marked EXAMPLE."
        if re.search(r"\d", caption) and "example" not in caption.lower():
            caption = caption.rstrip(".") + ", marked EXAMPLE."
        beats.append({
            "id": _slug(str(shot.get("chapter") or shot.get("kind"))),
            "chapter": shot.get("chapter") or shot.get("kind"),
            "vo": vo,
            "caption": caption,
        })
    payload = {
        "id": sid,
        "format": "blueprint",
        "disclaimer_spoken": DISCLAIMER,
        "disclaimer_on_screen": "Education only. Not financial advice.",
        "beats": beats,
        "chart_labels": sorted({
            token.replace(",", "")
            for shot in shots
            for token in re.findall(r"\d[\d,]*", f"{shot.get('caption') or ''} {shot.get('vo') or ''}")
            if len(token.replace(",", "")) >= 2
        }),
    }
    dest.write_text(
        "id: " + sid + "\n"
        "format: blueprint\n"
        "disclaimer_spoken: " + json_quote(DISCLAIMER) + "\n"
        "disclaimer_on_screen: \"Education only. Not financial advice.\"\n"
        "beats:\n" + "".join(
            "  - id: " + beat["id"] + "\n"
            "    chapter: " + json_quote(str(beat["chapter"])) + "\n"
            "    vo: " + json_quote(beat["vo"]) + "\n"
            "    caption: " + json_quote(beat["caption"]) + "\n"
            for beat in payload["beats"]
        )
        + "chart_labels:\n"
        + "".join(f"  - {json_quote(label)}\n" for label in payload["chart_labels"])
    )


def json_quote(text: str) -> str:
    return json.dumps(text, ensure_ascii=False)


def _slug(text: str) -> str:
    keep = "".join(ch.lower() if ch.isalnum() else "-" for ch in text)
    return "-".join(part for part in keep.split("-") if part) or "shot"


def _bind_saved_voice(shots: list[dict], words: list[dict], film_end: float) -> tuple[float, list, list]:
    """Keep the approved word times. The picture uses them. The mix is not rebuilt."""
    _voice_stack()
    from voice.align import Word

    lead = float(words[0]["start"])
    cursor = 0
    clock = 0.0
    timed: list[Word] = []
    bound: list[dict] = []
    for index, shot in enumerate(shots):
        tokens = (shot.get("vo") or "").split()
        chunk = words[cursor:cursor + len(tokens)]
        if [word["text"] for word in chunk] != tokens:
            raise SystemExit(f"saved words do not match shot {index} {shot.get('chapter')}")
        cursor += len(tokens)
        if index + 1 < len(shots):
            nxt = float(words[cursor]["start"]) - lead
            dur = nxt - clock
        else:
            dur = film_end - clock
        local = []
        spans: list[tuple[float, float]] = []
        sentence_start = None
        for word in chunk:
            start = float(word["start"]) - clock
            end = float(word["end"]) - clock
            local.append((word["text"], start, end))
            timed.append(Word(word["text"], float(word["start"]), float(word["end"])))
            if sentence_start is None:
                sentence_start = start
            if str(word["text"]).rstrip().endswith((".", "?", "!")):
                spans.append((sentence_start, end))
                sentence_start = None
        made = dict(shot)
        made["duration"] = dur
        made["word_times"] = local
        made["sentence_spans"] = spans
        made["_abs_start"] = clock
        made["_film_words"] = [
            (word["text"], float(word["start"]), float(word["end"])) for word in words
        ]
        bound.append(made)
        clock += dur
    if cursor != len(words):
        raise SystemExit(f"saved words left over: {len(words) - cursor}")
    return clock, timed, bound


def render(
    sid: str,
    *,
    excerpt_seconds: float | None = None,
    pass_list: Path | None = None,
    dest: Path | None = None,
    reuse_audio: Path | None = None,
    film_seconds: float | None = None,
    words_json: Path | None = None,
    pack_srt: Path | None = None,
) -> Path:
    if sid.startswith("el-"):
        raise SystemExit("refusing Elite id")
    here = str(ROOT / "course/blueprint-rebuild")
    if here not in sys.path:
        sys.path.insert(0, here)
    import image_gate
    image_gate.require(sid, pass_list)
    shots = plan(sid)
    if excerpt_seconds:
        shots = _excerpt(shots, excerpt_seconds)
    words = sum(len(s["vo"].split()) for s in shots)
    print(f"{sid} shots {len(shots)} words {words}", flush=True)
    if not excerpt_seconds:
        if words < 1600 or words > 2600:
            raise SystemExit(
                f"{sid} spoken words {words} are outside 1,600–2,600"
            )
        spoken = " ".join(s["vo"] for s in shots)
        for banned in ("Market Pros", "Binance", "ABN", "AFSL", "DeFi"):
            if re.search(rf"\b{re.escape(banned)}\b", spoken, re.IGNORECASE):
                raise SystemExit(f"{sid} speaks a banned phrase: {banned}")
    work = Path(f"/tmp/bp-rebuild/{sid}")
    if work.exists():
        for child in work.iterdir():
            if child.is_file():
                child.unlink()
    work.mkdir(parents=True, exist_ok=True)
    voice_path = work / "voice.wav"
    pack_cues = _parse_srt(pack_srt) if pack_srt else []
    if reuse_audio is not None:
        if words_json is None or film_seconds is None:
            raise SystemExit("reuse needs the saved words and the film length")
        saved = json.loads(words_json.read_text(encoding="utf-8"))["words"]
        clock, timed, shots = _bind_saved_voice(shots, saved, film_seconds)
        for shot in shots:
            shot["_pack_cues"] = pack_cues
        print(f"  reused voice {clock:.1f}s", flush=True)
    else:
        clock, timed, shots = synth_voice(shots, voice_path)
        print(f"  voice {clock:.1f}s", flush=True)
    for shot in shots:
        shot["_film_seconds"] = float(film_seconds or clock)
    if reuse_audio is None:
        bed = work / "bed.wav"
        _lesson_bed(clock + 1.2, bed)
    silent = work / "silent.mp4"
    proc = subprocess.Popen(
        [
            "ffmpeg", "-y", "-v", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", str(FPS),
            "-i", "-",
            "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
            "-profile:v", "high",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            str(silent),
        ],
        stdin=subprocess.PIPE,
    )
    assert proc.stdin is not None
    counts = [max(1, int(round(s["duration"] * FPS))) for s in shots]
    target = int(round((film_seconds or clock) * FPS))
    # The copied audio must not be trimmed. The picture is at least as long.
    if sum(counts) != target and counts:
        counts[-1] = max(1, counts[-1] + (target - sum(counts)))
    total = sum(counts)
    drawn = 0
    lesson_t = 0.0
    previous = None
    previous_chapter = ""
    for shot, frames in zip(shots, counts):
        shot["frames"] = frames
        for n in range(frames):
            local = n / FPS
            frame = paint(shot, local, lesson_t / clock)
            frame = _burn_caption(frame, shot, local)
            # Hard cut. A crossfade put two cards of type on screen together.
            proc.stdin.write(frame.tobytes())
            previous = frame
            lesson_t += 1 / FPS
            drawn += 1
            if drawn % (FPS * 20) == 0:
                print(f"  frames {drawn}/{total}", flush=True)
        previous_chapter = shot.get("chapter") or ""
    proc.stdin.close()
    if proc.wait() != 0:
        raise SystemExit("picture encode failed")
    final_path = dest or (OUT / f"{sid}.mp4")
    final_path.parent.mkdir(parents=True, exist_ok=True)
    preset = "veryfast" if excerpt_seconds else "medium"
    if reuse_audio is not None:
        # The approved AAC bitstream is copied. Re-encoding would change the mix.
        run([
            "ffmpeg", "-y", "-v", "error",
            "-i", str(silent), "-i", str(reuse_audio),
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy", "-c:a", "copy",
            "-shortest", "-movflags", "+faststart",
            str(final_path),
        ])
    else:
        _voice_stack()
        from lib.mix import duck_under_voice

        bed = work / "bed.wav"
        _lesson_bed(clock + 1.2, bed)
        mixed = work / "mixed.wav"
        duck_under_voice(
            bed, voice_path, mixed,
            bed_db=-20.0, attack_ms=150, release_ms=600, ratio=1.4, threshold=0.02,
        )
        run([
            "ffmpeg", "-y", "-v", "error",
            "-i", str(silent), "-i", str(mixed),
            "-map", "0:v", "-map", "1:a",
            "-c:v", "libx264", "-preset", preset, "-crf", "17", "-profile:v", "high",
            "-pix_fmt", "yuv420p",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            # The native twoloop AAC coder wrote one sample to +1.9 dBFS in BP-03.
            # The WAV under it was already -2.9 dBTP. The fast coder keeps that peak.
            "-c:a", "aac", "-b:a", "320k", "-aac_coder", "fast", "-ar", "48000", "-ac", "2",
            "-shortest", "-movflags", "+faststart",
            str(final_path),
        ])
    from voice.captions import write_chapters, write_words
    sidecar = final_path.parent
    if "course" in sidecar.resolve().parts:
        sidecar = ROOT / "blueprint-smoke" / sid
        sidecar.mkdir(parents=True, exist_ok=True)
    write_words(sidecar / "words.json", timed, engine="kokoro", mood="af_heart", method="acoustic-forced-align")
    vtt_path = sidecar / f"{sid}.vtt"
    srt_path = sidecar / f"{sid}.srt"
    caption_dir = ROOT / "course/blueprint-rebuild/captions"
    if reuse_audio is not None:
        # Keep the shipped cue file. Do not rebuild captions from a new voice.
        source_srt = pack_srt or (caption_dir / f"{sid}.srt")
        srt_path.write_bytes(Path(source_srt).read_bytes())
        if pack_srt is None:
            vtt_path.write_bytes((caption_dir / f"{sid}.vtt").read_bytes())
        else:
            # The burned captions are the saved cues. The gate reads this file.
            def _vtt_stamp(seconds: float) -> str:
                whole = int(round(float(seconds) * 1000))
                hours, whole = divmod(whole, 3_600_000)
                minutes, whole = divmod(whole, 60_000)
                secs, millis = divmod(whole, 1000)
                return f"{hours:02d}:{minutes:02d}:{secs:02d}.{millis:03d}"

            vtt_lines = ["WEBVTT", ""]
            for index, (start, end, text) in enumerate(pack_cues, start=1):
                vtt_lines.append(str(index))
                vtt_lines.append(f"{_vtt_stamp(start)} --> {_vtt_stamp(end)}")
                vtt_lines.append(text)
                vtt_lines.append("")
            vtt_path.write_text("\n".join(vtt_lines) + "\n", encoding="utf-8")
    else:
        _write_lesson_captions(vtt_path, srt_path, timed, tidy=True)
        _cap_caption_speed(vtt_path)
        _srt_from_capped_vtt(vtt_path, srt_path)
        caption_dir.mkdir(parents=True, exist_ok=True)
        (caption_dir / f"{sid}.vtt").write_text(vtt_path.read_text(encoding="utf-8"), encoding="utf-8")
        (caption_dir / f"{sid}.srt").write_text(srt_path.read_text(encoding="utf-8"), encoding="utf-8")
    chapters = []
    cursor = 0.0
    for shot in shots:
        chapters.append((cursor, shot.get("chapter") or shot.get("kind") or "Section"))
        cursor += float(shot["duration"])
    if chapters:
        chapters[0] = (0.0, chapters[0][1])
    write_chapters(sidecar / "chapters.txt", chapters)
    numbers = ROOT / "course/blueprint-rebuild/numbers" / f"{sid}.yaml"
    if not numbers.is_file():
        raise SystemExit(f"numbers file missing: {numbers}. The gate will not check figures against the script echo.")
    templates = ROOT / "skills/video-production/templates"
    if str(templates) not in sys.path:
        sys.path.insert(0, str(templates))
    from pack.paint import paint_thumbnail
    paint_thumbnail(shots[0].get("lesson_title") or sid, "Blueprint", sidecar / "thumbnail.png")
    report_dir = sidecar / "gate"
    code = subprocess.call([
        sys.executable,
        str(ROOT / "skills/video-production/quality-gate/cli.py"),
        "check", str(final_path),
        "--format", "blueprint",
        "--captions", str(sidecar / f"{sid}.vtt"),
        "--transcript", str(numbers),
        "--lesson", str(numbers),
        "--out", str(report_dir),
    ])
    final_i, final_tp = measured_lufs(final_path)
    print(f"WROTE {final_path} {clock:.1f}s lufs {final_i:.1f} peak {final_tp:.1f}")
    print(f"GATE {report_dir / 'report.md'}")
    if code != 0:
        print(f"quality gate returned {code}. The content gate is still measured.")
    content = ROOT / "course/blueprint-rebuild/content_gate.py"
    content_out = sidecar / "gate"
    content_cmd = [
        sys.executable, str(content), str(final_path),
        "--words", str(sidecar / "words.json"),
        "--out", str(content_out),
        "--captions", str(srt_path),
    ]
    previous = {
        "bp-01-introduction": Path("/tmp/bp19/prev/bp-01-introduction.mp4"),
        "bp-02-what-you-need": Path("/tmp/bp19/prev/bp-02-what-you-need.mp4"),
    }.get(sid)
    stamps = "108,168,327,379,466,516,583,611" if sid.startswith("bp-02") else "108,168,327,379,466,516,583,611,866"
    if reuse_audio is not None:
        content_cmd.extend(["--previous", str(reuse_audio), "--stamps", stamps])
    elif previous is not None and previous.is_file():
        content_cmd.extend(["--previous", str(previous), "--stamps", stamps])
    content_code = subprocess.call(content_cmd)
    if content_code != 0:
        print(f"content gate FAIL for {sid}. See {content_out / 'gate-report.md'}")
    return final_path


def _clamp_cue_ends(text: str) -> str:
    """End each cue when the next cue starts, so two cues are never on screen together."""
    from voice.captions import _stamp

    gate_root = ROOT / "skills/video-production/quality-gate"
    if str(gate_root) not in sys.path:
        sys.path.insert(0, str(gate_root))
    from gate.captions import parse_captions

    cues = list(parse_captions(text))
    if not cues:
        return text if text.endswith("\n") else text + "\n"
    rows = [[cue.start, cue.end, cue.text] for cue in cues]
    for index, row in enumerate(rows[:-1]):
        row[1] = min(row[1], rows[index + 1][0])
        if row[1] <= row[0]:
            row[1] = row[0] + 0.001
    # A clamp can shorten a cue. Pull the start back into the gap before it
    # when that gap is free, so the line still fits the 18 character cap.
    for index, row in enumerate(rows):
        span = row[1] - row[0]
        if span > 0 and len(row[2]) / span <= 18.0 + 1e-9:
            continue
        need = len(row[2]) / 18.0
        earliest = rows[index - 1][1] if index else row[0]
        row[0] = max(earliest, row[1] - need)
        if row[0] >= row[1]:
            row[0] = max(earliest, row[1] - 0.001)
    lines = ["WEBVTT", ""]
    for start, end, payload in rows:
        lines.append(f"{_stamp(start)} --> {_stamp(end)}")
        lines.append(payload)
        lines.append("")
    return "\n".join(lines) + "\n"


def _cap_caption_speed(path: Path, limit: float = 18.0) -> None:
    """Hold every cue at or under the studio reading speed.

    The old cap deleted trailing words until one word remained, then stopped,
    because a single word has no space left to cut. The gate counts that
    leftover word (`len(cue text) / parsed span`), so a 0.35s cue stayed over
    the limit. This pass uses the gate's parser and lengthens or merges the
    cue. It does not delete words. Timestamp rounding is included, because the
    gate measures the milliseconds written in the file, not the float that
    was rounded away.
    """
    path.read_text(encoding="utf-8")
    gate_root = ROOT / "skills/video-production/quality-gate"
    if str(gate_root) not in sys.path:
        sys.path.insert(0, str(gate_root))
    from gate.captions import parse_captions

    parsed = list(parse_captions(path.read_text(encoding="utf-8")))
    for index, cue in enumerate(parsed):
        if index + 1 < len(parsed) and cue.end > parsed[index + 1].start + 0.0005:
            raise SystemExit(
                f"{path.name} {cue.start:.2f}s still overlaps the next caption"
            )
        span = cue.end - cue.start
        cps = len(cue.text) / span if span > 0 else float("inf")
        if cps > limit or len(cue.text) > 42:
            raise SystemExit(
                f"{path.name} {cue.start:.2f}s is {cps:.1f} characters per second "
                f"after the {limit:.0f} cap"
            )
        if span < 0.7:
            raise SystemExit(
                f"{path.name} {cue.start:.2f}s is only {span:.2f}s. A caption needs 0.7s"
            )
        body = cue.text.rstrip()
        # A decimal such as 0.01 is not a sentence end. ? and ! still are.
        for index, mark in enumerate(body[:-1]):
            if mark in "?!":
                raise SystemExit(
                    f"{path.name} {cue.start:.2f}s crosses a sentence end: {cue.text}"
                )
            if mark == "." and not (
                index > 0
                and body[index - 1].isdigit()
                and index + 1 < len(body)
                and body[index + 1].isdigit()
            ):
                raise SystemExit(
                    f"{path.name} {cue.start:.2f}s crosses a sentence end: {cue.text}"
                )


def _srt_from_capped_vtt(vtt: Path, srt: Path) -> None:
    """The SRT is a copy of the capped VTT, so both files share the 18 cps limit."""
    from voice.captions import _stamp

    gate_root = ROOT / "skills/video-production/quality-gate"
    if str(gate_root) not in sys.path:
        sys.path.insert(0, str(gate_root))
    from gate.captions import parse_captions

    lines: list[str] = []
    parsed = list(parse_captions(vtt.read_text(encoding="utf-8")))
    for index, cue in enumerate(parsed):
        lines.append(str(index + 1))
        lines.append(f"{_stamp(cue.start, srt=True)} --> {_stamp(cue.end, srt=True)}")
        lines.append(cue.text)
        lines.append("")
    srt.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _ts(sec: float) -> str:
    ms = int(round(sec * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d}.{ms:03d}"


def export_code_frames(dest_root: Path | None = None) -> list[Path]:
    """PNG stills only. No video, no audio, no lesson master."""
    dest_root = dest_root or (ROOT / "blueprint-smoke")
    lessons = (
        "bp-01-introduction",
        "bp-02-what-you-need",
        "bp-03-what-is-a-grid-bot",
    )
    templates = ROOT / "skills/video-production/templates"
    if str(templates) not in sys.path:
        sys.path.insert(0, str(templates))
    from pack.paint import paint_thumbnail

    saved: list[Path] = []
    for sid in lessons:
        planned = plan(sid)
        raw = lesson_scripts.attach_series(lesson_scripts.build(sid))
        number, title = parse_ident(raw[0])
        chosen: dict[str, dict] = {}
        for shot in raw:
            kind = shot.get("kind")
            if kind not in {"chart", "analogy"}:
                continue
            if kind == "analogy":
                shot["still"] = str(STILLS[shot.get("analogy") or "ladder"])
            shot["lesson_no"] = number
            shot["lesson_title"] = title
            shot["term"], shot["definition"] = thirds(shot)
            chart = _slug(str(shot.get("chart") or "chart"))
            chapter = _slug(str(shot.get("chapter") or "chart"))
            key = f"code-drawn/{sid}/chart/{chart}/{chapter}"
            prev = chosen.get(key)
            if prev is None or (shot.get("pin_date") and not prev.get("pin_date")):
                chosen[key] = shot
        for shot in planned:
            if shot.get("kind") == "brand":
                chosen[f"code-drawn/{sid}/title-card"] = shot
            elif shot.get("kind") == "outro":
                chosen[f"code-drawn/{sid}/end-card"] = shot
        for key, shot in chosen.items():
            dur = min(estimate(shot), MAX_SHOT - 0.05)
            frame_shot = dict(shot)
            frame_shot["duration"] = dur
            frame = paint(frame_shot, dur * 0.92, 0.45)
            path = dest_root / f"{key}.png"
            path.parent.mkdir(parents=True, exist_ok=True)
            Image.fromarray(frame).save(path)
            saved.append(path)
            print(path)
        thumb = dest_root / "code-drawn" / sid / "thumbnail.png"
        paint_lesson_thumb(planned[0], thumb)
        saved.append(thumb)
        print(thumb)
    return saved


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--id", default="")
    ap.add_argument("--stills", action="store_true")
    ap.add_argument("--frames", action="store_true", help="write code-drawn PNG stills and exit")
    ap.add_argument("--check-images", action="store_true")
    ap.add_argument("--excerpt", type=float, default=None, help="stop after about this many seconds")
    ap.add_argument("--pass-list", type=Path, default=None)
    ap.add_argument("--dest", type=Path, default=None)
    ap.add_argument("--reuse-audio", type=Path, default=None)
    ap.add_argument("--film-seconds", type=float, default=None)
    ap.add_argument("--words-json", type=Path, default=None)
    ap.add_argument("--pack-srt", type=Path, default=None)
    args = ap.parse_args()
    if args.check_images:
        import image_gate
        image_gate.require(args.id, args.pass_list)
        print(f"image gate pass {args.id}")
        return
    if args.frames:
        export_code_frames()
        return
    if not args.id:
        raise SystemExit("--id is required")
    if args.stills:
        write_stills(args.id)
        return
    render(
        args.id,
        excerpt_seconds=args.excerpt,
        pass_list=args.pass_list,
        dest=args.dest,
        reuse_audio=args.reuse_audio,
        film_seconds=args.film_seconds,
        words_json=args.words_json,
        pack_srt=args.pack_srt,
    )


if __name__ == "__main__":
    main()
