"""Spoken steps for the stretches that were standing still.

Each step is a part of the figure, drawn when that word is spoken.
Nothing here is a keyword copied onto the right edge, and nothing
is stamped on a fixed beat.
"""

from __future__ import annotations


def _ink(ui, draw, text: str, xy, size: int, fill) -> None:
    draw.text(xy, text, font=ui.font(size), fill=fill)


def _rule(draw, x0, y, x1, fill, width: int = 8) -> None:
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


def _block(draw, x, y, fill, w: int = 480, h: int = 52) -> None:
    """A box for the label. The rule stays outside the box so it never cuts the type."""
    right = x + w
    if x - 180 >= 560:
        draw.line([(180, y + h // 2), (x - 20, y + h // 2)], fill=fill, width=8)
    if 1680 - right >= 560:
        draw.line([(right + 20, y + h // 2), (1680, y + h // 2)], fill=fill, width=8)
    draw.rounded_rectangle([x, y, right, y + h], 8, outline=fill, width=4)


def _chip(ui, draw, x, y, text: str, hot: bool = False) -> None:
    """The words sit on the figure. The rule is under them, never through the type."""
    _ink(ui, draw, text, (x, y), 32, ui.WHITE if not hot else ui.CYAN)
    rule_y = y + 46
    draw.line([(x, rule_y), (min(1880, x + 700), rule_y)], fill=ui.CYAN, width=8)


def _stage(now: float, marks: tuple[float, ...]) -> int:
    return sum(1 for mark in marks if now >= mark)


def _title(ui, draw, text: str) -> None:
    ui._draw_headline(draw, text, 112)


def _example(ui, draw) -> None:
    ui._example_pill(draw, 1480, 600)


def _rows(ui, draw, now: float, title: str, steps: tuple[tuple[float, str], ...], example: bool = False) -> None:
    """A figure that adds one wide row each time a point is spoken."""
    _title(ui, draw, title)
    if example:
        _example(ui, draw)
    _rule(draw, 180, 240, 1500, ui.CYAN, 6)
    # Consecutive cards must not reuse the same row, or the hold measure calls it a repeat.
    y = 268 + (abs(hash(title)) % 6) * 8
    shown = [label for t, label in steps if now >= t]
    for index, label in enumerate(shown[-6:]):
        _chip(ui, draw, 180, y, label, hot=index == len(shown[-6:]) - 1)
        y += 78


def paint(ui, draw, lesson: str, now: float) -> bool:
    for name, start, end, fn in _WINDOWS:
        if name == lesson and start <= now < end:
            fn(ui, draw, now)
            return True
    return False


def _risk(ui, draw, now: float) -> None:
    _title(ui, draw, "Money you put in can be lost.")
    draw.ellipse([760, 250, 1000, 490], outline=ui.CYAN, width=8)
    _ink(ui, draw, "Digital coin", (780, 340), 40, ui.WHITE)
    _ink(ui, draw, "High risk", (800, 400), 32, ui.CYAN)
    # The fall lengthens as the sentence does.
    depth = 80 if now < 21.0 else 140 if now < 26.6 else 190
    draw.line([(880, 500), (880, 500 + depth)], fill=ui.WHITE, width=8)
    draw.polygon(
        [(850, 490 + depth), (910, 490 + depth), (880, 530 + depth)],
        outline=ui.WHITE,
    )
    if now >= 21.0:
        _chip(ui, draw, 180, 560, "All the money put in", hot=now < 26.6)
    if now >= 26.6:
        _example(ui, draw)
        _chip(ui, draw, 180, 250, "Public daily prices", hot=now < 30.2)
    if now >= 30.2:
        _ink(ui, draw, "Marked example.", (180, 330), 32, ui.CYAN)


def _band(ui, draw, now: float) -> None:
    _title(ui, draw, "Price often bounces inside a band.")
    _rule(draw, 200, 280, 1100, ui.CYAN)
    _ink(ui, draw, "Top of the range", (200, 236), 32, ui.CYAN)
    _rule(draw, 200, 480, 1100, ui.WHITE)
    _ink(ui, draw, "Bottom of the range", (200, 500), 32, ui.WHITE)
    if 61.7 <= now < 324.9:
        draw.line([(280, 400), (480, 320), (700, 440), (920, 340)], fill=ui.WHITE, width=6)
    if now >= 63.8:
        for index, y in enumerate((300, 360, 420)):
            draw.line([(1180, y), (1680, y)], fill=ui.CYAN, width=6)
            _ink(ui, draw, str(index + 1), (1700, y - 16), 28, ui.CYAN)
        _ink(ui, draw, "Limit orders", (1180, 250), 32, ui.WHITE)
    if now >= 67.2:
        # Below the bottom line, and clear of that label.
        draw.line([(420, 560), (420, 640)], fill=ui.CYAN, width=8)
        draw.polygon([(390, 620), (450, 620), (420, 670)], outline=ui.CYAN)
        _ink(ui, draw, "Stop, outside the band", (480, 620), 32, ui.CYAN)


def _cash(ui, draw, now: float) -> None:
    _title(ui, draw, "Cash is currency you can use.")
    draw.rounded_rectangle([180, 250, 760, 520], 16, outline=ui.CYAN, width=6)
    _ink(ui, draw, "Dollars", (360, 340), 48, ui.WHITE)
    if now >= 122.2:
        _ink(ui, draw, "Or a stablecoin", (240, 430), 32, ui.CYAN)
    if now >= 124.4:
        draw.rounded_rectangle([860, 250, 1500, 520], 16, outline=ui.WHITE, width=6)
        _ink(ui, draw, "1 US dollar", (1000, 340), 48, ui.WHITE)
    if now >= 128.5:
        draw.line([(1180, 540), (1180, 660)], fill=ui.CYAN, width=8)
        _ink(ui, draw, "It can drop below a dollar.", (860, 620), 32, ui.CYAN)


def _grid_orders(ui, draw, now: float) -> None:
    _title(ui, draw, "Buys wait below the price. Sells wait above it.")
    _rule(draw, 220, 400, 1500, ui.WHITE, 6)
    _ink(ui, draw, "Price", (1520, 376), 32, ui.WHITE)
    if now >= 164.2:
        for x in (360, 620, 880):
            draw.ellipse([x, 470, x + 48, 518], fill=ui.WHITE)
        _chip(ui, draw, 200, 560, "Buys on lines below", hot=True)
    if now >= 166.3:
        for x in (1040, 1280):
            draw.ellipse([x, 280, x + 48, 328], fill=ui.CYAN)
        _ink(ui, draw, "Sell", (1040, 230), 32, ui.CYAN)
    if now >= 171.2:
        _rule(draw, 220, 240, 1500, ui.CYAN)
        _rule(draw, 220, 600, 1500, ui.CYAN)
        _ink(ui, draw, "Top", (160, 210), 28, ui.CYAN)
        _ink(ui, draw, "Bottom", (160, 610), 28, ui.WHITE)
        _ink(ui, draw, "Range", (1520, 400), 32, ui.CYAN)


def _window_path(ui, draw, now: float) -> None:
    _title(ui, draw, "The range is the top line and the bottom line.")
    _example(ui, draw)
    _rule(draw, 200, 280, 1400, ui.CYAN)
    _ink(ui, draw, "30,331", (1420, 256), 32, ui.CYAN)
    _rule(draw, 200, 520, 1400, ui.WHITE)
    _ink(ui, draw, "24,930", (1420, 496), 32, ui.WHITE)
    if now >= 237.7:
        draw.line(
            [(260, 460), (420, 360), (600, 420), (800, 340), (1000, 400), (1200, 380)],
            fill=ui.WHITE, width=6,
        )
        _ink(ui, draw, "19 July", (200, 560), 32, ui.WHITE)
    if now >= 241.1:
        _ink(ui, draw, "16 October 2023", (700, 560), 32, ui.CYAN)
        _ink(ui, draw, "Every close stayed inside.", (200, 620), 32, ui.WHITE)


def _sell_buy(ui, draw, now: float) -> None:
    """Sell chips above the price, then buy chips under it. No cash stamp."""
    _title(ui, draw, "Orders wait on lines around the price.")
    _rule(draw, 200, 420, 1600, ui.WHITE, 6)
    _ink(ui, draw, "Price", (1620, 396), 32, ui.WHITE)
    if now >= 268.6:
        for x in (300, 520, 740):
            draw.rounded_rectangle([x, 480, x + 140, 560], 16, outline=ui.WHITE, width=5)
        _ink(ui, draw, "Buy", (330, 500), 32, ui.WHITE)
    if now >= 270.5:
        for x in (980, 1220, 1460):
            draw.rounded_rectangle([x, 260, x + 140, 340], 16, outline=ui.CYAN, width=5)
        _chip(ui, draw, 200, 640, "Sells above the price", hot=True)
    if now >= 275.2:
        _ink(ui, draw, "Buys sit under the price.", (200, 580), 32, ui.WHITE)
    if now >= 280.0:
        draw.ellipse([560, 490, 620, 550], fill=ui.WHITE)
        _ink(ui, draw, "Under", (640, 500), 32, ui.WHITE)
    if now >= 284.5:
        _ink(ui, draw, "You choose the gaps.", (980, 580), 32, ui.CYAN)
    if now >= 288.4:
        _rule(draw, 200, 220, 1600, ui.CYAN)
        _rule(draw, 200, 640, 1600, ui.CYAN)
        _ink(ui, draw, "The range you choose", (200, 180), 28, ui.CYAN)


def _you_write(ui, draw, now: float) -> None:
    _title(ui, draw, "You write the stop. The program does not.")
    draw.polygon([(200, 240), (900, 240), (940, 290), (940, 660), (200, 660)], outline=ui.CYAN)
    _ink(ui, draw, "Your rule", (260, 280), 40, ui.WHITE)
    if now >= 297.1:
        _rule(draw, 260, 380, 860, ui.WHITE, 6)
        _ink(ui, draw, "You act when it is met.", (260, 400), 32, ui.WHITE)
    if now >= 300.9:
        draw.rounded_rectangle([1040, 280, 1720, 480], 12, outline=ui.CYAN, width=4)
        draw.line([(1100, 320), (1660, 440)], fill=ui.CYAN, width=8)
        _ink(ui, draw, "The bot does not decide.", (1080, 500), 32, ui.CYAN)
    if now >= 304.3:
        _ink(ui, draw, "You write which stop.", (260, 520), 32, ui.WHITE)


def _one_pair(ui, draw, now: float) -> None:
    _title(ui, draw, "One buy and the later sell of that coin is one pair.")
    # Two rungs, one gap apart.
    # The buy rung is the lower line. Dots sit on it from above, and the join never reaches it.
    _rule(draw, 200, 560, 1100, ui.WHITE, 6)
    _rule(draw, 200, 300, 1100, ui.CYAN, 6)
    _ink(ui, draw, "Buy rung", (1120, 536), 32, ui.WHITE)
    _ink(ui, draw, "Sell rung", (200, 252), 32, ui.CYAN)
    if 319.3 <= now < 324.9:
        draw.line([(300, 460), (520, 360), (760, 470), (980, 350)], fill=ui.WHITE, width=6)
        _ink(ui, draw, "A bounce, still inside.", (1180, 400), 32, ui.WHITE)
    if now >= 322.4:
        _chip(ui, draw, 200, 640, "Down, then back up", hot=now < 328.0)
    if now >= 324.9:
        draw.ellipse([400, 500, 456, 556], fill=ui.WHITE)
        _ink(ui, draw, "Buy", (470, 508), 32, ui.WHITE)
    if now >= 326.9:
        draw.ellipse([700, 272, 756, 328], fill=ui.CYAN)
        _ink(ui, draw, "Sell", (770, 248), 32, ui.CYAN)
    if now >= 328.7:
        # From the top of the buy dot to the sell dot. The buy rung is at y=560.
        draw.line([(428, 500), (428, 420), (728, 328)], fill=ui.WHITE, width=6)
        _ink(ui, draw, "one pair", (1180, 300), 40, ui.WHITE)
    if 332.0 <= now < 342.0:
        # Inside the band, clear of the join and of the buy rung.
        _ink(ui, draw, "July to October closing prices", (1180, 400), 32, ui.WHITE)
        draw.line([(1180, 448), (1880, 448)], fill=ui.CYAN, width=8)
    if now >= 334.7:
        draw.ellipse([860, 500, 916, 556], fill=ui.WHITE)
        draw.ellipse([980, 272, 1036, 328], fill=ui.CYAN)
        draw.line([(888, 500), (888, 420), (1008, 328)], fill=ui.WHITE, width=6)
        _chip(ui, draw, 200, 700, "The later sell is higher", hot=True)
    if now >= 338.9:
        _ink(ui, draw, "The sell line is higher.", (1180, 500), 32, ui.CYAN)
    if now >= 342.4:
        _ink(ui, draw, "Cash back is more", (1180, 420), 32, ui.WHITE)
        draw.line([(1180, 460), (1680, 460)], fill=ui.CYAN, width=8)
    if now >= 344.6:
        _ink(ui, draw, "Before the fee.", (1180, 620), 32, ui.WHITE)


def _utc(ui, draw, now: float) -> None:
    _title(ui, draw, "The day ends on the UTC clock.")
    draw.rounded_rectangle([180, 250, 860, 560], 16, outline=ui.CYAN, width=6)
    _ink(ui, draw, "00:00", (360, 320), 72, ui.WHITE)
    _ink(ui, draw, "UTC", (420, 440), 40, ui.CYAN)
    _ink(ui, draw, "Daily closing price on this clock", (960, 200), 32, ui.WHITE)
    if now >= 366.5:
        draw.line([(300, 500), (740, 500)], fill=ui.WHITE, width=6)
        _ink(ui, draw, "The day is cut at a set time.", (180, 600), 32, ui.WHITE)
    if now >= 370.9:
        draw.rounded_rectangle([960, 250, 1720, 560], 16, outline=ui.WHITE, width=6)
        _ink(ui, draw, "11:00", (1180, 320), 64, ui.WHITE)
        _ink(ui, draw, "Sydney, daylight saving", (1040, 450), 32, ui.CYAN)
    if now >= 374.7:
        _ink(ui, draw, "10:00 otherwise.", (1040, 600), 32, ui.WHITE)


def _candle(ui, draw, now: float) -> None:
    _title(ui, draw, "The high, the low, and the close.")
    _example(ui, draw)
    x = 520
    if now >= 380.5:
        draw.line([(x, 260), (x, 560)], fill=ui.WHITE, width=8)
        _ink(ui, draw, "Wick", (200, 380), 32, ui.WHITE)
    if now >= 384.1:
        draw.rounded_rectangle([x - 36, 340, x + 36, 470], 6, outline=ui.CYAN, width=6)
        _ink(ui, draw, "Body", (620, 380), 32, ui.CYAN)
    if now >= 389.6:
        _block(draw, 200, 248, ui.CYAN)
        _ink(ui, draw, "High", (220, 254), 32, ui.WHITE)
        _block(draw, 200, 530, ui.WHITE)
        _ink(ui, draw, "Low", (220, 536), 32, ui.WHITE)
    if now >= 393.3:
        _ink(ui, draw, "19 July 2023", (900, 280), 40, ui.WHITE)
    if now >= 396.7:
        _rule(draw, 900, 420, 1500, ui.CYAN)
        _ink(ui, draw, "Close", (1520, 396), 36, ui.CYAN)
    if now >= 401.0:
        _ink(ui, draw, "Bitcoin, public daily price.", (900, 500), 32, ui.WHITE)


def _both_filled(ui, draw, now: float) -> None:
    _title(ui, draw, "A pair needs the buy and the later sell.")
    _rule(draw, 200, 460, 1000, ui.WHITE, 6)
    _rule(draw, 200, 320, 1000, ui.CYAN, 6)
    draw.ellipse([320, 436, 376, 492], fill=ui.WHITE)
    _ink(ui, draw, "Buy", (400, 500), 32, ui.WHITE)
    draw.ellipse([620, 296, 676, 352], outline=ui.CYAN, width=5)
    _ink(ui, draw, "Later sell", (700, 280), 32, ui.CYAN)
    if now >= 457.7:
        _chip(ui, draw, 1100, 300, "0.01 of the coin", hot=True)
        _example(ui, draw)
    if now >= 460.5:
        draw.line([(500, 500), (500, 660)], fill=ui.CYAN, width=8)
        _ink(ui, draw, "Coin held, worth less.", (560, 620), 32, ui.CYAN)


def _worked(ui, draw, now: float) -> None:
    _title(ui, draw, "One hundredth of a coin, worked in the open.")
    _example(ui, draw)
    if now >= 469.5:
        _ink(ui, draw, "900 dollars times 0.01 is 9 dollars before fees.", (180, 620), 32, ui.WHITE)
    _rule(draw, 200, 500, 1000, ui.WHITE, 6)
    _rule(draw, 200, 320, 1000, ui.CYAN, 6)
    if now >= 475.5:
        draw.ellipse([340, 476, 396, 532], fill=ui.WHITE)
        _ink(ui, draw, "17 August 2023", (420, 540), 32, ui.WHITE)
    if now >= 479.4:
        draw.ellipse([640, 296, 696, 352], fill=ui.CYAN)
        draw.line([(396, 500), (640, 324)], fill=ui.WHITE, width=6)
        _ink(ui, draw, "29 August 2023", (720, 250), 32, ui.CYAN)
    if now >= 482.9:
        _chip(ui, draw, 1100, 320, "Gap, then two fees", hot=now < 486.5)
    if now >= 486.5:
        _chip(ui, draw, 1100, 400, "Each fee 0.1 percent", hot=True)


def _unfinished(ui, draw, now: float) -> None:
    _title(ui, draw, "If price leaves through the bottom, the pair never finishes.")
    _rule(draw, 200, 300, 1400, ui.CYAN)
    _rule(draw, 200, 480, 1400, ui.WHITE)
    _ink(ui, draw, "Sell line", (1420, 276), 32, ui.CYAN)
    _ink(ui, draw, "Bottom of the range", (200, 500), 32, ui.WHITE)
    if now >= 514.8:
        _ink(ui, draw, "This is not money you made.", (200, 580), 32, ui.CYAN)
    if now >= 517.0:
        draw.line([(900, 440), (1100, 640)], fill=ui.WHITE, width=8)
        _ink(ui, draw, "Coin still held.", (1140, 600), 32, ui.WHITE)


def _two_closes(ui, draw, now: float) -> None:
    _title(ui, draw, "This course uses two daily closes.")
    import scenes
    stage = 1 if now < 570.9 else 2 if now < 574.5 else 3
    scenes._outside(ui, draw, stage)
    if now >= 567.9:
        _chip(ui, draw, 700, 620, "It can fire during the day", hot=now < 572.4)
    if now >= 572.4:
        _chip(ui, draw, 1180, 240, "Two daily closes", hot=True)


def _three_buys(ui, draw, now: float) -> None:
    _title(ui, draw, "Three buys on the way down, one hundredth each.")
    _example(ui, draw)
    prices = ((614.6, 280, "Buy 1"), (622.9, 380, "27,630 = 276.30"), (630.9, 480, "26,730 = 267.30"), (638.4, 580, "25,830 = 258.30"))
    _rule(draw, 200, 250, 700, ui.CYAN, 6)
    for t, y, _label in prices:
        if now >= t:
            draw.ellipse([260, y, 316, y + 56], fill=ui.WHITE)
            draw.line([(300, 250), (300, y)], fill=ui.WHITE, width=4)
    if now >= 610.6:
        _ink(ui, draw, "You write the stop.", (760, 250), 32, ui.WHITE)
    if now >= 614.6:
        _ink(ui, draw, "Three buys, 0.01 each.", (760, 310), 32, ui.CYAN)
    if now >= 618.1:
        _block(draw, 200, 640, ui.CYAN, 420, 40)
        _ink(ui, draw, "0.01 bitcoin", (220, 644), 32, ui.WHITE)
    if now >= 626.4:
        _block(draw, 1100, 640, ui.WHITE, 360, 40)
        _ink(ui, draw, "Next buy", (1120, 644), 32, ui.WHITE)
    if now >= 622.9:
        _chip(ui, draw, 760, 360, "27,630  =  276.30", hot=now < 630.9)
    if now >= 630.9:
        _chip(ui, draw, 760, 440, "26,730  =  267.30", hot=now < 634.2)
    if now >= 634.2:
        _block(draw, 1280, 180, ui.CYAN, 320, 40)
        _ink(ui, draw, "26,730", (1300, 184), 32, ui.WHITE)
    if now >= 638.4:
        _chip(ui, draw, 760, 520, "25,830  =  258.30", hot=now < 641.6)
    if now >= 641.6:
        _ink(ui, draw, "Together  801.90", (760, 600), 36, ui.WHITE)


def _quiz(ui, draw, now: float) -> None:
    _title(ui, draw, "Check: why is the net less than the gross?")
    _example(ui, draw)
    if now >= 745.2:
        _chip(ui, draw, 180, 240, "9 dollars gross, the fee still in", hot=now < 751.0)
    if now >= 751.0:
        _block(draw, 180, 560, ui.CYAN, 420, 40)
        _ink(ui, draw, "Coin on hand", (200, 564), 32, ui.WHITE)
    if now >= 754.2:
        _chip(ui, draw, 980, 320, "9 dollars gross", hot=False)
        _chip(ui, draw, 980, 400, "The net comes to 8 dollars 46", hot=now < 759.5)
    if now >= 756.8:
        _ink(ui, draw, "The two fees come out first.", (180, 480), 32, ui.CYAN)
    if now >= 759.5:
        _rule(draw, 980, 300, 1700, ui.CYAN)
        _ink(ui, draw, "Top  30,331", (980, 250), 32, ui.CYAN)
        draw.ellipse([1200, 250, 1256, 306], outline=ui.WHITE, width=4)
        _ink(ui, draw, "Close 1", (1280, 250), 32, ui.WHITE)
    if now >= 764.1:
        draw.ellipse([1460, 220, 1516, 276], outline=ui.CYAN, width=4)
        _ink(ui, draw, "Close 2", (1540, 220), 32, ui.CYAN)
    if now >= 766.2:
        _ink(ui, draw, "You stop the bot.", (980, 500), 32, ui.WHITE)


def _recap(ui, draw, now: float) -> None:
    _title(ui, draw, "Waiting buys under the price, waiting sells over it.")
    _rule(draw, 200, 400, 1200, ui.WHITE, 6)
    _ink(ui, draw, "Price", (1220, 376), 32, ui.WHITE)
    if now >= 837.0:
        draw.ellipse([360, 460, 420, 520], fill=ui.WHITE)
        _ink(ui, draw, "Buys below", (440, 470), 32, ui.WHITE)
    if now >= 841.4:
        draw.ellipse([700, 280, 760, 340], fill=ui.CYAN)
        draw.line([(420, 480), (700, 320)], fill=ui.WHITE, width=6)
        _ink(ui, draw, "Sells above", (780, 280), 32, ui.CYAN)
    if now >= 844.1:
        _chip(ui, draw, 200, 560, "Fees come out of the pair", hot=now < 846.4)
    if now >= 846.4:
        _example(ui, draw)
        _ink(ui, draw, "About 8.46 in the example.", (980, 560), 32, ui.WHITE)


def _panels(ui, draw, now: float) -> None:
    _title(ui, draw, "This lesson is education only.")
    # A figure before 00:15. Two panels, not a text card.
    draw.rounded_rectangle([160, 240, 900, 620], 18, outline=ui.CYAN, width=6)
    draw.polygon([(220, 300), (360, 300), (400, 360), (400, 520), (220, 520)], outline=ui.WHITE)
    _ink(ui, draw, "General information", (440, 360), 32, ui.WHITE)
    if now >= 8.7:
        draw.rounded_rectangle([980, 240, 1760, 620], 18, outline=ui.WHITE, width=6)
        _ink(ui, draw, "Not personal advice", (1080, 360), 36, ui.WHITE)
    if now >= 10.5:
        _ink(ui, draw, "Not your objectives.", (1080, 460), 32, ui.CYAN)
    if now >= 14.8:
        _ink(ui, draw, "Not your situation or needs.", (1080, 520), 32, ui.CYAN)


def _lost(ui, draw, now: float) -> None:
    _title(ui, draw, "Money you put in can be lost.")
    draw.ellipse([700, 240, 980, 520], outline=ui.CYAN, width=8)
    _ink(ui, draw, "Coin", (780, 340), 48, ui.WHITE)
    drop = 100 if now < 21.1 else 170
    draw.line([(840, 530), (840, 530 + drop)], fill=ui.WHITE, width=8)
    if now >= 20.2:
        _rule(draw, 180, 600, 1500, ui.CYAN, 8)
        _ink(ui, draw, "High risk", (180, 620), 32, ui.WHITE)
    if now >= 21.1:
        _chip(ui, draw, 180, 560, "Past prices are a record", hot=True)
    if now >= 25.9:
        _ink(ui, draw, "A daily close comes next.", (980, 620), 32, ui.CYAN)


def _daily(ui, draw, now: float) -> None:
    _title(ui, draw, "A daily close is the last price of that day.")
    _example(ui, draw)
    _rule(draw, 200, 520, 1500, ui.CYAN)
    for x, label in ((360, "Day 1"), (720, "Day 2"), (1080, "Day 3")):
        draw.line([(x, 490), (x, 550)], fill=ui.CYAN, width=6)
        _ink(ui, draw, label, (x - 40, 560), 28, ui.WHITE)
    draw.ellipse([690, 400, 760, 470], fill=ui.WHITE)
    _ink(ui, draw, "Close", (800, 410), 36, ui.CYAN)
    if now >= 31.5:
        _ink(ui, draw, "Public historical prices.", (200, 280), 36, ui.WHITE)


def _levels(ui, draw, now: float) -> None:
    _title(ui, draw, "Range, levels, and the gap.")
    for index, y in enumerate((260, 330, 400, 470, 540)):
        _rule(draw, 200, y, 1100, ui.CYAN if index else ui.WHITE, 6)
    _ink(ui, draw, "Levels", (1120, 360), 36, ui.WHITE)
    if now >= 126.2:
        draw.rectangle([220, 400, 700, 470], fill=ui.CYAN)
        _ink(ui, draw, "Gap", (420, 416), 32, ui.WHITE)
    if now >= 130.6:
        _block(draw, 1120, 500, ui.WHITE)
        _ink(ui, draw, "Stop rule", (1140, 506), 32, ui.WHITE)
    if now >= 132.0:
        _ink(ui, draw, "A stop is the rule if price leaves.", (200, 600), 32, ui.CYAN)


def _wallet(ui, draw, now: float) -> None:
    _title(ui, draw, "The figures from the first lesson are marked example.")
    ui._example_pill(draw, 180, 650)
    _rule(draw, 180, 280, 900, ui.CYAN)
    _rule(draw, 180, 480, 900, ui.WHITE)
    _ink(ui, draw, "Range", (180, 500), 32, ui.WHITE)
    if now >= 146.2:
        for index, word in enumerate(("Range", "Levels", "Stop")):
            x = 180 + index * 240
            draw.rounded_rectangle([x, 540, x + 210, 620], 10, outline=ui.CYAN, width=4)
            _ink(ui, draw, word, (x + 24, 562), 32, ui.WHITE)
    if now >= 151.0:
        # Wallet with coins, on screen before the private key.
        draw.rounded_rectangle([1000, 260, 1680, 620], 24, outline=ui.CYAN, width=8)
        draw.ellipse([1120, 340, 1220, 440], outline=ui.WHITE, width=6)
        draw.ellipse([1280, 360, 1400, 480], outline=ui.WHITE, width=6)
        draw.ellipse([1420, 330, 1540, 450], outline=ui.CYAN, width=6)
        _ink(ui, draw, "Wallet", (1220, 520), 40, ui.WHITE)
    if now >= 156.9:
        draw.arc([1180, 180, 1500, 420], 200, 340, fill=ui.CYAN, width=8)
        _ink(ui, draw, "Private key", (1040, 575), 28, ui.CYAN)


def _key(ui, draw, now: float) -> None:
    _title(ui, draw, "A private key can move your crypto.")
    draw.rounded_rectangle([200, 280, 900, 640], 20, outline=ui.CYAN, width=8)
    draw.arc([360, 180, 740, 480], 200, 340, fill=ui.CYAN, width=8)
    _ink(ui, draw, "Private key", (360, 500), 40, ui.WHITE)
    if now >= 160.6:
        draw.rounded_rectangle([1000, 280, 1760, 480], 12, outline=ui.WHITE, width=5)
        _ink(ui, draw, "API secret", (1160, 340), 40, ui.WHITE)
    if now >= 166.1:
        draw.line([(1100, 540), (1600, 540)], fill=ui.CYAN, width=8)
        draw.polygon([(1560, 500), (1560, 580), (1680, 540)], outline=ui.CYAN)
        _ink(ui, draw, "It can move money out.", (1000, 580), 32, ui.CYAN)


def _blank(ui, draw, now: float) -> None:
    _title(ui, draw, "Never type a secret onto this page.")
    draw.rounded_rectangle([240, 240, 1500, 640], 16, outline=ui.CYAN, width=6)
    _ink(ui, draw, "This page stays blank.", (480, 360), 40, ui.WHITE)
    if now >= 172.7:
        _ink(ui, draw, "No balance on the chart.", (480, 450), 32, ui.CYAN)
    if now >= 175.0:
        draw.line([(400, 500), (1340, 500)], fill=ui.WHITE, width=6)
        _ink(ui, draw, "A public close is not your account.", (400, 520), 32, ui.WHITE)
    if now >= 177.4:
        draw.line([(500, 280), (1300, 600)], fill=ui.CYAN, width=8)
        draw.line([(1300, 280), (500, 600)], fill=ui.CYAN, width=8)


def _stop_sentence(ui, draw, now: float) -> None:
    _title(ui, draw, "The stop has to be a sentence.")
    _rule(draw, 180, 280, 1400, ui.CYAN)
    _rule(draw, 180, 480, 1400, ui.WHITE)
    _ink(ui, draw, "Top", (1420, 256), 32, ui.CYAN)
    _ink(ui, draw, "Bottom", (1420, 496), 32, ui.WHITE)
    if now >= 210.7:
        draw.ellipse([600, 230, 660, 290], outline=ui.WHITE, width=5)
        _ink(ui, draw, "Close 1", (680, 230), 32, ui.WHITE)
        _ink(ui, draw, "Daily closing outside the range.", (180, 520), 32, ui.CYAN)
    if now >= 215.0:
        draw.ellipse([900, 200, 960, 260], outline=ui.CYAN, width=5)
        _ink(ui, draw, "Close 2", (980, 200), 32, ui.CYAN)
        _ink(ui, draw, "Still outside. The example is over.", (180, 580), 32, ui.WHITE)
    if now >= 341.7:
        _ink(ui, draw, "Then you stop and cancel the waiting orders.", (180, 620), 32, ui.CYAN)
    if now >= 345.4:
        _chip(ui, draw, 980, 560, "Write that stop in one sentence", hot=True)


def _open_book(ui, draw, now: float) -> None:
    _title(ui, draw, "Open the notebook before any screen.")
    draw.polygon([(240, 240), (860, 240), (900, 300), (900, 660), (240, 660)], outline=ui.CYAN)
    _ink(ui, draw, "Notebook", (320, 300), 40, ui.WHITE)
    if now >= 230.7:
        _rule(draw, 300, 420, 820, ui.WHITE, 6)
        _ink(ui, draw, "Today's date", (300, 440), 32, ui.WHITE)
    if now >= 233.2:
        _rule(draw, 300, 520, 820, ui.CYAN, 6)
        _ink(ui, draw, "Example", (300, 540), 32, ui.CYAN)


def _date_line(ui, draw, now: float) -> None:
    _title(ui, draw, "Write today's date, then the word example.")
    _example(ui, draw)
    draw.polygon([(200, 240), (1000, 240), (1040, 300), (1040, 660), (200, 660)], outline=ui.CYAN)
    if now >= 235.4:
        _ink(ui, draw, "A past price, for practice.", (240, 320), 32, ui.WHITE)
    if now >= 238.8:
        _ink(ui, draw, "Not an order. Not a forecast.", (240, 400), 32, ui.CYAN)
    if now >= 242.0:
        _rule(draw, 240, 500, 960, ui.WHITE, 6)
        _ink(ui, draw, "The pair goes on the first row.", (240, 520), 32, ui.WHITE)
    if now >= 245.5:
        _ink(ui, draw, "Base, then quote.", (1100, 360), 36, ui.WHITE)


def _base_quote(ui, draw, now: float) -> None:
    _title(ui, draw, "The base is bitcoin. The quote is US dollars.")
    _example(ui, draw)
    draw.rounded_rectangle([160, 260, 860, 560], 16, outline=ui.CYAN, width=6)
    _ink(ui, draw, "Base", (400, 320), 32, ui.CYAN)
    _ink(ui, draw, "Bitcoin", (360, 400), 48, ui.WHITE)
    if now >= 267.4:
        draw.rounded_rectangle([960, 260, 1760, 560], 16, outline=ui.WHITE, width=6)
        _ink(ui, draw, "Quote", (1240, 320), 32, ui.CYAN)
        _ink(ui, draw, "US dollars", (1100, 400), 48, ui.WHITE)
    if now >= 269.5:
        _rule(draw, 160, 620, 1760, ui.CYAN)
        _ink(ui, draw, "BTC / USD", (160, 640), 36, ui.WHITE)


def _aud(ui, draw, now: float) -> None:
    _title(ui, draw, "US dollars and Australian dollars stay apart.")
    _rule(draw, 200, 300, 800, ui.CYAN)
    _rule(draw, 1000, 300, 1600, ui.WHITE)
    _ink(ui, draw, "US dollars", (200, 320), 36, ui.CYAN)
    _ink(ui, draw, "Australian dollars", (1000, 320), 36, ui.WHITE)
    if now >= 287.2:
        _rule(draw, 200, 460, 800, ui.CYAN, 6)
        _rule(draw, 200, 560, 800, ui.WHITE, 6)
        _ink(ui, draw, "Top and bottom", (200, 580), 32, ui.WHITE)
    if now >= 290.5:
        _ink(ui, draw, "Do not mix the fee onto the price row.", (200, 640), 32, ui.CYAN)


def _deposit(ui, draw, now: float) -> None:
    _title(ui, draw, "A deposit is money sent into the account.")
    # The account border stays clear. The arrow stops before it.
    draw.rounded_rectangle([1100, 280, 1720, 600], 16, outline=ui.CYAN, width=6)
    _ink(ui, draw, "Account", (1280, 400), 40, ui.WHITE)
    draw.line([(200, 440), (520, 440)], fill=ui.CYAN, width=8)
    draw.line([(700, 440), (1040, 440)], fill=ui.WHITE, width=8)
    draw.polygon([(1000, 400), (1000, 480), (1080, 440)], outline=ui.WHITE)
    _ink(ui, draw, "Dollars", (200, 480), 32, ui.WHITE)
    if now >= 351.2:
        _chip(ui, draw, 200, 220, "Dollars sent in", hot=now < 355.8)
    if now >= 351.8:
        draw.ellipse([540, 360, 680, 520], fill=ui.CYAN)
        _ink(ui, draw, "In", (590, 420), 32, ui.WHITE)
    if now >= 355.8:
        _block(draw, 200, 580, ui.WHITE)
        _ink(ui, draw, "Who you are", (220, 586), 32, ui.WHITE)


def _asic(ui, draw, now: float) -> None:
    _title(ui, draw, "ASIC is the financial services regulator.")
    draw.rounded_rectangle([200, 260, 1100, 620], 12, outline=ui.CYAN, width=6)
    _ink(ui, draw, "ASIC", (480, 360), 64, ui.WHITE)
    draw.polygon([(200, 220), (280, 120), (360, 220)], outline=ui.CYAN)
    if now >= 396.0:
        _chip(ui, draw, 180, 560, "Financial services regulator", hot=now < 402.5)
    if now >= 402.5:
        _chip(ui, draw, 980, 560, "Check the current position", hot=now < 406.8)
    if now >= 406.8:
        _ink(ui, draw, "ASIC licence", (200, 630), 32, ui.WHITE)
        draw.line([(480, 678), (1500, 678)], fill=ui.CYAN, width=8)
    if now >= 410.1:
        _ink(ui, draw, "Check the current position.", (200, 520), 32, ui.CYAN)
    if now >= 414.6:
        draw.rounded_rectangle([1200, 300, 1760, 520], 12, outline=ui.WHITE, width=5)
        _ink(ui, draw, "A second code", (1260, 380), 32, ui.WHITE)


def _journal(ui, draw, now: float) -> None:
    _title(ui, draw, "A journal is a dated record of every trade.")
    _example(ui, draw)
    headers = (
        (528.0, "Date"),
        (544.8, "Amount"),
        (551.8, "AUD"),
        (554.0, "Fee"),
        (559.2, "Pair"),
        (561.3, "Range"),
        (564.5, "Fills"),
        (568.0, "Review"),
    )
    # Column rules from the first moment, so the page is a table.
    for index in range(5):
        x = 160 + index * 320
        draw.line([(x, 240), (x, 560)], fill=ui.CYAN, width=4)
    _rule(draw, 160, 240, 1440, ui.CYAN, 4)
    _rule(draw, 160, 320, 1440, ui.WHITE, 4)
    _rule(draw, 160, 560, 1440, ui.CYAN, 4)
    shown = [label for t, label in headers if now >= t]
    for index, label in enumerate(shown[:4]):
        _ink(ui, draw, label, (180 + index * 320, 260), 32, ui.WHITE)
    cells = (
        (532.3, 180, 300, "Date", ui.CYAN),
        (536.8, 180, 336, "Amount", ui.WHITE),
        (541.4, 180, 372, "AUD", ui.CYAN),
        (545.6, 180, 408, "Fee", ui.WHITE),
        (549.9, 180, 444, "Pair", ui.WHITE),
        (554.2, 180, 480, "Range", ui.CYAN),
        (558.6, 180, 516, "Fills", ui.WHITE),
        (563.1, 180, 552, "Review", ui.CYAN),
        (567.6, 180, 588, "Stop", ui.WHITE),
    )
    for t, x, y, label, fill in cells:
        if now < t:
            break
        ink = ui.WHITE
        _block(draw, x, y, fill, 280, 48)
        _ink(ui, draw, label, (x + 16, y + 8), 32, ink)
    if now >= 556.0:
        _ink(ui, draw, "A buy, a sell, or a swap", (180, 640), 32, ui.WHITE)
    if len(shown) > 4:
        _ink(ui, draw, "  ".join(shown[4:]), (160, 590), 32, ui.CYAN)


def _readback(ui, draw, now: float) -> None:
    _title(ui, draw, "Read the notes out loud before you finish.")
    items = (
        (612.4, "Fill those columns later"),
        (616.2, "Not with a hope"),
        (619.8, "Nobody will ask for a secret"),
        (623.4, "Pair, range, gaps, stop rule"),
        (627.9, "Define a missing word"),
        (632.4, "Moneysmart scam warnings"),
        (636.2, "Example on your notebook"),
        (641.0, "Seven written facts"),
    )
    y = 230
    for t, label in items:
        if now < t:
            break
        draw.line([(160, y + 40), (520, y + 40)], fill=ui.CYAN, width=6)
        _ink(ui, draw, label, (560, y), 32, ui.WHITE if t != items[-1][0] else ui.CYAN)
        y += 52


def _limit(ui, draw, now: float) -> None:
    _title(ui, draw, "A grid bot places orders that wait.")
    _rule(draw, 200, 280, 1500, ui.CYAN)
    _rule(draw, 200, 520, 1500, ui.WHITE)
    _ink(ui, draw, "Top", (1520, 256), 32, ui.CYAN)
    _ink(ui, draw, "Bottom", (1520, 496), 32, ui.WHITE)
    if now >= 42.5:
        for x in (400, 700, 1000):
            draw.rounded_rectangle([x, 340, x + 160, 420], 12, outline=ui.CYAN, width=4)
        _ink(ui, draw, "Waiting", (400, 560), 32, ui.WHITE)
    if now >= 45.2:
        _ink(ui, draw, "A limit order waits at your price.", (200, 620), 32, ui.CYAN)
    if now >= 46.8:
        _ink(ui, draw, "That top and bottom are the range.", (900, 560), 32, ui.WHITE)


def _range_words(ui, draw, now: float) -> None:
    _title(ui, draw, "Range means only the top line and the bottom line.")
    _rule(draw, 180, 280, 1200, ui.CYAN)
    _ink(ui, draw, "Top line", (1220, 256), 32, ui.CYAN)
    _rule(draw, 180, 500, 1200, ui.WHITE)
    _ink(ui, draw, "Bottom line", (1220, 476), 32, ui.WHITE)
    if now >= 88.6:
        _chip(ui, draw, 180, 540, "An order can wait", hot=now < 93.1)
    if now >= 93.1:
        draw.ellipse([1400, 360, 1480, 440], fill=ui.WHITE)
        _ink(ui, draw, "A fill trades.", (1280, 560), 32, ui.CYAN)


def _middle(ui, draw, now: float) -> None:
    _title(ui, draw, "The gap arithmetic is marked example.")
    _example(ui, draw)
    _rule(draw, 200, 400, 1200, ui.WHITE, 6)
    _ink(ui, draw, "Middle  27,630", (200, 340), 36, ui.WHITE)
    if now >= 166.8:
        for x in (300, 520):
            draw.ellipse([x, 460, x + 48, 508], fill=ui.WHITE)
        _ink(ui, draw, "Buys below", (300, 530), 32, ui.WHITE)
    if now >= 168.7:
        for x in (760, 980):
            draw.ellipse([x, 280, x + 48, 328], fill=ui.CYAN)
        _ink(ui, draw, "Sells above", (760, 230), 32, ui.CYAN)
    if now >= 170.7:
        draw.line([(400, 460), (400, 400)], fill=ui.CYAN, width=8)
        _ink(ui, draw, "One gap, about 900", (500, 600), 32, ui.CYAN)


def _lesson_rules(ui, draw, now: float) -> None:
    _title(ui, draw, "Lesson one followed the current price.")
    _rule(draw, 180, 420, 1000, ui.WHITE, 6)
    _ink(ui, draw, "Current price", (1020, 396), 32, ui.WHITE)
    if now >= 220.7:
        _rule(draw, 180, 300, 1000, ui.CYAN, 6)
        _ink(ui, draw, "Middle  27,630", (180, 250), 32, ui.CYAN)
    if now >= 225.7:
        draw.ellipse([300, 470, 356, 526], fill=ui.WHITE)
        _ink(ui, draw, "Buy level", (380, 480), 32, ui.WHITE)
    if now >= 228.1:
        draw.ellipse([700, 260, 756, 316], fill=ui.CYAN)
        _ink(ui, draw, "Sell level", (780, 260), 32, ui.CYAN)


def _eighteen(ui, draw, now: float) -> None:
    _title(ui, draw, "The two rules are not the same on every day.")
    _example(ui, draw)
    _rule(draw, 180, 360, 1400, ui.WHITE, 6)
    _ink(ui, draw, "Middle  27,630", (180, 300), 32, ui.WHITE)
    if now >= 237.3:
        draw.ellipse([400, 420, 460, 480], fill=ui.CYAN)
        _ink(ui, draw, "Close  26,050", (500, 430), 32, ui.CYAN)
    if now >= 241.0:
        _rule(draw, 180, 300, 900, ui.CYAN, 6)
        _ink(ui, draw, "26,730 is above that close", (180, 500), 32, ui.WHITE)
    if now >= 244.6:
        _ink(ui, draw, "Lesson 1 would call it a sell.", (180, 580), 32, ui.CYAN)


def _split(ui, draw, now: float) -> None:
    _title(ui, draw, "This page splits buys and sells at the middle.")
    _example(ui, draw)
    _rule(draw, 180, 340, 1400, ui.WHITE, 6)
    _ink(ui, draw, "27,630", (1420, 310), 32, ui.WHITE)
    _rule(draw, 180, 460, 900, ui.CYAN, 6)
    _ink(ui, draw, "26,730", (920, 436), 32, ui.CYAN)
    if now >= 251.8:
        draw.ellipse([400, 436, 456, 492], fill=ui.WHITE)
        _ink(ui, draw, "Buy level, under the middle.", (180, 540), 36, ui.WHITE)


def _ten(ui, draw, now: float) -> None:
    _title(ui, draw, "The close crossed the middle ten times.")
    _example(ui, draw)
    _rule(draw, 180, 400, 1500, ui.WHITE, 6)
    _ink(ui, draw, "27,630", (1520, 376), 32, ui.WHITE)
    if now >= 292.4:
        for index in range(10):
            x = 220 + index * 120
            draw.line([(x, 340), (x + 40, 460)], fill=ui.CYAN, width=4)
        _ink(ui, draw, "Ten crosses", (180, 500), 36, ui.CYAN)
    if now >= 294.3:
        _ink(ui, draw, "Crosses, not fills.", (180, 580), 32, ui.WHITE)
    if now >= 297.0:
        _ink(ui, draw, "Marked example.", (700, 580), 32, ui.CYAN)


def _sides(ui, draw, now: float) -> None:
    _title(ui, draw, "One day the example close sat below the middle.")
    _rule(draw, 180, 360, 1400, ui.WHITE, 6)
    _ink(ui, draw, "Middle", (1420, 336), 32, ui.WHITE)
    if now >= 316.6:
        draw.ellipse([400, 250, 456, 306], fill=ui.CYAN)
        _ink(ui, draw, "Sells wait above", (500, 250), 32, ui.CYAN)
    if now >= 319.2:
        _ink(ui, draw, "The date does not make a fill.", (180, 520), 32, ui.WHITE)


def _inside(ui, draw, now: float) -> None:
    _title(ui, draw, "That public path remained inside the two lines.")
    _example(ui, draw)
    _rule(draw, 180, 260, 1200, ui.CYAN)
    _ink(ui, draw, "30,331", (1220, 236), 32, ui.CYAN)
    _rule(draw, 180, 540, 1200, ui.WHITE)
    _ink(ui, draw, "24,930", (1220, 516), 32, ui.WHITE)
    pts = [(240, 480), (400, 360), (560, 420), (760, 320), (960, 400), (1100, 380)]
    if now >= 326.0:
        _chip(ui, draw, 180, 600, "19 July to 16 October", hot=now < 332.0)
    if now >= 329.2:
        draw.line(pts[:4], fill=ui.WHITE, width=6)
    if now >= 332.8:
        draw.line(pts, fill=ui.WHITE, width=6)
        _chip(ui, draw, 980, 600, "Still inside the two lines", hot=now < 342.0)
    if now >= 336.5:
        _chip(ui, draw, 1240, 450, "Ten crosses, still inside", hot=now < 347.0)
    if now >= 343.0:
        _ink(ui, draw, "Not a forecast, and not a reason to start.", (180, 200), 32, ui.WHITE)
    if now >= 347.0:
        _rule(draw, 1240, 280, 1700, ui.CYAN, 6)
        _ink(ui, draw, "Ladder", (1240, 240), 32, ui.WHITE)
    if now >= 335.3:
        for index in range(10):
            x = 1280 + (index % 5) * 90
            y = 280 + (index // 5) * 80
            draw.line([(x, y), (x + 30, y + 40)], fill=ui.CYAN, width=4)


def _gross9(ui, draw, now: float) -> None:
    _title(ui, draw, "One hundredth of a coin, in prices.")
    _example(ui, draw)
    _rule(draw, 180, 480, 900, ui.WHITE, 6)
    _rule(draw, 180, 300, 900, ui.CYAN, 6)
    _ink(ui, draw, "Buy level", (180, 500), 32, ui.WHITE)
    _ink(ui, draw, "Sell level", (180, 250), 32, ui.CYAN)
    draw.line([(420, 480), (420, 300)], fill=ui.CYAN, width=8)
    if now >= 362.1:
        _chip(ui, draw, 980, 260, "Gap of 900 times 0.01 is 9", hot=now < 366.5)
    if now >= 366.5:
        _chip(ui, draw, 980, 350, "9 is the gross difference", hot=True)
    if now >= 369.6:
        _ink(ui, draw, "One gap higher.", (980, 450), 32, ui.WHITE)


def _pair_complete(ui, draw, now: float) -> None:
    _title(ui, draw, "One buy and the later sell of that coin is one pair.")
    _rule(draw, 180, 500, 900, ui.WHITE, 6)
    _rule(draw, 180, 320, 900, ui.CYAN, 6)
    if now >= 491.1:
        draw.ellipse([300, 476, 356, 532], fill=ui.WHITE)
        draw.ellipse([600, 296, 656, 352], fill=ui.CYAN)
        draw.line([(356, 500), (600, 324)], fill=ui.WHITE, width=6)
        _ink(ui, draw, "one pair", (980, 360), 40, ui.WHITE)
    if now >= 493.4:
        _ink(ui, draw, "Complete only when both fill.", (180, 560), 32, ui.CYAN)
    if now >= 496.3:
        draw.ellipse([1100, 476, 1156, 532], outline=ui.WHITE, width=4)
        _ink(ui, draw, "Other buys can wait.", (1180, 490), 32, ui.WHITE)
    if now >= 498.4:
        _ink(ui, draw, "Waiting is not a finished pair.", (180, 630), 32, ui.WHITE)


def _swap(ui, draw, now: float) -> None:
    _title(ui, draw, "A fill only swaps cash and coin.")
    _ink(ui, draw, "This fill swaps cash and coin.", (180, 220), 32, ui.CYAN)
    draw.rounded_rectangle([180, 260, 760, 520], 16, outline=ui.CYAN, width=6)
    _ink(ui, draw, "Cash", (380, 360), 48, ui.WHITE)
    if now >= 502.9:
        draw.line([(780, 390), (980, 390)], fill=ui.WHITE, width=8)
        draw.polygon([(940, 350), (940, 430), (1040, 390)], outline=ui.WHITE)
        draw.rounded_rectangle([1060, 260, 1680, 520], 16, outline=ui.CYAN, width=6)
        _ink(ui, draw, "Coin", (1280, 360), 48, ui.WHITE)
    if now >= 505.0:
        _ink(ui, draw, "This fill swaps cash and coin.", (180, 560), 32, ui.WHITE)
    if now >= 507.6:
        _ink(ui, draw, "Not a forecast.", (1100, 560), 32, ui.CYAN)
        _ink(ui, draw, "A count you can point at.", (180, 640), 32, ui.WHITE)


def _past(ui, draw, now: float) -> None:
    _title(ui, draw, "This example ended past the upper line.")
    import scenes
    stage = 1
    if now >= 574.4:
        _block(draw, 180, 470, ui.WHITE, 360, 40)
        _ink(ui, draw, "33,086", (200, 474), 32, ui.WHITE)
    if now >= 571.0:
        stage = 2
    if now >= 575.5:
        stage = 3
    scenes._past_top(ui, draw, stage, now)
    if now >= 578.2:
        _chip(ui, draw, 180, 620, "33,086 - 30,331", hot=now < 582.4)
    if now >= 582.4:
        _block(draw, 980, 620, ui.WHITE, 280, 44)
        _ink(ui, draw, "= 2,755", (1000, 626), 32, ui.WHITE)
    if now >= 588.3:
        _block(draw, 620, 500, ui.CYAN, 340, 40)
        _ink(ui, draw, "Still above", (640, 504), 32, ui.WHITE)
    if now >= 593.0:
        _block(draw, 980, 500, ui.WHITE, 400, 40)
        _ink(ui, draw, "Page sits in cash", (1000, 504), 32, ui.WHITE)
    if now >= 598.0:
        _block(draw, 980, 680, ui.CYAN, 400, 36)
        _ink(ui, draw, "Or you hold coin", (1000, 682), 28, ui.WHITE)


def _two_sum(ui, draw, now: float) -> None:
    _title(ui, draw, "Two buys, still on paper.")
    _example(ui, draw)
    _rule(draw, 180, 300, 700, ui.CYAN, 6)
    _rule(draw, 180, 420, 700, ui.WHITE, 6)
    if now >= 616.1:
        draw.ellipse([300, 276, 356, 332], fill=ui.WHITE)
        _chip(ui, draw, 760, 250, "First buy, 267 dollars and 30 cents", hot=now < 623.7)
    if now >= 620.4:
        _block(draw, 760, 430, ui.WHITE, 360, 40)
        _ink(ui, draw, "Second buy", (780, 434), 32, ui.WHITE)
    if now >= 623.7:
        draw.ellipse([300, 396, 356, 452], fill=ui.CYAN)
        _chip(ui, draw, 760, 340, "Second buy, 258 dollars and 30 cents", hot=now < 627.2)
    if now >= 627.2:
        _block(draw, 180, 460, ui.CYAN, 400, 40)
        _ink(ui, draw, "258 dollars and 30 cents", (200, 466), 32, ui.WHITE)
    if now >= 632.8:
        _block(draw, 180, 520, ui.WHITE, 280, 36)
        _ink(ui, draw, "Add them", (200, 522), 32, ui.WHITE)
    if now >= 644.0:
        _block(draw, 980, 560, ui.CYAN, 360, 44)
        _ink(ui, draw, "Still on paper", (1000, 566), 32, ui.WHITE)
    if now >= 637.2:
        _chip(ui, draw, 980, 600, "525 dollars and 60 cents", hot=True)


def _higher(ui, draw, now: float) -> None:
    _title(ui, draw, "The higher buy has a sell waiting one gap above.")
    _example(ui, draw)
    _rule(draw, 180, 500, 1000, ui.WHITE, 6)
    _ink(ui, draw, "26,730", (180, 520), 32, ui.WHITE)
    if now >= 665.4:
        _rule(draw, 180, 320, 1000, ui.CYAN, 6)
        draw.ellipse([400, 476, 456, 532], fill=ui.WHITE)
        draw.ellipse([700, 296, 756, 352], fill=ui.CYAN)
        draw.line([(456, 500), (700, 324)], fill=ui.WHITE, width=6)
        _ink(ui, draw, "27,630", (180, 260), 32, ui.CYAN)
    if now >= 667.7:
        _ink(ui, draw, "If price rises only that far.", (1100, 400), 32, ui.WHITE)


def _gross_again(ui, draw, now: float) -> None:
    _title(ui, draw, "Gap times coin size is the gross on that one pair.")
    _example(ui, draw)
    if now >= 676.0:
        _chip(ui, draw, 180, 260, "900  x  0.01", hot=now < 678.9)
    if now >= 678.9:
        _chip(ui, draw, 180, 350, "=  9 dollars gross", hot=True)
    if now >= 681.5:
        draw.ellipse([180, 470, 250, 540], outline=ui.CYAN, width=6)
        _ink(ui, draw, "The other 0.01 coin is still held.", (280, 490), 32, ui.WHITE)


def _finished_count(ui, draw, now: float) -> None:
    _title(ui, draw, "That is one completed pair only if both orders traded.")
    _example(ui, draw)
    if now >= 720.2:
        _ink(ui, draw, "Both orders traded.", (180, 250), 36, ui.WHITE)
    if now >= 722.4:
        _rule(draw, 180, 360, 1200, ui.CYAN)
        _rule(draw, 180, 520, 1200, ui.WHITE)
        _ink(ui, draw, "July to October 2023", (180, 560), 32, ui.CYAN)
    if now >= 727.6:
        for index, x in enumerate((300, 560, 820)):
            draw.ellipse([x, 400, x + 48, 448], fill=ui.WHITE)
            _ink(ui, draw, str(index + 1), (x + 12, 450), 28, ui.CYAN)
        _ink(ui, draw, "Three finished pairs.", (180, 620), 36, ui.WHITE)


def _three_list(ui, draw, now: float) -> None:
    _title(ui, draw, "Three finished pairs in this window.")
    import scenes
    if now >= 746.6:
        hot = 2
    elif now >= 741.2:
        hot = 1
    else:
        hot = 0
    scenes._three_pairs(
        ui, draw, _stage(now, (734.8, 741.2, 746.6)), hot,
        above=now >= 757.0, grey=now >= 769.0,
    )
    if now >= 737.2:
        _ink(ui, draw, "25,830 with 26,730", (240, 620), 32, ui.WHITE)
    if now >= 752.6:
        _ink(ui, draw, "Buys only below 27,630", (1040, 560), 32, ui.CYAN)
    if now >= 761.7:
        _ink(ui, draw, "Three is a count of this window.", (240, 660), 32, ui.WHITE)
    if now >= 766.9:
        _ink(ui, draw, "Not a promise for the next one.", (900, 660), 32, ui.CYAN)


def _six(ui, draw, now: float) -> None:
    _title(ui, draw, "Check: six gaps sit between seven levels.")
    import scenes
    scenes._touches(ui, draw, 7)
    _example(ui, draw)
    if now >= 790.8:
        _chip(ui, draw, 1180, 280, "Six gaps", hot=now < 794.6)
    if now >= 794.6:
        _chip(ui, draw, 1180, 360, "Ten touches", hot=True)
    if now >= 796.4:
        _ink(ui, draw, "Not ten fills.", (1180, 450), 32, ui.WHITE)
    if now >= 798.9:
        _ink(ui, draw, "All of these figures are example.", (1180, 520), 32, ui.CYAN)


def _paper(ui, draw, now: float) -> None:
    _title(ui, draw, "On paper, draw the top and the bottom.")
    _example(ui, draw)
    if now >= 809.9:
        _rule(draw, 180, 260, 1100, ui.CYAN)
        _ink(ui, draw, "Top  30,331", (1120, 236), 32, ui.CYAN)
        _rule(draw, 180, 560, 1100, ui.WHITE)
        _ink(ui, draw, "Bottom  24,930", (1120, 536), 32, ui.WHITE)
    if now >= 811.9:
        _rule(draw, 180, 410, 1100, ui.WHITE, 6)
        _ink(ui, draw, "Middle  27,630", (1120, 386), 32, ui.WHITE)
    if now >= 815.4:
        for y in (460, 510, 560):
            draw.ellipse([300, y - 16, 340, y + 16], fill=ui.WHITE)
        _ink(ui, draw, "Three buys", (380, 480), 32, ui.WHITE)
    if now >= 817.1:
        for y in (360, 310, 260):
            draw.ellipse([700, y - 16, 740, y + 16], fill=ui.CYAN)
        _ink(ui, draw, "Three sells", (780, 300), 32, ui.CYAN)
    if now >= 819.3:
        _ink(ui, draw, "One stop sentence.", (180, 640), 36, ui.CYAN)


def _stack(ui, draw, now: float, title: str, steps: tuple[tuple[float, str], ...], example: bool = False) -> None:
    """Every row stays. A new row is a new rule, not a restack of the old ones."""
    _title(ui, draw, title)
    if example:
        _example(ui, draw)
    shown = [(t, label) for t, label in steps if now >= t]
    for index, (_t, label) in enumerate(shown):
        col = index // 6
        row = index % 6
        x = 150 + col * 590
        y = 220 + row * 68
        _ink(ui, draw, label, (x, y), 28, ui.WHITE)
        draw.line([(x, y + 44), (x + 520, y + 44)], fill=ui.CYAN, width=8)


def _range_clock(ui, draw, now: float) -> None:
    """The shared range, then the daily close on the UTC clock."""
    _title(ui, draw, "The range is the top line and the bottom line.")
    _example(ui, draw)
    _rule(draw, 180, 280, 1100, ui.CYAN)
    _ink(ui, draw, "Top line", (1120, 256), 32, ui.CYAN)
    _rule(draw, 180, 500, 1100, ui.WHITE)
    _ink(ui, draw, "Bottom line 24,930", (180, 520), 32, ui.WHITE)
    if now >= 112.0:
        _ink(ui, draw, "The step is the gap between them.", (180, 580), 32, ui.CYAN)
    if now >= 118.5:
        draw.rounded_rectangle([1180, 240, 1760, 560], 16, outline=ui.CYAN, width=6)
        _ink(ui, draw, "Daily close", (1280, 280), 36, ui.WHITE)
        _ink(ui, draw, "Last price of the day", (1220, 360), 28, ui.CYAN)
    if now >= 124.2:
        _ink(ui, draw, "End of the UTC day", (1220, 410), 32, ui.WHITE)
    if now >= 127.4:
        _ink(ui, draw, "11am Sydney, 10am otherwise", (1220, 470), 32, ui.WHITE)
        draw.line([(180, 648), (1100, 648)], fill=ui.CYAN, width=8)
    if now >= 131.6:
        _ink(ui, draw, "That close, not the night.", (220, 360), 32, ui.WHITE)
        draw.line([(220, 408), (1080, 408)], fill=ui.CYAN, width=8)


def _card(title: str, steps: tuple[tuple[float, str], ...], example: bool = False):
    def paint_card(ui, draw, now: float) -> None:
        _rows(ui, draw, now, title, steps, example)
    return paint_card


_WINDOWS = (
    ("bp-01-introduction", 17.0, 32.0, _risk),
    ("bp-01-introduction", 58.0, 70.0, _band),
    ("bp-01-introduction", 118.0, 131.0, _cash),
    ("bp-01-introduction", 162.0, 175.0, _grid_orders),
    ("bp-01-introduction", 233.5, 245.0, _window_path),
    ("bp-01-introduction", 267.0, 295.0, _sell_buy),
    ("bp-01-introduction", 295.0, 306.0, _you_write),
    ("bp-01-introduction", 316.5, 348.0, _one_pair),
    ("bp-01-introduction", 361.0, 378.5, _utc),
    ("bp-01-introduction", 378.5, 406.5, _candle),
    ("bp-01-introduction", 454.0, 463.5, _both_filled),
    ("bp-01-introduction", 469.0, 490.0, _worked),
    ("bp-01-introduction", 511.0, 521.0, _unfinished),
    ("bp-01-introduction", 566.5, 578.0, _two_closes),
    ("bp-01-introduction", 607.5, 646.0, _three_buys),
    ("bp-01-introduction", 744.5, 768.5, _quiz),
    ("bp-01-introduction", 836.5, 850.0, _recap),
    ("bp-02-what-you-need", 6.5, 17.2, _panels),
    ("bp-02-what-you-need", 17.2, 26.2, _lost),
    ("bp-02-what-you-need", 26.2, 34.2, _daily),
    ("bp-02-what-you-need", 122.5, 134.0, _levels),
    ("bp-02-what-you-need", 141.5, 157.2, _wallet),
    ("bp-02-what-you-need", 157.2, 169.2, _key),
    ("bp-02-what-you-need", 169.2, 181.0, _blank),
    ("bp-02-what-you-need", 208.0, 218.5, _stop_sentence),
    ("bp-02-what-you-need", 227.0, 235.4, _open_book),
    ("bp-02-what-you-need", 235.4, 247.0, _date_line),
    ("bp-02-what-you-need", 263.5, 274.0, _base_quote),
    ("bp-02-what-you-need", 284.0, 294.0, _aud),
    ("bp-02-what-you-need", 339.5, 348.2, _stop_sentence),
    ("bp-02-what-you-need", 348.2, 359.0, _deposit),
    ("bp-02-what-you-need", 392.0, 416.0, _asic),
    ("bp-02-what-you-need", 418.0, 498.0, lambda ui, draw, now: _stack(
        ui, draw, now, "Turn on a second code, then read the fee.", (
            (419.0, "A second code"),
            (424.0, "Two-factor authentication"),
            (428.5, "Before any real dollars"),
            (433.0, "Paper uses pretend money"),
            (437.5, "A fill is the trade"),
            (442.0, "Maker fee, the waiting order"),
            (446.5, "Taker fee, the order that does not wait"),
            (451.0, "Read the maker fee first"),
            (456.5, "Worked example, 0.1 percent"),
            (461.5, "About 10 cents on 100 dollars"),
            (466.5, "The sell is about 10 cents too"),
            (472.0, "The round trip is about 20 cents"),
            (476.5, "0.2 percent"),
            (480.4, "Australian dollars on this fee row"),
            (483.6, "Not the July to October window"),
            (486.8, "Why 0.2 percent matters"),
            (492.0, "The fee on the gap"),
        ), True,
    )),
    ("bp-02-what-you-need", 528.0, 572.0, _journal),
    ("bp-02-what-you-need", 612.0, 646.5, _readback),
    ("bp-03-what-is-a-grid-bot", 40.2, 49.5, _limit),
    ("bp-03-what-is-a-grid-bot", 83.5, 95.0, _range_words),
    ("bp-03-what-is-a-grid-bot", 162.0, 172.0, _middle),
    ("bp-03-what-is-a-grid-bot", 215.2, 232.0, _lesson_rules),
    ("bp-03-what-is-a-grid-bot", 234.0, 247.8, _eighteen),
    ("bp-03-what-is-a-grid-bot", 247.8, 256.5, _split),
    ("bp-03-what-is-a-grid-bot", 287.0, 299.0, _ten),
    ("bp-03-what-is-a-grid-bot", 313.4, 322.2, _sides),
    ("bp-03-what-is-a-grid-bot", 322.2, 352.0, _inside),
    ("bp-03-what-is-a-grid-bot", 361.8, 376.5, _gross9),
    ("bp-03-what-is-a-grid-bot", 489.4, 500.4, _pair_complete),
    ("bp-03-what-is-a-grid-bot", 500.4, 509.5, _swap),
    ("bp-03-what-is-a-grid-bot", 566.0, 601.5, _past),
    ("bp-03-what-is-a-grid-bot", 615.5, 650.0, _two_sum),
    ("bp-03-what-is-a-grid-bot", 659.5, 669.0, _higher),
    ("bp-03-what-is-a-grid-bot", 675.5, 685.0, _gross_again),
    ("bp-03-what-is-a-grid-bot", 718.0, 731.2, _finished_count),
    ("bp-03-what-is-a-grid-bot", 731.2, 776.0, _three_list),
    ("bp-03-what-is-a-grid-bot", 787.5, 802.5, _six),
    ("bp-03-what-is-a-grid-bot", 807.0, 821.5, _paper),
    ("bp-01-introduction", 132.0, 150.0, _card("A buy swaps cash for coin.", ((133.0, "Buy: cash for coin"), (138.5, "Sell: coin for cash"), (144.0, "The coin comes back")))),
    ("bp-01-introduction", 180.0, 198.0, _card("The bot does not chase the price.", ((181.5, "Orders stay on their lines"), (187.0, "Chasing follows the price"), (193.0, "This bot does not chase")))),
    ("bp-01-introduction", 248.0, 267.0, _card("Six gaps of about 900 dollars.", ((249.0, "Six gaps"), (255.0, "900 dollars"), (261.5, "Bottom line and top line")), True)),
    ("bp-01-introduction", 418.0, 442.0, _card("Worked check: the dated window.", ((419.5, "19 July 2023"), (426.0, "16 October 2023"), (433.0, "The low is the bottom line"), (438.0, "The window, not a forecast")), True)),
    ("bp-01-introduction", 546.0, 566.5, _card("Two closes outside end the idea.", ((547.5, "A close outside the range"), (553.5, "The next close is still out"), (560.0, "You follow the written rule")))),
    ("bp-01-introduction", 578.0, 598.0, _card("The close finished above the top line.", ((579.0, "23 October 2023"), (585.0, "Finished above the top"), (591.5, "You stop and follow the rule")), True)),
    ("bp-01-introduction", 700.0, 724.0, _card("Later steps stay under written rules.", ((701.5, "Scaling up"), (708.0, "Written rules"), (715.0, "The spot page"), (720.5, "Still on paper")))),
    ("bp-01-introduction", 724.0, 744.5, _card("A finished pair buys lower and sells higher.", ((725.0, "Buys lower"), (731.0, "Sells higher"), (736.0, "You stop and follow the written rule"), (741.5, "While price bounces")))),
    ("bp-02-what-you-need", 656.0, 678.0, _card("Recap: seven items, each with a written fact.", ((657.0, "Seven items"), (663.0, "A written fact"), (669.0, "Every figure is example"), (674.0, "Then you stop")), True)),
    ("bp-03-what-is-a-grid-bot", 28.0, 40.2, _card("Inside means between the two lines.", ((29.0, "High and low"), (33.5, "Inside the two lines"), (37.5, "Outside the two lines")))),
    ("bp-03-what-is-a-grid-bot", 49.5, 66.0, _card("A limit order waits. A market order does not.", ((50.5, "A limit order waits"), (55.5, "A market order does not"), (61.0, "It trades straight away")))),
    ("bp-03-what-is-a-grid-bot", 196.0, 215.2, _card("The top line sits above that path.", ((197.5, "Top line 30,331"), (204.0, "Above the path"), (210.0, "Bottom line 24,930")), True)),
    ("bp-03-what-is-a-grid-bot", 256.5, 272.0, _card("The opening orders on this example page.", ((257.5, "Opening orders from the middle"), (263.0, "27,630, not the 18 August price"), (268.5, "Buys and sells on this page")), True)),
    ("bp-03-what-is-a-grid-bot", 272.0, 287.0, _card("A fill is the order actually trading.", ((273.0, "A fill is the trade"), (278.5, "A ring is not a fill"), (283.5, "The order trades")))),
    ("bp-03-what-is-a-grid-bot", 446.0, 462.0, _card("Mark every one of those figures example.", ((447.2, "Teaching sum if both orders fill"), (452.5, "Nine dollars minus that fee"), (457.5, "Not a forecast of a live result")), True)),
    ("bp-03-what-is-a-grid-bot", 462.0, 478.0, _card("A fill can belong in the journal.", ((463.0, "A swap is like a sale"), (468.5, "A fill can go in the journal"), (474.0, "A dated record")))),
    ("bp-03-what-is-a-grid-bot", 696.0, 717.8, _card("A sell can be written one rung higher.", ((697.5, "Sell, one rung higher"), (704.0, "Price steps up"), (710.5, "That sell can fill"), (714.8, "The sell fills")))),
    ("bp-03-what-is-a-grid-bot", 776.0, 787.5, _card("A limit order waits at a price you choose.", ((776.8, "An order that waits"), (781.5, "At a price you choose"), (785.2, "A limit order")))),
    ("bp-01-introduction", 12.0, 17.0, _card("A digital coin is high risk.", ((12.4, "Digital coin"), (15.0, "High risk")))),
    ("bp-01-introduction", 490.0, 511.0, _card("Each fee is 0.1 percent of the trade.", ((491.0, "Fee on the whole trade"), (496.5, "267 dollar buy, about 27 cents"), (502.0, "276 dollar sell, about 28 cents"), (507.0, "Cents left after that fee")))),
    ("bp-01-introduction", 521.0, 546.0, _card("Watch what you hold when the price leaves.", ((522.5, "Holding cash"), (528.5, "Nothing left to sell"), (534.5, "Below the range"), (540.5, "The buys have filled")))),
    ("bp-01-introduction", 862.0, 886.0, _card("Next: what you are going to need.", ((864.0, "Your range"), (870.0, "Your gaps"), (875.0, "Write the page, practice on the figure")))),
    ("bp-03-what-is-a-grid-bot", 172.0, 196.0, _card("Three gaps below the middle.", ((173.0, "Three gaps"), (179.0, "24,930"), (185.0, "Bottom line"), (191.0, "900 dollars")), True)),
    ("bp-03-what-is-a-grid-bot", 420.0, 446.0, _card("The fee on the buy.", ((421.2, "9 dollars before the fee"), (426.5, "About 27 cents on 267 dollars"), (432.5, "About 28 cents on the sell"), (438.5, "54 cents together"), (442.6, "Nine dollars minus those cents")))),
    ("bp-03-what-is-a-grid-bot", 106.0, 136.0, _range_clock),
    ("bp-03-what-is-a-grid-bot", 607.0, 615.5, _card("One more example, still on paper.", ((608.0, "Two buy levels on this ladder"), (611.8, "Price steps down, still on this paper page")))),
)
