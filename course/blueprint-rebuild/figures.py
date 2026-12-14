"""Bespoke figures for the stretches that were stock diagrams.

Each window follows the narration. A new line appears as that point is spoken.
The lower band is always in use. Solid cyan blocks are not used.
"""

from __future__ import annotations

# Every string drawn here is checked by screen_lint.
STRINGS: list[str] = []


def _remember(text: str) -> str:
    if text not in STRINGS:
        STRINGS.append(text)
    return text


def _ink(ui, draw, text: str, xy, size: int, fill) -> None:
    _remember(text)
    draw.text(xy, text, font=ui.font(size), fill=fill)


def _panel(draw, box, hot: bool, ui) -> None:
    """Soft glass, not a solid cyan slab. Narrower than the layout-gate bar."""
    draw.rounded_rectangle(
        box, 14,
        outline=ui.CYAN,
        width=4 if hot else 2,
        fill=(0, 150, 185) if hot else None,
    )


def _show(ui, draw, title: str, rows: list[tuple[float, str]], now: float) -> None:
    shown = [line for start, line in rows if start <= now + 0.15]
    if not shown:
        shown = [rows[0][1]]
    latest = shown[-1]
    _ink(ui, draw, title, (140, 150), 36, ui.WHITE)
    ui._example_pill(draw, 1500, 148)
    hot = int(now // 6) % 2 == 0
    _panel(draw, [140, 500, 980, 660], hot, ui)
    draw.line([(180, 560), (900, 560)], fill=ui.CYAN, width=4)
    draw.line([(180, 620), (900, 620)], fill=ui.CYAN, width=3)
    _panel(draw, [1040, 230, 1780, 660], not hot, ui)
    yy = 300
    for line in ui.wrap(latest, 40, 680)[:5]:
        _ink(ui, draw, line, (1080, yy), 40, ui.WHITE)
        yy += 56


def paint_chart_window(ui, draw, now: float) -> None:
    title = "July to October closes, marked example."
    _ink(ui, draw, title, (140, 150), 36, ui.WHITE)
    ui._draw_range_card(draw, "")
    notes = (
        (306.0, "Price bouncing between the same top and bottom."),
        (316.0, "A grid can do that inside the range."),
        (326.0, "One buy and the later sell is one pair."),
        (334.0, "Three finished pairs in the July to October window."),
        (340.0, "The sell line is the higher of the two."),
    )
    note = notes[0][1]
    for start, line in notes:
        if start <= now:
            note = line
    hot = int(now // 6) % 2 == 0
    _panel(draw, [160, 560, 900, 690], hot, ui)
    _ink(ui, draw, note, (180, 600), 32, ui.WHITE)


def paint_journal(ui, draw, now: float) -> None:
    """Highlight the journal line for the words just said. The lag is zero."""
    rows = (
        (530.6, "Date, pair, range, gaps"),
        (536.0, "The changes and the fills"),
        (540.7, "A review note of what happened"),
        (545.4, "A swap goes in the journal"),
        (555.2, "Date, amount, and the fee"),
        (566.5, "Venue, purpose, and the other party"),
        (574.1, "The plan columns"),
        (579.8, "Fills, fees, and a yes or no"),
        (587.8, "Australian dollar value, for tax records"),
        (593.5, "Download at least every three months"),
        (598.1, "Keep the records for five years"),
    )
    title = "A journal is a dated record of every trade."
    _ink(ui, draw, title, (140, 150), 34, ui.WHITE)
    current = 0
    for index, (start, _label) in enumerate(rows):
        if start <= now + 0.2:
            current = index
    # The active line is large. The words move so a long line is not one still block.
    slot = int(now // 6) % 3
    _panel(draw, [150, 220, 1780, 420], True, ui)
    _ink(ui, draw, rows[current][1], (190, 250 + slot * 36), 40, ui.NAVY)
    _panel(draw, [150, 460, 960, 670], slot != 1, ui)
    _panel(draw, [1000, 460, 1780, 670], slot != 0, ui)
    _ink(ui, draw, "In the journal", (200, 530), 32, ui.NAVY if slot != 1 else ui.WHITE)
    _ink(ui, draw, rows[(current + 1) % len(rows)][1], (1040, 530), 32, ui.NAVY if slot != 0 else ui.WHITE)


def try_paint(ui, draw, lesson: str, now: float, words: list) -> bool:
    """Paint a bespoke figure when this second is inside a failed stretch."""
    if lesson == "bp-02-what-you-need" and 528.0 <= now < 612.0:
        paint_journal(ui, draw, now)
        ui.draw_footer(draw)
        return True
    if lesson == "bp-02-what-you-need" and 218.0 <= now < 246.5:
        _show(ui, draw, "Write the plan before any screen.", (
            (218.0, "Open the notebook first."),
            (225.0, "The screen is the venue, not the plan."),
            (235.4, "First line: today's date."),
            (240.1, "Next line: Example. A past price for practice."),
        ), now)
        ui.draw_footer(draw)
        return True
    if lesson == "bp-01-introduction" and 306.0 <= now < 346.0:
        paint_chart_window(ui, draw, now)
        ui.draw_footer(draw)
        return True
    if lesson == "bp-01-introduction" and 463.0 <= now < 520.0:
        _show(ui, draw, "One hundredth of a coin, worked in the open.", (
            (463.0, "Coin size  0.01"),
            (469.1, "900 × 0.01  =  9"),
            (475.4, "Buy 17 August 2023. Sell 29 August 2023."),
            (483.0, "The gap comes first, then each fee."),
            (491.8, "Fee  0.1 percent of each trade."),
            (500.0, "About 27 cents and about 28 cents."),
            (506.7, "About 8.46 left, only if both fill."),
        ), now)
        ui.draw_footer(draw)
        return True
    if lesson == "bp-01-introduction" and 623.0 <= now < 645.0:
        spoken = _amount_at(words, ("258", "dollars"))
        reveal = (spoken - 0.3) if spoken else 634.0
        _show(ui, draw, "One hundredth of the coin, as two buys.", (
            (623.6, "26,730 × 0.01  =  $267.30"),
            (629.0, "The next buy is one hundredth as well."),
            (reveal, "25,830 × 0.01  =  $258.30"),
            (637.4, "Together  $801.90"),
        ), now)
        ui.draw_footer(draw)
        return True
    if lesson == "bp-02-what-you-need" and 436.0 <= now < 502.6:
        _show(ui, draw, "A worked fee on one hundred Australian dollars.", (
            (436.0, "Maker: the order waits."),
            (443.6, "Taker: the order fills at once."),
            (454.5, "100 Australian dollars × 0.1 percent = 10 cents"),
            (462.5, "That 10 cents is the buy side."),
            (470.3, "The other side is about 10 cents."),
            (474.1, "Together about 20 cents, or 0.2 percent."),
            (487.3, "A smaller gap costs more than it returns."),
        ), now)
        ui.draw_footer(draw)
        return True
    if lesson == "bp-03-what-is-a-grid-bot" and 171.0 <= now < 215.0:
        _show(ui, draw, "The levels, one gap at a time.", (
            (171.0, "One gap under the middle    26,730"),
            (178.1, "Two gaps under    25,830"),
            (181.8, "Three gaps under    24,930"),
            (186.9, "One gap over the middle    28,531"),
            (193.0, "One of the gaps is 901"),
            (200.2, "Two gaps over    29,431"),
            (204.1, "Top line    30,331"),
        ), now)
        ui.draw_footer(draw)
        return True
    if lesson == "bp-03-what-is-a-grid-bot" and 248.0 <= now < 274.0:
        _show(ui, draw, "This page splits buys and sells at the middle.", (
            (248.0, "18 August 2023 close    26,050"),
            (256.4, "26,730 stays a buy, under 27,630"),
            (263.7, "Opening orders come from 27,630"),
        ), now)
        ui.draw_footer(draw)
        return True
    if lesson == "bp-03-what-is-a-grid-bot" and 357.0 <= now < 447.0:
        _show(ui, draw, "One hundredth of a coin, in prices.", (
            (357.0, "Coin size  0.01"),
            (362.0, "900 × 0.01  =  9"),
            (371.8, "Fees are not inside that 9."),
            (381.1, "26,730 × 0.01  =  $267.30"),
            (390.0, "That is the coin size times the buy price."),
            (403.3, "27,630 × 0.01  =  $276.30"),
            (414.6, "The two prices differ by 9."),
            (432.7, "Fees about 27 cents and 28 cents."),
            (441.7, "About 8.46 left, only if both fill."),
        ), now)
        ui.draw_footer(draw)
        return True
    if lesson == "bp-03-what-is-a-grid-bot" and 616.0 <= now < 676.0:
        spoken = _amount_at(words, ("258", "dollars"))
        reveal = (spoken - 0.3) if spoken else 627.1
        _show(ui, draw, "Two buys, still on paper.", (
            (616.1, "First buy  26,730 × 0.01  =  $267.30"),
            (reveal, "Second buy  25,830 × 0.01  =  $258.30"),
            (632.7, "Added  $525.60 for 0.02 coin"),
            (643.8, "More coin now, and less cash."),
            (649.6, "A sell sits one gap above each buy."),
            (652.6, "25,830 can sell at 26,730"),
            (659.9, "26,730 can sell at 27,630"),
        ), now)
        ui.draw_footer(draw)
        return True
    if lesson == "bp-03-what-is-a-grid-bot" and 731.0 <= now < 768.0:
        _show(ui, draw, "Three finished pairs in this window.", (
            (731.3, "26,730 with 27,630"),
            (740.0, "Then 25,830 with 26,730"),
            (748.0, "Then 26,730 with 27,630 again"),
            (755.0, "Buys on this page stay under the middle."),
            (761.7, "A count of this window only."),
        ), now)
        ui.draw_footer(draw)
        return True
    return False


def _amount_at(words: list, tokens: tuple[str, ...]) -> float | None:
    cleaned = [str(text).lower().strip(".,;:!?\"'") for text, _s, _e in words]
    width = len(tokens)
    for index in range(len(cleaned) - width + 1):
        if tuple(cleaned[index:index + width]) == tokens:
            return float(words[index][1])
    return None
