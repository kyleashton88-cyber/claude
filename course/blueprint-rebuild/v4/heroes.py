"""The pass-list hero cards for BP-04 to BP-11, drawn from their approved labels.

Each card is a list of rows that build one per beat while the narration is on
that card, so the picture changes at least every 8 seconds. Every figure is
taken from the approved pass-list label for that card. Triggers are phrases
from the signed spoken script; a card appears on the first beat that says one.
"""
from __future__ import annotations

import re

from PIL import ImageDraw

from style import (CYAN, DIM, GLASS, LINE, STAGE, WHITE, Log, example_badge, font, glass, one_line, strike,
                   text_block, text_w)

# Row kinds: ("head", text) ("kv", label, value) ("text", text) ("sum", text) ("strike", text)
# ("note", text) ("blank", label)


def H(id, triggers, title, rows, example=True, layout="rows", extra=None, hold=6):
    return {"id": id, "triggers": triggers, "title": title, "rows": rows, "example": example,
            "layout": layout, "extra": extra or {}, "hold": hold}


HEROES = {
    "04": [
        H("04-1", [r"teaches three shapes"], "Three shapes", [], example=False, layout="shapes"),
        H("04-2", [r"bottom line is", r"top line is 30,331"], "The summer range", [
            ("kv", "Top line", "30,331"), ("kv", "Bottom line", "24,930"),
            ("sum", "30,331 − 24,930 = 5,401"), ("sum", "5,401 ÷ 6 gaps ≈ 900"),
            ("note", "Near the top or bottom = within one gap, about 900"),
        ]),
        H("04-3", [r"eight near the top"], "Counting the ends", [
            ("kv", "Near the top", "at least 29,431"),
            ("text", "8 closing prices: 19, 20, 21, 22, 23 July · 1, 8, 9 August"),
            ("kv", "Near the bottom", "at most 25,830"),
            ("text", "5 closing prices: 1, 4, 5, 6, 11 September"),
            ("strike", "four and four"),
        ]),
        H("04-4", [r"23 October 2023", r"33,086"], "The later path", [
            ("kv", "23 Oct 2023 closing price", "33,086"),
            ("kv", "14 Mar 2024 closing price", "71,397"),
            ("sum", "71,397 − 33,086 = 38,311"),
            ("note", "It left the summer lines and kept going: a trend on these dates"),
        ]),
        H("04-5", [r"March 2020", r"7,911"], "March 2020", [
            ("kv", "11 Mar closing price", "about 7,911"),
            ("kv", "12 Mar closing price", "about 4,971"),
            ("sum", "Drop of about 37 percent"),
            ("kv", "13 Mar high / low", "5,838 / 4,107"),
            ("sum", "Width 5,838 − 4,107 = 1,731"),
            ("note", "13 Mar closed at 5,564, higher than 12 Mar"),
        ]),
        H("04-6", [r"not sorted"], "Your label", [
            ("text", "Shape name + the dates you looked at"),
            ("note", "Ranging market · 19 Jul 2023 to 16 Oct 2023"),
            ("text", "Or write:"), ("head", "“not sorted” + the dates"),
        ], example=False),
    ],
    "05": [
        H("05-1", [r"seven lines", r"six gaps"], "The ladder", [], layout="ladder",
          extra={"levels": [24930, 25830, 26730, 27630, 28531, 29431, 30331], "gap": "about 900"}),
        H("05-2", [r"0\.2673", r"54 cents", r"fee"], "What one buy and sell costs", [
            ("kv", "Buy fee at 26,730 on 0.01 coin", "0.2673"),
            ("kv", "Sell fee at 27,630 on 0.01 coin", "0.2763"),
            ("sum", "0.2673 + 0.2763 = 0.5436"),
            ("note", "About 54 cents on 0.01 coin · US$54.36 on a whole coin"),
            ("strike", "Shortcut: 27,630 × 0.2% ≈ 55"),
        ]),
        H("05-3", [r"30,000"], "A round top misses", [
            ("kv", "Round top", "30,000"), ("kv", "Real top", "30,331"),
            ("sum", "30,331 − 30,000 = 331 above the round number"),
        ]),
        H("05-4", [r"equal dollar", r"\b125\b"], "Equal-dollar steps", [
            ("chips", ["100", "125", "150", "175", "200"]), ("note", "Each step adds the same 25"),
        ]),
        H("05-5", [r"equal percent", r"118\.9"], "Equal-percent steps", [
            ("chips", ["100", "118.9", "141.4", "168.2", "200"]), ("note", "Each step grows by the same percent"),
        ]),
        H("05-6", [r"[Ss]elf-check", r"[Cc]heck yourself"], "Self-check", [], example=False, layout="selfcheck"),
    ],
    "06": [
        H("06-1", [r"[Ff]inish rule", r"two columns"], "Before and finish", [], layout="twocol", extra={
            "left": ("Before", [("kv", "7 Oct 2023 close", "27,969")]),
            "right": ("Finish", [("kv", "23 Oct 2023 close", "33,086"), ("kv", "Confirmed 24 Oct 2023", "33,902")]),
            "foot": ("blank", "Size"),
        }),
        H("06-2", [r"2,755"], "Leaving the range", [
            ("sum", "23 Oct: 33,086 − 30,331 = 2,755 above the top"),
            ("sum", "24 Oct: 33,902 − 30,331 = 3,571 above the top"),
            ("note", "Still outside on 24 Oct, so the finish rule is confirmed"),
            ("sum", "7 Oct: 30,331 − 27,969 = 2,362 under the top"),
            ("sum", "7 Oct: 27,969 − 27,630 = 339 over the middle"),
        ]),
        H("06-3", [r"27,969 is (inside|between)", r"between 24,930"], "Inside", [], layout="inside",
          extra={"value": 27969, "low": 24930, "high": 30331, "mid": 27630}),
        H("06-4", [r"[Ss]elf-check", r"[Cc]heck yourself"], "Self-check", [], example=False, layout="selfcheck"),
    ],
    "07": [
        H("07-1", [r"[Pp]air", r"paper screen"], "Your page", [
            ("kv", "Pair", "bitcoin"), ("kv", "Top", "30,331"), ("kv", "Bottom", "24,930"),
            ("kv", "Gaps", "six"), ("note", "Two sentences: the start rule and the finish rule"),
        ]),
        H("07-2", [r"enter six", r"[Ss]even grids"], "Lines and gaps", [], layout="ladder",
          extra={"levels": [24930, 25830, 26730, 27630, 28531, 29431, 30331], "gap": "", "words": "7 lines · 6 gaps · enter six"}),
        H("07-3", [r"did not write"], "A size you did not write", [
            ("strike", "Size: filled in"), ("note", "The page did not write this. Clear it."),
        ], example=False),
        H("07-4", [r"[Cc]ontract"], "Spot only", [
            ("kv", "Spot", "a coin you hold"), ("strike", "Contract: a trade on the price"),
            ("note", "Contracts are not this lesson"),
        ], example=False),
        H("07-5", [r"[Ss]elf-check", r"[Cc]heck yourself"], "Self-check", [], example=False, layout="selfcheck",
          extra={"last": "Nothing is sent."}),
    ],
    "08": [
        H("08-1", [r"7 October 2023"], "Card A · 7 October 2023", [
            ("kv", "Inside the range?", "yes"), ("kv", "Side", "above 27,630 by 339"),
            ("kv", "Stop met?", "no"),
        ]),
        H("08-2", [r"Card B", r"first closing price outside"], "Card B · 23 October 2023", [
            ("kv", "Closing price", "33,086"), ("kv", "Outside", "above 30,331 by 2,755"),
            ("kv", "Side", "not asked"), ("kv", "Rule", "first closing price outside: warning"),
            ("note", "24 Oct closed at 33,902, still outside (3,571 above): stop fired 24 Oct"),
        ]),
        H("08-3", [r"review record"], "The fourth row", [
            ("head", "Review record, not a target"),
            ("text", "You can leave the fourth row blank."),
            ("text", "Four words. No score."),
            ("text", "The three answers are the check."),
        ], example=False),
        H("08-4", [r"then you close", r"close the (card|page)"], "When to stop", [
            ("text", "Inside the range?"),
            ("text", "Which side of the middle?"),
            ("text", "Is the stop still in force?"),
            ("head", "Then close the page"),
        ], example=False),
        H("08-5", [r"alert"], "No alerts", [
            ("head", "This course does not run an alert service"), ("text", "You check the page yourself"),
        ], example=False),
    ],
    "09": [
        H("09-1", [r"blank stop"], "Mistake one: a blank stop", [], layout="twocol", extra={
            "left": ("Start", [("text", "Range 24,930 to 30,331")]),
            "right": ("Finish", [("blank", "empty")]),
            "foot": ("note", "Belongs there: finish if a closing price is outside, then confirmed the next day · 23 Oct 2023"),
        }),
        H("09-2", [r"30,000"], "Mistake two: a round top", [
            ("kv", "Round box top", "30,000"), ("kv", "Real top", "30,331"),
            ("sum", "The real top sits 331 above the box"),
        ]),
        H("09-3", [r"counted as a gap", r"seven gaps"], "Mistake three: lines vs gaps", [], layout="ladder",
          extra={"levels": [24930, 25830, 26730, 27630, 28531, 29431, 30331], "gap": "", "words": "7 marks · 6 gaps · not 7 gaps"}),
        H("09-4", [r"[Pp]ass one", r"three passes"], "Three passes", [
            ("kv", "Pass one", "the stop"), ("kv", "Pass two", "the top"), ("kv", "Pass three", "the six gaps"),
        ], example=False),
        H("09-5", [r"corrected page says"], "The corrected page", [
            ("kv", "Range", "24,930 to 30,331"), ("kv", "Gaps", "six, about 900 each"),
            ("kv", "Stop rule", "written before the start"),
        ]),
    ],
    "10": [
        H("10-1", [r"56,555", r"second page"], "Two pages", [], layout="twocol", extra={
            "left": ("Page one", [("kv", "Range", "24,930 to 30,331"), ("kv", "Left", "23 Oct 2023"),
                                  ("kv", "Stop confirmed", "24 Oct 2023")]),
            "right": ("Page two", [("kv", "Range", "56,555 to 72,715"), ("kv", "Dates", "27 Mar to 24 Jun 2024")]),
        }),
        H("10-2", [r"do not copy 900", r"5,401"], "Measure the new width", [
            ("sum", "Page two: 72,715 − 56,555 = 16,160"), ("kv", "Summer width", "5,401"),
            ("head", "Do not copy 900"),
        ]),
        H("10-3", [r"change the range and nothing else", r"change one thing", r"one change is the range"], "One change", [
            ("kv", "Range", "changes"), ("kv", "Pair", "stays bitcoin"), ("kv", "Spot", "stays coins you hold"),
        ], example=False),
        H("10-4", [r"[Mm]ultiple"], "Not this", [
            ("strike", "Scaling by adding a multiple"), ("note", "Scaling here is a second written spot page"),
        ], example=False),
        H("10-5", [r"[Bb]ucket"], "Two buckets", [], layout="buckets", example=False),
    ],
    "11": [
        H("11-1", [r"Optional wrap-up"], "Optional wrap-up", [
            ("head", "The spot page, and what this course does not cover"),
            ("kv", "Summer spot page", "complete"),
        ], example=False),
        H("11-2", [r"28,531", r"\b901\b"], "The summer ladder", [], layout="ladder",
          extra={"levels": [24930, 25830, 26730, 27630, 28531, 29431, 30331], "gap": "901 between 27,630 and 28,531"}),
        H("11-3", [r"26,730", r"gross"], "One buy and one sell", [
            ("kv", "Buy", "26,730"), ("kv", "Sell", "27,630"), ("kv", "Gross on 0.01 coin", "9 dollars"),
            ("sum", "Fee: 0.2673 + 0.2763 = 0.5436, about 54 cents"), ("kv", "Left", "about 8 dollars 46"),
        ]),
        H("11-4", [r"33,086", r"2,755"], "The stop", [
            ("kv", "23 Oct 2023 closing price", "33,086"), ("sum", "2,755 above 30,331"),
            ("kv", "24 Oct 2023 closing price", "33,902"), ("note", "Still outside: stop confirmed 24 Oct 2023"),
        ]),
        H("11-5", [r"Skipped on purpose"], "Skipped on purpose", [
            ("head", "Skipped on purpose."), ("text", "The spot page stands."),
        ], example=False),
    ],
}

SELF_CHECK_HIDE = "Answer on your page first"


def rows_needed(hero) -> int:
    if hero["layout"] == "rows":
        return max(1, len(hero["rows"]))
    return {"shapes": 3, "ladder": 3, "twocol": 3, "inside": 3, "selfcheck": 3, "buckets": 2}.get(hero["layout"], 2)


def _said_rows(hero, said: str) -> int:
    """Rows up to the last one whose figure has already been spoken."""
    import re
    flat = said.replace(",", "")
    last = 0
    for i, row in enumerate(hero["rows"]):
        blob = " ".join(str(x) for x in row[1:]) if not isinstance(row[1], list) else " ".join(row[1])
        nums = [n.replace(",", "") for n in re.findall(r"\d[\d,]*(?:\.\d+)?", blob) if len(n.replace(",", "")) >= 3]
        if nums and any(n in flat for n in nums):
            last = i + 1
    return last


def draw(im, log: Log, hero, step: int, extra_text: str = "", said: str = "", span: int = 1) -> None:
    """Draw the card into STAGE. Rows build with the narration, one more per beat at least."""
    dr = ImageDraw.Draw(im)
    x0, y0, x1, y1 = STAGE
    glass(dr, STAGE)
    one_line(dr, log, hero["title"], (x0 + 40, y0 + 30), 46, "bold", WHITE, max_w=x1 - x0 - 330)
    if hero["example"] or re.search(r"\d", extra_text or ""):
        example_badge(dr, log, x1 - 32, y0 + 28)
    body = (x0 + 40, y0 + 110, x1 - 40, y1 - 36)
    import math
    need = rows_needed(hero)
    floor = 2 if len(hero["rows"]) >= 4 else 1
    # Build in step with the beats so the whole card is up by its last beat,
    # and never behind a figure that has already been spoken.
    paced = math.ceil((step + 1) / max(1, span) * need)
    said_rows = _said_rows(hero, said) if hero["layout"] == "rows" else 0
    shown = min(need, max(step + 1, paced, said_rows, floor if hero["layout"] == "rows" else 1))
    fn = LAYOUTS[hero["layout"]]
    fn(dr, log, hero, body, shown, extra_text)


def _rows(dr, log, hero, box, shown, _extra):
    x0, y0, x1, y1 = box
    rows = hero["rows"][:shown]
    n = len(hero["rows"])
    room = (y1 - y0) // max(n, 1)
    size = 44 if room >= 96 else (38 if room >= 80 else 34)
    y = y0
    for i, row in enumerate(rows):
        latest = i == shown - 1
        kind = row[0]
        if kind == "kv":
            one_line(dr, log, row[1], (x0, y + 6), size, "medium", DIM)
            w = text_w(row[2], font(size + 4, "bold"))
            one_line(dr, log, row[2], (x1, y), size + 4, "bold", CYAN if latest else WHITE, anchor="ra")
            if text_w(row[1], font(size, "medium")) + w + 40 > x1 - x0:
                raise RuntimeError(f"row overlaps: {row}")
        elif kind == "sum":
            text_block(dr, log, row[1], (x0, y, x1, y + room), size + 4, weight="bold", color=CYAN if latest else WHITE)
        elif kind == "strike":
            w = one_line(dr, log, row[1], (x0, y), size, "bold", DIM)
            strike(dr, (x0, y + 4, x0 + w, y + size + 4))
        elif kind == "head":
            text_block(dr, log, row[1], (x0, y, x1, y + room), size + 8, weight="bold", color=CYAN)
        elif kind == "chips":
            cw = (x1 - x0 - 4 * 24) / 5
            for j, c in enumerate(row[1]):
                bx = x0 + j * (cw + 24)
                dr.rounded_rectangle((bx, y, bx + cw, y + 110), 18, outline=CYAN, width=3, fill=GLASS)
                one_line(dr, log, c, (bx + cw / 2, y + 55), 52, "bold", WHITE, anchor="mm")
            y += 40
        elif kind == "blank":
            one_line(dr, log, row[1], (x0, y + 6), size, "medium", DIM)
            dr.line([(x0 + 260, y + size + 8), (x1, y + size + 8)], fill=DIM, width=3)
        else:  # text / note
            text_block(dr, log, row[1], (x0, y, x1, y + room), size, weight="medium" if kind == "note" else "bold",
                       color=DIM if kind == "note" else WHITE, hot=CYAN if kind == "text" else None)
        y += room


def _ladder(dr, log, hero, box, shown, _extra):
    x0, y0, x1, y1 = box
    levels = hero["extra"]["levels"]
    lx0, lx1 = x0 + 40, x0 + 760
    top, bot = y0 + 20, y1 - 20
    ys = [bot - i * (bot - top) / (len(levels) - 1) for i in range(len(levels))]
    for i, (v, y) in enumerate(zip(levels, ys)):
        dr.line([(lx0, y), (lx1, y)], fill=CYAN, width=4)
        one_line(dr, log, f"{v:,}", (lx1 + 24, y), 34, "bold", WHITE, anchor="lm")
        if shown >= 2:
            one_line(dr, log, str(i + 1), (lx0 - 16, y), 30, "bold", DIM, anchor="rm")
    if shown >= 2:
        for i in range(len(ys) - 1):
            ym = (ys[i] + ys[i + 1]) / 2
            dr.rounded_rectangle((lx0 + 280, ym - 20, lx0 + 440, ym + 20), 10, fill=(0, 60, 80))
            one_line(dr, log, f"gap {i + 1}", (lx0 + 360, ym), 36, "bold", CYAN, anchor="mm")
    rx = lx1 + 240
    words = hero["extra"].get("words") or f"{len(levels)} lines · {len(levels) - 1} gaps"
    text_block(dr, log, words, (rx, y0 + 40, x1, y0 + 260), 52, weight="bold", color=WHITE, hot=CYAN)
    if shown >= 3 and hero["extra"].get("gap"):
        text_block(dr, log, f"Each gap: {hero['extra']['gap']}", (rx, y0 + 300, x1, y0 + 460), 44,
                   weight="bold", color=CYAN)
    if shown >= 3 and "not 7" in words:
        strike(dr, (rx, y0 + 330, rx + text_w("7 gaps", font(52)), y0 + 380))


def _shapes(dr, log, hero, box, shown, _extra):
    x0, y0, x1, y1 = box
    cols = [("Range", "Keeps coming back inside the top and bottom lines"),
            ("Trend", "Leaves the lines and keeps going"),
            ("Break", "A jump out of the lines you drew")]
    cw = (x1 - x0 - 60) / 3
    for i, (name, line) in enumerate(cols[:shown]):
        cx = x0 + i * (cw + 30)
        dr.rounded_rectangle((cx, y0, cx + cw, y1), 18, outline=LINE, width=2)
        one_line(dr, log, name, (cx + 30, y0 + 24), 48, "bold", CYAN)
        gx0, gx1, gt, gb = cx + 40, cx + cw - 40, y0 + 150, y0 + 330
        for yy in (gt, gb):
            for xx in range(int(gx0), int(gx1), 20):
                dr.line([(xx, yy), (min(xx + 10, gx1), yy)], fill=DIM, width=3)
        pts = []
        for k in range(41):
            t = k / 40
            x = gx0 + t * (gx1 - gx0)
            if i == 0:
                y = (gt + gb) / 2 + (gb - gt) * 0.38 * __import__("math").sin(t * 12)
            elif i == 1:
                y = gb - 20 - t * (gb - gt + 90)
            else:
                y = (gt + gb) / 2 + (8 if t < 0.55 else -(gb - gt) * 0.95)
            pts.append((x, y))
        dr.line(pts, fill=WHITE, width=5)
        text_block(dr, log, line, (cx + 30, y0 + 380, cx + cw - 30, y1 - 20), 38, weight="medium", color=WHITE)


def _twocol(dr, log, hero, box, shown, _extra):
    x0, y0, x1, y1 = box
    e = hero["extra"]
    mid = (x0 + x1) / 2
    foot_h = 110 if e.get("foot") else 0
    for k, (title, rows) in enumerate((e["left"], e["right"])):
        if k + 1 > shown:
            break
        cx0 = x0 if k == 0 else mid + 20
        cx1 = mid - 20 if k == 0 else x1
        dr.rounded_rectangle((cx0, y0, cx1, y1 - foot_h - 20), 18, outline=CYAN if k == shown - 1 else LINE, width=3)
        one_line(dr, log, title, (cx0 + 28, y0 + 22), 44, "bold", CYAN)
        y = y0 + 100
        for row in rows:
            if row[0] == "kv":
                one_line(dr, log, row[1], (cx0 + 28, y), 32, "medium", DIM, max_w=cx1 - cx0 - 56)
                one_line(dr, log, row[2], (cx0 + 28, y + 42), 44, "bold", WHITE, max_w=cx1 - cx0 - 56)
                y += 110
            elif row[0] == "blank":
                one_line(dr, log, row[1], (cx0 + 28, y), 36, "medium", DIM)
                dr.line([(cx0 + 28, y + 90), (cx1 - 28, y + 90)], fill=DIM, width=3)
                y += 120
            else:
                text_block(dr, log, row[1], (cx0 + 28, y, cx1 - 28, y + 100), 38, weight="bold", hot=CYAN)
                y += 110
    if e.get("foot") and shown >= 3:
        kind, text = e["foot"]
        if kind == "blank":
            one_line(dr, log, text, (x0, y1 - 80), 40, "bold", DIM)
            dr.line([(x0 + 140, y1 - 36), (x1, y1 - 36)], fill=DIM, width=3)
        else:
            text_block(dr, log, text, (x0, y1 - foot_h, x1, y1), 34, weight="medium", color=WHITE, hot=CYAN)


def _inside(dr, log, hero, box, shown, _extra):
    x0, y0, x1, y1 = box
    e = hero["extra"]
    bx0, bx1 = x0 + 120, x1 - 120
    yy = (y0 + y1) / 2
    xv = lambda v: bx0 + (v - e["low"]) / (e["high"] - e["low"]) * (bx1 - bx0)
    dr.line([(bx0, yy), (bx1, yy)], fill=LINE, width=8)
    for v in (e["low"], e["high"]):
        dr.line([(xv(v), yy - 60), (xv(v), yy + 60)], fill=CYAN, width=5)
        one_line(dr, log, f"{v:,}", (xv(v), yy + 80), 38, "bold", WHITE, anchor="ma")
    if shown >= 2:
        x = xv(e["mid"])
        dr.line([(x, yy - 40), (x, yy + 40)], fill=DIM, width=4)
        one_line(dr, log, f"middle {e['mid']:,}", (x, yy + 80), 34, "medium", DIM, anchor="ma")
    if shown >= 3:
        x = xv(e["value"])
        dr.ellipse((x - 20, yy - 20, x + 20, yy + 20), fill=CYAN, outline=WHITE, width=4)
        one_line(dr, log, f"7 Oct 2023: {e['value']:,}", (x, yy - 170), 44, "bold", CYAN, anchor="ma")
        one_line(dr, log, "inside, a little above the middle", (x, yy - 108), 32, "medium", WHITE, anchor="ma")


def _selfcheck(dr, log, hero, box, shown, extra_text):
    x0, y0, x1, y1 = box
    text_block(dr, log, SELF_CHECK_HIDE + ". The answer appears when it is spoken.", (x0, y0, x1, y0 + 120), 38,
               weight="medium", color=DIM)
    if extra_text:
        text_block(dr, log, extra_text, (x0, y0 + 150, x1, y1 - 100), 50, weight="bold", color=WHITE, hot=CYAN,
                   valign="middle")
    last = hero["extra"].get("last")
    if last and shown >= 3:
        one_line(dr, log, last, (x0, y1 - 60), 40, "bold", CYAN)


def _buckets(dr, log, hero, box, shown, _extra):
    x0, y0, x1, y1 = box
    cw = (x1 - x0 - 80) / 2
    for i in range(min(2, shown)):
        cx = x0 + i * (cw + 80)
        dr.polygon([(cx + 40, y0 + 60), (cx + cw - 40, y0 + 60), (cx + cw - 110, y1 - 20), (cx + 110, y1 - 20)],
                   outline=CYAN, fill=GLASS, width=4)
        one_line(dr, log, f"Page {i + 1}", (cx + cw / 2, y0 + 110), 48, "bold", WHITE, anchor="ma")
        sy = y0 + 300
        dr.line([(cx + 120, sy), (cx + cw - 120, sy)], fill=CYAN, width=5)
        one_line(dr, log, f"Page {i + 1} stop line", (cx + cw / 2, sy + 24), 36, "bold", CYAN, anchor="ma")


LAYOUTS = {"rows": _rows, "ladder": _ladder, "shapes": _shapes, "twocol": _twocol, "inside": _inside,
           "selfcheck": _selfcheck, "buckets": _buckets}
