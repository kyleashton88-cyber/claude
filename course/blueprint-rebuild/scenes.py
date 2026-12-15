"""Full-frame figures for the segments that were only a sentence.

Each picture is drawn with the lesson colours. The words are the lesson's own.
"""

from __future__ import annotations

KEEP = (
    ("bp-01-introduction", 305.0, 326.0),
    ("bp-01-introduction", 361.0, 378.5),
    ("bp-01-introduction", 388.0, 406.0),
    ("bp-01-introduction", 463.0, 520.0),
    ("bp-01-introduction", 608.0, 668.0),
    ("bp-02-what-you-need", 246.7, 293.0),
    ("bp-02-what-you-need", 436.0, 516.5),
    ("bp-02-what-you-need", 528.0, 612.0),
)

STEPS = (
    "Introduction",
    "What you need",
    "A grid bot",
    "Market regimes",
    "Spacing",
    "The range",
    "Entry and exit",
    "A paper test",
    "Weekly checks",
    "Common mistakes",
    "Scaling up",
)


def _kept(lesson: str, now: float) -> bool:
    return any(lesson == name and start <= now < end for name, start, end in KEEP)


def _phase(now: float, start: float, n: int = 2) -> int:
    return int(max(0.0, now - start) // 6) % n


def paint(ui, draw, lesson: str, now: float) -> bool:
    if _bespoke(ui, draw, lesson, now):
        return True
    for name, start, end, family, headline in WINDOWS:
        if name == lesson and start <= now < end:
            if _kept(lesson, now):
                return False
            ui._draw_headline(draw, headline, 120)
            _draw(ui, draw, family, now, start, headline, lesson)
            return True
    return False


def _draw(ui, draw, family: str, now: float, start: float, headline: str, lesson: str) -> None:
    age = max(0.0, now - start)
    # Family paces differ, and a reveal is a part of that figure.
    # A shared 5.0 s or 5.5 s beat is not a pace.
    pace = {
        "ladder": (2.4, 6.7, 11.8),
        "chip": (3.2, 7.9, 12.6),
        "engine": (2.8, 7.1, 12.4),
        "stop": (3.6, 8.4, 13.1),
        "notebook": (2.1, 6.2, 11.4),
        "paper": (3.8, 8.8, 13.7),
        "balance": (2.9, 7.6, 12.9),
        "shop": (3.3, 8.2, 13.4),
        "fee": (2.6, 6.9, 11.9),
        "lock": (4.1, 9.2, 14.2),
        "journal": (3.0, 7.4, 12.2),
    }.get(family, (4.4, 9.6, 14.8))
    stage = sum(1 for mark in pace if age >= mark)
    if family == "roadmap":
        _roadmap(ui, draw, now, lesson)
    elif family == "warn":
        _warn(ui, draw)
    elif family == "paper":
        _paper(ui, draw, stage)
    elif family == "notebook":
        _notebook(ui, draw, stage)
    elif family == "idle":
        _idle(ui, draw, now)
    elif family == "balance":
        _balance(ui, draw, stage)
    elif family == "shop":
        _shop(ui, draw, stage)
    elif family == "chip":
        _chip(ui, draw, stage)
    elif family == "engine":
        _engine(ui, draw, stage)
    elif family == "stop":
        _stop(ui, draw, stage)
    elif family == "fee":
        _fee(ui, draw, stage)
    elif family == "journal":
        _journal(ui, draw)
    elif family == "ladder":
        _ladder(ui, draw, stage)
    elif family == "lock":
        _lock(ui, draw, stage)
    else:
        _plain(ui, draw, headline)


def _text(ui, draw, text: str, xy, size: int, fill) -> None:
    draw.text(xy, text, font=ui.font(size), fill=fill)


# Spoken step times in lesson one. The light follows the caption, and it does not loop.
_ROAD_TIMES = (
    (688.8, 0),
    (691.2, 1),
    (692.9, 2),
    (696.8, 3),
    (698.5, 4),
    (700.3, 5),
    (701.2, 6),
    (705.6, 7),
    (707.4, 8),
    (709.2, 9),
    (711.1, 10),
)

# Two short lines so a long name stays inside its own box.
_ROAD_LINES = {
    "Introduction": ("Introduction",),
    "What you need": ("What you", "need"),
    "A grid bot": ("A grid", "bot"),
    "Market regimes": ("Market", "regimes"),
    "Spacing": ("Spacing",),
    "The range": ("The range",),
    "Entry and exit": ("Entry and", "exit"),
    "A paper test": ("A paper", "test"),
    "Weekly checks": ("Weekly", "checks"),
    "Common mistakes": ("Common", "mistakes"),
    "Scaling up": ("Scaling", "up"),
}


def _roadmap(ui, draw, now: float, lesson: str) -> None:
    lit = -1
    if lesson == "bp-01-introduction" and now >= 687:
        for mark, index in _ROAD_TIMES:
            if now >= mark:
                lit = index
    elif lesson == "bp-01-introduction" and now < 30:
        lit = 0
    for index, name in enumerate(STEPS):
        col = index if index < 6 else index - 6
        row = 0 if index < 6 else 1
        x = 96 + col * 300
        y = 250 + row * 200
        on = index == lit
        draw.rounded_rectangle([x, y, x + 280, y + 170], 12, outline=ui.CYAN, width=4 if on else 2, fill=(0, 150, 185) if on else None)
        ink = ui.NAVY if on else ui.WHITE
        _text(ui, draw, f"{index + 1}", (x + 16, y + 16), 28, ink)
        yy = y + 64
        for line in _ROAD_LINES[name]:
            _text(ui, draw, line, (x + 16, yy), 28, ink)
            yy += 36


def _warn(ui, draw) -> None:
    draw.polygon([(960, 240), (760, 520), (1160, 520)], outline=ui.CYAN)
    _text(ui, draw, "!", (940, 340), 72, ui.CYAN)
    _text(ui, draw, "Past prices are not future results.", (520, 560), 36, ui.WHITE)


def _paper(ui, draw, phase: int) -> None:
    draw.rounded_rectangle([180, 240, 980, 640], 16, outline=ui.CYAN, width=4)
    _text(ui, draw, "Notes", (220, 270), 40, ui.WHITE)
    lines = ("Top of the range  30,331", "Bottom of the range  24,930", "One gap, about 900")
    for index, line in enumerate(lines):
        ink = ui.CYAN if index == phase else ui.WHITE
        _text(ui, draw, line, (220, 360 + index * 70), 32, ink)
    draw.rounded_rectangle([1100, 280, 1700, 560], 16, outline=ui.CYAN, width=2)
    _text(ui, draw, "Screen stays off", (1160, 390), 36, ui.WHITE)


def _notebook(ui, draw, phase: int) -> None:
    draw.rounded_rectangle([240, 230, 1500, 660], 12, outline=ui.CYAN, width=4)
    rows = ("Date", "EXAMPLE  24,930 bottom", "EXAMPLE  30,331 top", "The stop sentence")
    for index, row in enumerate(rows):
        y = 280 + index * 80
        if index <= min(phase, 3):
            draw.rectangle([280, y - 8, 1460, y + 48], fill=(0, 90, 120))
        _text(ui, draw, row, (300, y), 32, ui.WHITE)


def _idle(ui, draw, now: float) -> None:
    """Top exit first. The fall through the bottom is a second path."""
    draw.line([(240, 300), (1500, 300)], fill=ui.CYAN, width=4)
    draw.line([(240, 520), (1500, 520)], fill=ui.WHITE, width=4)
    _text(ui, draw, "Top of the range", (240, 250), 32, ui.CYAN)
    _text(ui, draw, "Bottom of the range", (240, 540), 32, ui.WHITE)
    draw.line([(400, 460), (900, 260)], fill=ui.WHITE, width=4)
    _text(ui, draw, "Buys are idle.", (960, 240), 32, ui.WHITE)
    if now >= 74.5:
        draw.line([(700, 400), (1100, 640)], fill=ui.CYAN, width=4)
        _text(ui, draw, "Coin held, worth less.", (1120, 600), 32, ui.CYAN)
    if now >= 78.5:
        draw.ellipse([240, 600, 320, 680], outline=ui.CYAN, width=6)
        _text(ui, draw, "Holding coin", (340, 612), 32, ui.WHITE)
        draw.line([(560, 676), (1400, 676)], fill=ui.CYAN, width=8)


def _balance(ui, draw, phase: int) -> None:
    draw.rounded_rectangle([200, 280, 820, 560], 16, outline=ui.CYAN, width=4)
    _text(ui, draw, "Cash", (420, 340), 48, ui.WHITE)
    _text(ui, draw, "EXAMPLE  0.01", (420, 440), 32, ui.CYAN)
    if phase >= 1:
        draw.rounded_rectangle([1000, 280, 1620, 560], 16, outline=ui.CYAN, width=4)
        _text(ui, draw, "Coin", (1220, 340), 48, ui.WHITE)
        draw.line([(820, 420), (1000, 420)], fill=ui.CYAN, width=6)
    if phase >= 2:
        _text(ui, draw, "Base and quote", (200, 600), 36, ui.WHITE)


def _shop(ui, draw, phase: int) -> None:
    draw.rounded_rectangle([200, 260, 900, 520], 16, outline=ui.CYAN, width=4)
    _text(ui, draw, "The venue", (360, 360), 48, ui.WHITE)
    _text(ui, draw, "Dollars  and  coin", (280, 440), 32, ui.CYAN)
    labels = ("Identity", "Register", "Listed")
    for index, label in enumerate(labels[: min(phase, 2) + 1]):
        _text(ui, draw, label, (1000, 300 + index * 80), 40, ui.WHITE)


def _chip(ui, draw, phase: int) -> None:
    draw.line([(240, 420), (1500, 420)], fill=ui.CYAN, width=4)
    for index, (x, label) in enumerate(((400, "Waits"), (780, "Fills"), (1160, "Next"))):
        if index > min(phase, 2):
            break
        draw.rounded_rectangle([x, 360, x + 220, 480], 10, fill=(0, 150, 185))
        _text(ui, draw, label, (x + 24, 396), 32, ui.NAVY)
    _text(ui, draw, "EXAMPLE  26,730", (240, 520), 36, ui.WHITE)


def _engine(ui, draw, phase: int) -> None:
    boxes = ((180, "Rules on paper"), (720, "The engine"), (1260, "Orders that wait"))
    for index, (x, label) in enumerate(boxes):
        on = index <= min(phase, 2)
        draw.rounded_rectangle([x, 300, x + 420, 520], 16, outline=ui.CYAN, width=4, fill=(0, 150, 185) if on else None)
        _text(ui, draw, label, (x + 24, 380), 32, ui.NAVY if on else ui.WHITE)
        if index < 2:
            draw.line([(x + 420, 410), (x + 500, 410)], fill=ui.CYAN, width=6)
    _text(ui, draw, "EXAMPLE  26,730", (180, 580), 32, ui.WHITE)


def _stop(ui, draw, phase: int) -> None:
    draw.line([(200, 300), (1500, 300)], fill=ui.CYAN, width=4)
    _text(ui, draw, "Bottom of the range", (200, 240), 32, ui.CYAN)
    marks = ((500, "Close 1"), (900, "Close 2"), (1200, "You act"))
    for index, (x, label) in enumerate(marks):
        if index > min(phase, 2):
            break
        y = 360 if index < 2 else 460
        _text(ui, draw, label, (x, y), 36, ui.WHITE)
    _text(ui, draw, "EXAMPLE  24,930", (200, 560), 32, ui.WHITE)


def _fee(ui, draw, phase: int) -> None:
    draw.rectangle([240, 340, 1500, 460], outline=ui.CYAN, width=4)
    draw.rectangle([240, 340, 320, 460], fill=ui.CYAN)
    draw.rectangle([1420, 340, 1500, 460], fill=ui.CYAN)
    _text(ui, draw, "0.1 percent", (250, 480), 32, ui.WHITE)
    notes = ("Maker", "Taker", "Both sides")
    for index, note in enumerate(notes[: min(phase, 2) + 1]):
        _text(ui, draw, note, (400 + index * 280, 380), 36, ui.WHITE)


def _journal(ui, draw) -> None:
    headers = ("Date", "Amount", "AUD", "Fee", "Plan")
    values = ("17 Aug 2023", "0.01 BTC", "267.30", "0.27", "Yes")
    x = 140
    for label in headers:
        _text(ui, draw, label, (x, 280), 32, ui.CYAN)
        x += 340
    x = 140
    for value in values:
        _text(ui, draw, value, (x, 360), 40, ui.WHITE)
        x += 340
    ui._example_pill(draw, 1500, 200)


def _ladder(ui, draw, phase: int) -> None:
    top, bottom = 260, 520
    left, right = 280, 1400
    ys = [int(bottom - (bottom - top) * i / 6) for i in range(7)]
    for index, y in enumerate(ys):
        lit = index <= min(phase, 6)
        draw.line([(left, y), (right, y)], fill=ui.WHITE if lit else ui.CYAN, width=6 if lit else 3)
    _text(ui, draw, "Top of the range  30,331", (280, 200), 32, ui.WHITE)
    _text(ui, draw, "Bottom of the range  24,930", (280, 560), 32, ui.WHITE)


def _lock(ui, draw, phase: int) -> None:
    draw.rounded_rectangle([700, 280, 1100, 560], 20, outline=ui.CYAN, width=6)
    draw.arc([760, 180, 1040, 420], 200, 340, fill=ui.CYAN, width=6)
    _text(ui, draw, "No seed phrase.", (560, 600), 40, ui.WHITE)


def _plain(ui, draw, headline: str) -> None:
    """A mark under the headline. The headline is not drawn a second time."""
    draw.line([(240, 460), (1500, 460)], fill=ui.CYAN, width=4)
    draw.ellipse([720, 420, 800, 500], outline=ui.WHITE, width=4)


def _head(ui, draw, headline: str) -> None:
    ui._draw_headline(draw, headline, 120)


def _stage(now: float, marks: tuple[float, ...]) -> int:
    """How many spoken marks have passed. The count only rises."""
    found = 0
    for mark in marks:
        if now >= mark:
            found += 1
    return found


def _bespoke(ui, draw, lesson: str, now: float) -> bool:
    """Pictures for the lines a stock stamp was covering. No looping label."""
    if _kept(lesson, now):
        return False
    if lesson == "bp-02-what-you-need" and 348.0 <= now < 436.0:
        _venue(ui, draw, now)
        return True
    if lesson == "bp-02-what-you-need" and 0.0 <= now < 26.0:
        _risk(ui, draw, now, 0.0 if now < 17.0 else 17.0, "lost" if now >= 17.0 else "education")
        return True
    if lesson == "bp-01-introduction" and 6.0 <= now < 32.0:
        _risk(ui, draw, now, 6.4 if now < 17.0 else 17.0, "lost" if now >= 17.0 else "education")
        return True
    if lesson == "bp-03-what-is-a-grid-bot" and 8.0 <= now < 26.0:
        _risk(ui, draw, now, 8.0 if now < 18.0 else 18.0, "lost" if now >= 18.0 else "education")
        if now >= 22.0:
            draw.line([(200, 220), (1700, 220)], fill=ui.CYAN, width=4)
            draw.line([(200, 660), (1700, 660)], fill=ui.WHITE, width=4)
            _text(ui, draw, "High", (200, 180), 32, ui.CYAN)
            _text(ui, draw, "Low", (200, 680), 32, ui.WHITE)
        return True
    if lesson == "bp-02-what-you-need" and 26.0 <= now < 34.0:
        _head(ui, draw, "A daily close is the last price of that day.")
        _one_close(ui, draw)
        return True
    if lesson == "bp-02-what-you-need" and 70.0 <= now < 83.0:
        _head(ui, draw, "Seven items, each with a reason.")
        _seven(ui, draw, now)
        return True
    if lesson == "bp-02-what-you-need" and 116.0 <= now < 133.0:
        _head(ui, draw, "Range, levels, and the gap.")
        _ladder(ui, draw, 1 if now >= 123.0 else 0)
        return True
    if lesson == "bp-02-what-you-need" and 142.0 <= now < 151.0:
        _head(ui, draw, "The figures from the first lesson are marked example.")
        _example_page(ui, draw)
        return True
    if lesson == "bp-02-what-you-need" and 151.0 <= now < 185.0:
        _secrets(ui, draw, now)
        return True
    if lesson == "bp-02-what-you-need" and 313.0 <= now < 324.0:
        _head(ui, draw, "Name the range before you copy either line onto the page.")
        _gap_sum(ui, draw, now >= 318.0)
        return True
    if lesson == "bp-02-what-you-need" and 332.0 <= now < 348.0:
        _head(ui, draw, "Two daily closes outside the range end the example.")
        _outside(ui, draw, _stage(now, (332.0, 336.0, 340.0, 344.0)))
        return True
    if lesson == "bp-02-what-you-need" and 628.0 <= now < 646.0:
        if now < 636.0:
            _head(ui, draw, "Moneysmart is the public guide for scam warnings.")
        else:
            _head(ui, draw, "Read the notes out loud before you finish.")
        _moneysmart(ui, draw, now >= 636.0)
        return True
    if lesson == "bp-02-what-you-need" and 646.0 <= now < 658.0:
        _head(ui, draw, "If a word has no definition, define it before you go on.")
        _glossary(ui, draw, now >= 652.0)
        return True
    if lesson == "bp-01-introduction" and 440.0 <= now < 463.0:
        _head(ui, draw, "A crossing is not a finished pair." if now < 451.0 else "A pair needs the buy and the later sell.")
        _pair(ui, draw, _stage(now, (440.0, 447.0, 451.0, 453.7)))
        return True
    if lesson == "bp-01-introduction" and 525.7 <= now < 567.2:
        if now < 547.3:
            _head(ui, draw, "The way down matters most." if now >= 540.3 else "Watch what you hold when price leaves and stays out.")
            _holdings(ui, draw, now >= 533.0)
        else:
            _head(ui, draw, "The stop is two daily closes outside the range.")
            _outside(ui, draw, _stage(now, (547.3, 554.0, 561.0)))
        return True
    if lesson == "bp-01-introduction" and 567.2 <= now < 584.0:
        _head(ui, draw, "This course uses two daily closes.")
        _outside(ui, draw, 3)
        return True
    if lesson == "bp-01-introduction" and 669.0 <= now < 676.0:
        _head(ui, draw, "This lesson does not forecast a result.")
        draw.line([(300, 560), (520, 400), (760, 480), (1000, 320), (1240, 420)], fill=ui.WHITE, width=4)
        ui._example_pill(draw, 240, 220)
        _text(ui, draw, "30,331 and 24,930.", (700, 228), 32, ui.WHITE)
        return True
    if lesson == "bp-03-what-is-a-grid-bot" and 731.0 <= now < 776.0:
        _head(ui, draw, "Three finished pairs in this window.")
        if now >= 746.6:
            hot = 2
        elif now >= 741.15:
            hot = 1
        else:
            hot = 0
        _three_pairs(
            ui, draw, _stage(now, (734.79, 741.15, 746.61)), hot,
            above=now >= 757.0, grey=now >= 769.0,
        )
        return True
    if lesson == "bp-01-introduction" and 676.0 <= now < 723.0:
        if now < 687.0:
            _head(ui, draw, "A practice screen uses pretend money.")
            _plates(ui, draw, now >= 682.0)
        else:
            _head(ui, draw, "The course is a sequence of steps.")
            _roadmap(ui, draw, now, lesson)
        return True
    if lesson == "bp-01-introduction" and 754.0 <= now < 768.0:
        _head(ui, draw, "Check: the close is outside, and the next close is still outside.")
        _outside(ui, draw, 2 if now < 761.0 else 3, up=True)
        return True
    if lesson == "bp-01-introduction" and 787.0 <= now < 831.0:
        _head(ui, draw, "Real money waits for a written test on paper.")
        _notebook_lines(ui, draw, _stage(now, (787.0, 790.6, 796.8, 800.5, 806.6, 812.4, 816.8, 821.0, 825.8)))
        return True
    if lesson == "bp-01-introduction" and 871.0 <= now < 888.0:
        _head(ui, draw, "Next: what you are going to need.")
        _bring(ui, draw, now >= 879.0)
        return True
    if lesson == "bp-03-what-is-a-grid-bot" and 66.0 <= now < 79.0:
        _head(ui, draw, "By the end you walk one grid, order by order.")
        _touch(ui, draw, now >= 72.0)
        return True
    if lesson == "bp-03-what-is-a-grid-bot" and 322.0 <= now < 348.0:
        _head(ui, draw, "That public path remained inside the two lines.")
        draw.line([(200, 280), (1100, 280)], fill=ui.CYAN, width=4)
        draw.line([(200, 560), (1100, 560)], fill=ui.WHITE, width=4)
        _text(ui, draw, "30,331", (200, 240), 32, ui.CYAN)
        _text(ui, draw, "24,930", (200, 580), 32, ui.WHITE)
        draw.line([(260, 480), (420, 360), (600, 440), (780, 340), (980, 400)], fill=ui.WHITE, width=4)
        if now >= 338.0:
            for index in range(7):
                y = 560 - index * 46
                draw.line([(1240, y), (1700, y)], fill=ui.CYAN, width=3)
            _text(ui, draw, "Ladder", (1240, 220), 32, ui.WHITE)
        return True
    if lesson == "bp-03-what-is-a-grid-bot" and 136.0 <= now < 171.0:
        _head(ui, draw, "The gap arithmetic is marked example.")
        _spoken_gap(ui, draw, now)
        return True
    if lesson == "bp-03-what-is-a-grid-bot" and 514.0 <= now < 523.0:
        _head(ui, draw, "A bounce is not a result by itself.")
        _bounce(ui, draw, now)
        return True
    if lesson == "bp-03-what-is-a-grid-bot" and 540.0 <= now < 557.7:
        _head(ui, draw, "An API secret key can place trades.")
        _switch_off(ui, draw, now >= 548.36, now)
        return True
    if lesson == "bp-03-what-is-a-grid-bot" and 557.7 <= now < 566.0:
        _head(ui, draw, "A stop is two daily closes outside the range.")
        # The two closes arrive as the sentence names them.
        stage = 1 if now < 560.5 else 2 if now < 562.8 else 3
        _outside(ui, draw, stage)
        return True
    if lesson == "bp-03-what-is-a-grid-bot" and 566.0 <= now < 601.0:
        _head(ui, draw, "This example ended past the upper line.")
        _past_top(ui, draw, _stage(now, (566.0, 571.0, 575.5, 585.0)), now)
        return True
    if lesson == "bp-03-what-is-a-grid-bot" and 676.0 <= now < 702.0:
        _head(ui, draw, "Gap times coin size is the gross on that one pair.")
        _gross(ui, draw, now)
        return True
    if lesson == "bp-03-what-is-a-grid-bot" and 788.0 <= now < 802.0:
        _head(ui, draw, "Check: six gaps sit between seven levels.")
        _touches(ui, draw, 7)
        return True
    if lesson == "bp-03-what-is-a-grid-bot" and 802.0 <= now < 821.0:
        _head(ui, draw, "On paper, draw the top and the bottom.")
        _three_each(ui, draw, _stage(now, (802.0, 808.0, 814.0)))
        return True
    if lesson == "bp-03-what-is-a-grid-bot" and 821.0 <= now < 831.0:
        _head(ui, draw, "Do not send an order from this lesson.")
        _no_order(ui, draw, now >= 826.0)
        return True
    return False


def _risk(ui, draw, now: float, start: float, kind: str) -> None:
    if kind == "education":
        _head(ui, draw, "This lesson is education only.")
    else:
        _head(ui, draw, "Money you put in can be lost.")
    if kind == "education":
        draw.line([(280, 300), (1640, 300)], fill=ui.CYAN, width=4)
        draw.line([(280, 560), (1640, 560)], fill=ui.WHITE, width=4)
        _text(ui, draw, "General information.", (360, 360), 48, ui.WHITE)
        if now - start >= 5.5:
            _text(ui, draw, "Not personal advice.", (360, 460), 48, ui.WHITE)
    else:
        draw.ellipse([760, 280, 1160, 520], outline=ui.CYAN, width=6)
        _text(ui, draw, "Coin", (880, 360), 48, ui.WHITE)
        draw.line([(960, 540), (960, 680)], fill=ui.CYAN, width=8)
        draw.polygon([(920, 650), (1000, 650), (960, 710)], outline=ui.CYAN)
        _text(ui, draw, "It can fall to nothing.", (620, 720), 36, ui.WHITE)


def _one_close(ui, draw) -> None:
    draw.line([(240, 560), (1500, 560)], fill=ui.CYAN, width=4)
    for x, label in ((420, "Day 1"), (780, "Day 2"), (1140, "Day 3")):
        draw.line([(x, 540), (x, 580)], fill=ui.CYAN, width=3)
        _text(ui, draw, label, (x - 40, 600), 28, ui.WHITE)
    draw.ellipse([760, 400, 820, 460], fill=ui.WHITE)
    draw.line([(790, 460), (790, 560)], fill=ui.WHITE, width=3)
    _text(ui, draw, "Close", (840, 400), 40, ui.CYAN)
    _text(ui, draw, "The last price of that day.", (240, 280), 36, ui.WHITE)
    ui._example_pill(draw, 240, 680)


def _seven(ui, draw, now: float) -> None:
    items = ("Notebook", "Three words", "The pair", "Practice screen", "Example mark", "The stop", "Secrets off the page")
    shown = 4 if now < 76.0 else 7
    y = 270
    for item in items[:shown]:
        draw.rounded_rectangle([200, y, 900, y + 52], 8, outline=ui.CYAN, width=3)
        _text(ui, draw, item, (220, y + 8), 32, ui.WHITE)
        y += 60


def _example_page(ui, draw) -> None:
    ui._example_pill(draw, 240, 300)
    _text(ui, draw, "A past price, used for practice.", (240, 400), 40, ui.WHITE)
    _text(ui, draw, "Not an order.", (240, 480), 40, ui.WHITE)


def _secrets(ui, draw, now: float) -> None:
    if now < 157.2:
        _head(ui, draw, "A wallet is where the crypto is held.")
        draw.rounded_rectangle([500, 300, 1300, 620], 20, outline=ui.CYAN, width=6)
        _text(ui, draw, "Wallet", (780, 420), 48, ui.WHITE)
    elif now < 169.1:
        _head(ui, draw, "A private key can move your crypto.")
        draw.rounded_rectangle([500, 300, 1300, 620], 20, outline=ui.CYAN, width=6)
        draw.arc([760, 220, 1040, 460], 200, 340, fill=ui.CYAN, width=8)
        _text(ui, draw, "Private key", (720, 460), 48, ui.WHITE)
    elif now < 180.2:
        _head(ui, draw, "Never type a secret onto this page.")
        draw.rounded_rectangle([360, 300, 1560, 640], 16, outline=ui.CYAN, width=4)
        _text(ui, draw, "This page stays blank.", (520, 420), 48, ui.WHITE)
    else:
        _head(ui, draw, "A form that asks for a secret is not this lesson.")
        draw.rounded_rectangle([360, 300, 1560, 640], 16, outline=ui.CYAN, width=4)
        draw.line([(500, 360), (1400, 580)], fill=ui.CYAN, width=8)
        draw.line([(1400, 360), (500, 580)], fill=ui.CYAN, width=8)
        _text(ui, draw, "Close that form.", (680, 660), 40, ui.WHITE)


def _gap_sum(ui, draw, divided: bool) -> None:
    ui._example_pill(draw, 240, 280)
    _text(ui, draw, "30,331 - 24,930 = 5,401", (240, 380), 48, ui.WHITE)
    if divided:
        _text(ui, draw, "5,401 divided by 6 is about 900", (240, 480), 40, ui.CYAN)


def _outside(ui, draw, stage: int, up: bool = False) -> None:
    """Top line is 30,331. Bottom line is 24,930. The path does not cross a label."""
    if up:
        draw.line([(240, 420), (1460, 420)], fill=ui.CYAN, width=4)
        draw.line([(240, 600), (1460, 600)], fill=ui.WHITE, width=4)
        _text(ui, draw, "Top of the range  30,331", (240, 368), 32, ui.CYAN)
        _text(ui, draw, "Bottom of the range  24,930", (240, 620), 32, ui.WHITE)
        if stage >= 1:
            # From below the bottom line, through it, and through the top line.
            draw.line([(1000, 720), (1180, 300)], fill=ui.WHITE, width=4)
            draw.ellipse([1220, 260, 1280, 320], outline=ui.WHITE, width=4)
            _text(ui, draw, "Close 1", (1300, 268), 32, ui.WHITE)
        if stage >= 2:
            draw.ellipse([1500, 240, 1560, 300], outline=ui.CYAN, width=4)
            _text(ui, draw, "Close 2", (1580, 248), 32, ui.CYAN)
        ui._example_pill(draw, 160, 250)
        return
    draw.line([(240, 300), (1500, 300)], fill=ui.CYAN, width=4)
    draw.line([(240, 480), (1500, 480)], fill=ui.WHITE, width=4)
    _text(ui, draw, "Top of the range  30,331", (240, 248), 32, ui.CYAN)
    _text(ui, draw, "Bottom of the range  24,930", (240, 500), 32, ui.WHITE)
    if False:
        pass
    else:
        if stage >= 1:
            draw.line([(860, 360), (1040, 560)], fill=ui.WHITE, width=4)
            draw.ellipse([1080, 560, 1140, 620], outline=ui.WHITE, width=4)
            _text(ui, draw, "Close 1", (1160, 570), 32, ui.WHITE)
        if stage >= 2:
            draw.ellipse([1280, 560, 1340, 620], outline=ui.CYAN, width=4)
            _text(ui, draw, "Close 2", (1360, 570), 32, ui.CYAN)
    if stage >= 3:
        # The arrow ends at y=500. "Stop" sits 40px below that tip.
        draw.polygon([(1500, 300), (1500, 460), (1640, 380)], outline=ui.CYAN)
        _text(ui, draw, "Stop", (1500, 540), 32, ui.CYAN)
    ui._example_pill(draw, 160, 660)


def _venue(ui, draw, now: float) -> None:
    if now < 358.2:
        _head(ui, draw, "A deposit is money sent into the account.")
        draw.rounded_rectangle([980, 320, 1500, 560], 16, outline=ui.CYAN, width=4)
        _text(ui, draw, "Account", (1120, 400), 40, ui.WHITE)
        draw.line([(360, 440), (560, 440)], fill=ui.CYAN, width=8)
        draw.line([(760, 440), (960, 440)], fill=ui.CYAN, width=8)
        draw.polygon([(900, 400), (900, 480), (980, 440)], outline=ui.CYAN)
        _text(ui, draw, "Dollars", (360, 500), 36, ui.WHITE)
        if now >= 354.0:
            draw.ellipse([580, 370, 740, 530], outline=ui.WHITE, width=6)
            _text(ui, draw, "In", (630, 420), 36, ui.WHITE)
    elif now < 373.5:
        _head(ui, draw, "The exchange runs the identity check.")
        draw.rounded_rectangle([560, 280, 1360, 640], 16, outline=ui.CYAN, width=4)
        draw.ellipse([640, 340, 820, 520], outline=ui.CYAN, width=4)
        _text(ui, draw, "Identity", (900, 380), 48, ui.WHITE)
        # Two ruled lines on the card, clear of the portrait.
        draw.line([(640, 560), (1240, 560)], fill=ui.CYAN, width=3)
        draw.line([(640, 600), (1240, 600)], fill=ui.WHITE, width=3)
        if now >= 364.0:
            draw.ellipse([1180, 340, 1340, 500], outline=ui.CYAN, width=4)
            draw.line([(1210, 430), (1250, 470)], fill=ui.CYAN, width=6)
            draw.line([(1250, 470), (1310, 380)], fill=ui.CYAN, width=6)
        if now >= 369.6:
            _text(ui, draw, "No balance on this page.", (560, 660), 36, ui.WHITE)
    elif now < 398.2:
        _head(ui, draw, "AUSTRAC keeps a public register.")
        draw.rounded_rectangle([400, 300, 1520, 660], 12, outline=ui.CYAN, width=4)
        _text(ui, draw, "Public register", (560, 360), 48, ui.WHITE)
        draw.line([(480, 500), (1080, 500)], fill=ui.CYAN, width=3)
        draw.line([(480, 580), (1080, 580)], fill=ui.WHITE, width=3)
        if now >= 380.0:
            draw.ellipse([1180, 340, 1420, 580], outline=ui.WHITE, width=6)
            draw.line([(1380, 540), (1500, 660)], fill=ui.WHITE, width=6)
            _text(ui, draw, "Search", (480, 460), 36, ui.WHITE)
        if now >= 390.0:
            _text(ui, draw, "Listed", (480, 500), 40, ui.CYAN)
            draw.line([(700, 360), (1100, 600)], fill=ui.CYAN, width=8)
            draw.line([(1100, 360), (700, 600)], fill=ui.CYAN, width=8)
            _text(ui, draw, "Not protected.", (200, 560), 36, ui.WHITE)
        if now >= 394.0:
            _text(ui, draw, "Registration is not protection.", (200, 660), 32, ui.CYAN)
        elif now >= 385.0:
            _text(ui, draw, "Search it before you sign up.", (200, 660), 32, ui.WHITE)
    elif now < 421.0:
        _head(ui, draw, "Check ASIC for the current position." if now >= 414.3 else "ASIC is the financial services regulator.")
        draw.rounded_rectangle([400, 300, 1520, 660], 12, outline=ui.CYAN, width=4)
        _text(ui, draw, "ASIC", (560, 380), 56, ui.WHITE)
        draw.polygon([(200, 520), (280, 360), (360, 520)], outline=ui.CYAN)
        for col in (230, 270, 310):
            draw.line([(col, 430), (col, 520)], fill=ui.CYAN, width=4)
        if now >= 406.0:
            draw.rounded_rectangle([1100, 340, 1480, 560], 12, outline=ui.WHITE, width=4)
            _text(ui, draw, "Holds crypto.", (1120, 420), 32, ui.WHITE)
        if now >= 414.3:
            _text(ui, draw, "Check the current position.", (480, 560), 36, ui.CYAN)
    elif now < 428.3:
        _head(ui, draw, "A second code sits beside the password.")
        draw.rounded_rectangle([480, 320, 1440, 640], 16, outline=ui.CYAN, width=4)
        _text(ui, draw, "Password", (600, 360), 40, ui.WHITE)
        _text(ui, draw, "Second code", (980, 360), 40, ui.CYAN)
        for index in range(6):
            x = 620 + (index % 3) * 70
            y = 460 + (index // 3) * 70
            draw.ellipse([x, y, x + 40, y + 40], outline=ui.CYAN, width=4)
    else:
        _head(ui, draw, "Then look for a practice screen.")
        draw.rounded_rectangle([480, 300, 1440, 660], 16, outline=ui.CYAN, width=6)
        _text(ui, draw, "Practice screen", (560, 340), 40, ui.WHITE)
        draw.line([(560, 560), (680, 480), (820, 520), (960, 440), (1100, 500), (1240, 420)], fill=ui.CYAN, width=4)
        _text(ui, draw, "Pretend money.", (560, 600), 36, ui.WHITE)


def _moneysmart(ui, draw, later: bool) -> None:
    draw.rounded_rectangle([360, 280, 1560, 640], 16, outline=ui.CYAN, width=4)
    # Ruled lines of the note, clear of the border and of the words.
    draw.line([(520, 560), (1400, 560)], fill=ui.CYAN, width=3)
    draw.line([(520, 600), (1400, 600)], fill=ui.WHITE, width=3)
    if later:
        _text(ui, draw, "Name the pair.", (520, 340), 40, ui.WHITE)
        _text(ui, draw, "Name the range.", (520, 420), 40, ui.WHITE)
        _text(ui, draw, "Name the gaps and the stop.", (520, 500), 40, ui.CYAN)
        return
    _text(ui, draw, "Moneysmart", (560, 360), 56, ui.WHITE)
    _text(ui, draw, "Scam warnings.", (560, 460), 40, ui.CYAN)


def _glossary(ui, draw, more: bool) -> None:
    rows = (("Range", "The top line and the bottom line."), ("Close", "The last price of the day."))
    if more:
        rows = rows + (("Gap", "The space between two lines."), ("Stop", "What you do if price leaves."))
    y = 280
    for name, meaning in rows:
        _text(ui, draw, name, (200, y), 36, ui.CYAN)
        _text(ui, draw, meaning, (480, y), 32, ui.WHITE)
        draw.line([(200, y + 48), (1500, y + 48)], fill=ui.CYAN, width=3)
        y += 90


def _pair(ui, draw, stage: int) -> None:
    draw.line([(240, 420), (1200, 420)], fill=ui.CYAN, width=4)
    if stage >= 1:
        draw.line([(500, 300), (700, 540)], fill=ui.WHITE, width=4)
        _text(ui, draw, "A crossing.", (760, 300), 40, ui.WHITE)
    if stage >= 2:
        _text(ui, draw, "Not a finished pair.", (760, 380), 36, ui.CYAN)
    if stage >= 3:
        draw.line([(240, 600), (900, 600)], fill=ui.WHITE, width=3)
        draw.ellipse([300, 572, 360, 632], fill=ui.WHITE)
        _text(ui, draw, "Buy", (380, 510), 32, ui.WHITE)
        draw.line([(400, 632), (700, 700)], fill=ui.CYAN, width=4)
        _text(ui, draw, "Coin still held.", (720, 660), 32, ui.CYAN)
    if stage >= 4:
        draw.line([(240, 430), (900, 430)], fill=ui.CYAN, width=3)
        draw.ellipse([300, 402, 360, 462], outline=ui.CYAN, width=4)
        _text(ui, draw, "Later sell", (380, 470), 32, ui.CYAN)


def _holdings(ui, draw, below: bool) -> None:
    draw.line([(240, 320), (1500, 320)], fill=ui.CYAN, width=4)
    draw.line([(240, 520), (1500, 520)], fill=ui.WHITE, width=4)
    _text(ui, draw, "Above the range: cash.", (240, 360), 40, ui.WHITE)
    if below:
        _text(ui, draw, "Below the range: coin.", (240, 560), 40, ui.CYAN)


def _plates(ui, draw, wheels: bool) -> None:
    draw.rounded_rectangle([240, 280, 1100, 680], 16, outline=ui.CYAN, width=6)
    _text(ui, draw, "Practice screen", (320, 360), 40, ui.WHITE)
    _text(ui, draw, "Pretend money", (320, 460), 48, ui.CYAN)
    if wheels:
        draw.rounded_rectangle([1200, 360, 1700, 560], 12, outline=ui.CYAN, width=4)
        _text(ui, draw, "Learner", (1280, 400), 40, ui.WHITE)
        _text(ui, draw, "plates", (1280, 460), 40, ui.WHITE)


def _notebook_lines(ui, draw, stage: int) -> None:
    """The page fills with the line being spoken. No disc."""
    draw.polygon([(280, 240), (860, 240), (900, 290), (900, 700), (280, 700)], outline=ui.CYAN)
    points = [(360, 620), (460, 520), (560, 560), (660, 440), (760, 480)]
    shown = points[: max(2, min(stage + 1, len(points)))]
    if len(shown) >= 2:
        draw.line(shown, fill=ui.WHITE, width=6)
    if stage >= 9:
        # A new stroke inside the page, above the path, so the last sentence registers.
        draw.line([(320, 320), (860, 320)], fill=ui.CYAN, width=8)
    lines = (
        "Lesson 7, paper practice first.",
        "The written graduation rule.",
        "Draw the idea on the page.",
        "A later screen copies the page.",
        "No seed phrase on this page.",
        "No private key on this page.",
        "An API secret can place trades.",
        "It can move money out.",
    )
    y = 236
    for line in lines[: max(1, min(stage, len(lines)))]:
        _text(ui, draw, line, (980, y), 28, ui.WHITE)
        draw.line([(980, y + 36), (1680, y + 36)], fill=ui.CYAN, width=6)
        y += 50


def _bring(ui, draw, more: bool) -> None:
    """A page with a line under each thing to bring."""
    draw.rounded_rectangle([220, 240, 1000, 680], 16, outline=ui.CYAN, width=4)
    _text(ui, draw, "What you need", (260, 270), 48, ui.WHITE)
    # The lines to fill sit beside the page, clear of the words.
    draw.line([(1100, 360), (1700, 360)], fill=ui.CYAN, width=3)
    draw.line([(1100, 460), (1700, 460)], fill=ui.CYAN, width=3)
    draw.line([(1100, 560), (1700, 560)], fill=ui.WHITE, width=3)
    if more:
        _text(ui, draw, "Bring the range.", (280, 360), 36, ui.CYAN)
        _text(ui, draw, "Bring the gaps.", (280, 450), 36, ui.CYAN)
        _text(ui, draw, "Bring the stop rule.", (280, 540), 36, ui.CYAN)


def _three_pairs(ui, draw, stage: int, hot: int = 0, above: bool = False, grey: bool = False) -> None:
    """Three buy-sell pairs. The pair being spoken gets a labelled line."""
    for index in range(7):
        y = 520 - index * 36
        draw.line([(240, y), (900, y)], fill=ui.CYAN, width=3)
    pairs = ((520, "26,730", "27,630"), (400, "25,830", "26,730"), (640, "26,730", "27,630"))
    shown = max(1, stage)
    for index, (x, buy, sell) in enumerate(pairs[:shown]):
        yb, ys = 460 - index * 36, 424 - index * 36
        draw.ellipse([x - 16, yb - 16, x + 16, yb + 16], fill=ui.WHITE)
        draw.ellipse([x + 80, ys - 16, x + 112, ys + 16], fill=ui.CYAN)
        draw.line([(x + 16, yb), (x + 80, ys)], fill=ui.WHITE, width=4)
        _text(ui, draw, buy, (1040, 300 + index * 44), 28, ui.WHITE)
        _text(ui, draw, sell, (1280, 300 + index * 44), 28, ui.CYAN)
        if index == hot:
            draw.line([(x - 40, yb + 28), (x + 180, yb + 28)], fill=ui.CYAN, width=6)
            _text(ui, draw, f"Pair {index + 1}   {buy} to {sell}", (240, 560), 32, ui.CYAN)
    if above:
        draw.rectangle([240, 268, 900, 360], outline=ui.WHITE, width=4)
    if grey:
        draw.rectangle([1500, 280, 1840, 640], fill=(28, 40, 52))
    ui._example_pill(draw, 1560, 200)


def _touch(ui, draw, later: bool) -> None:
    draw.line([(240, 460), (1500, 460)], fill=ui.CYAN, width=4)
    draw.ellipse([700, 430, 760, 490], outline=ui.WHITE, width=4)
    _text(ui, draw, "A touch.", (800, 360), 40, ui.WHITE)
    if later:
        _text(ui, draw, "A touch is not a result.", (240, 560), 40, ui.CYAN)


def _spoken_gap(ui, draw, now: float) -> None:
    ui._example_pill(draw, 240, 270)
    y = 360
    lines = ["30,331"]
    if now >= 142.0:
        lines.append("24,930")
    if now >= 145.0:
        lines.append("30,331  -  24,930  =  5,401")
    if now >= 149.7:
        lines.append("5,401 divided by 6")
    if now >= 151.0:
        lines.append("about 900")
    if now >= 142.0:
        lines.append("Thirty-one minus twenty-four thousand")
    if now >= 157.0:
        lines.append("Six gaps, not seven lines.")
    if now >= 162.3:
        lines.append("Middle  27,630")
    for line in lines[-4:]:
        _text(ui, draw, line, (240, y), 44, ui.WHITE)
        y += 64


def _bounce(ui, draw, now: float = 0) -> None:
    draw.line([(240, 300), (1500, 300)], fill=ui.CYAN, width=4)
    draw.line([(240, 560), (1500, 560)], fill=ui.CYAN, width=4)
    draw.line([(300, 480), (600, 360), (900, 500), (1200, 380)], fill=ui.WHITE, width=4)
    _text(ui, draw, "A bounce is not a result.", (300, 620), 40, ui.WHITE)
    if now >= 519.0:
        _text(ui, draw, "We do not make that forecast.", (860, 240), 32, ui.CYAN)


def _switch_off(ui, draw, off: bool, now: float = 0) -> None:
    draw.rounded_rectangle([560, 360, 1360, 520], 40, outline=ui.CYAN, width=6)
    knob = 620 if off else 1100
    draw.ellipse([knob, 390, knob + 100, 490], outline=ui.WHITE, width=6)
    _text(ui, draw, "Withdrawal", (700, 280), 48, ui.WHITE)
    _text(ui, draw, "Off" if off else "The key can place trades.", (700, 560), 40, ui.CYAN)
    if now >= 544.0:
        _text(ui, draw, "Keep withdrawal permissions off.", (360, 640), 32, ui.WHITE)
    if now >= 552.0:
        _text(ui, draw, "That switch can send money out.", (360, 600), 32, ui.CYAN)
    if now >= 555.2:
        _text(ui, draw, "This lesson sends nothing.", (980, 640), 32, ui.WHITE)
    # Two rules under the control, clear of the caption band.
    draw.line([(400, 690), (1200, 690)], fill=ui.CYAN, width=3)
    draw.line([(400, 720), (1200, 720)], fill=ui.WHITE, width=3)


def _past_top(ui, draw, stage: int, now: float = 0) -> None:
    draw.line([(240, 420), (1500, 420)], fill=ui.CYAN, width=4)
    _text(ui, draw, "Top of the range  30,331", (240, 360), 32, ui.CYAN)
    if stage >= 2:
        draw.ellipse([900, 280, 970, 350], outline=ui.WHITE, width=4)
        _text(ui, draw, "Close  33,086", (1000, 280), 40, ui.WHITE)
    if now >= 575.5:
        draw.ellipse([1280, 250, 1350, 320], outline=ui.CYAN, width=4)
        _text(ui, draw, "Close 2", (1370, 260), 32, ui.CYAN)
    if now >= 586.0:
        _text(ui, draw, "Stop confirmed.", (240, 560), 36, ui.WHITE)
    ui._example_pill(draw, 1500, 200)


def _gross(ui, draw, now: float) -> None:
    ui._example_pill(draw, 240, 280)
    _text(ui, draw, "27,630 - 26,730 = 900", (240, 380), 48, ui.WHITE)
    if now >= 684.0:
        _text(ui, draw, "900 × 0.01 = 9", (240, 480), 48, ui.CYAN)
    if now >= 690.0:
        draw.line([(240, 560), (900, 560)], fill=ui.CYAN, width=6)
        _text(ui, draw, "0.01 coin", (940, 540), 36, ui.WHITE)
    if now >= 696.0:
        draw.ellipse([240, 600, 300, 660], outline=ui.CYAN, width=4)
        _text(ui, draw, "Held", (320, 610), 36, ui.CYAN)


def _touches(ui, draw, count: int) -> None:
    """Seven levels and the six gaps between them. Lines arrive and stay."""
    top, bottom = 280, 640
    count = max(2, min(7, count))
    for index in range(count):
        y = int(bottom - (bottom - top) * index / 6)
        draw.line([(280, y), (1100, y)], fill=ui.CYAN, width=4)
        if index:
            prev = int(bottom - (bottom - top) * (index - 1) / 6)
            _text(ui, draw, str(index), (1140, (y + prev) // 2 - 16), 32, ui.WHITE)
    _text(ui, draw, "30,331", (280, 240), 32, ui.CYAN)
    _text(ui, draw, "24,930", (280, 660), 32, ui.WHITE)


def _three_each(ui, draw, stage: int) -> None:
    draw.line([(240, 460), (900, 460)], fill=ui.WHITE, width=4)
    _text(ui, draw, "Middle  27,630", (960, 430), 32, ui.WHITE)
    if stage >= 1:
        for index, price in enumerate(("26,730", "25,830", "24,930")):
            y = 500 + index * 50
            draw.line([(240, y), (700, y)], fill=ui.CYAN, width=3)
            _text(ui, draw, "Buy  " + price, (740, y - 16), 28, ui.CYAN)
    if stage >= 2:
        for index, price in enumerate(("28,531", "29,431", "30,331")):
            y = 400 - index * 50
            draw.line([(240, y), (700, y)], fill=ui.CYAN, width=3)
            _text(ui, draw, "Sell  " + price, (740, y - 16), 28, ui.WHITE)
    if stage >= 3:
        _text(ui, draw, "One stop sentence.", (240, 680), 32, ui.CYAN)
    ui._example_pill(draw, 1400, 280)


def _no_order(ui, draw, example: bool) -> None:
    draw.rounded_rectangle([480, 300, 1440, 620], 16, outline=ui.CYAN, width=4)
    draw.line([(560, 360), (1360, 560)], fill=ui.CYAN, width=8)
    draw.line([(1360, 360), (560, 560)], fill=ui.CYAN, width=8)
    _text(ui, draw, "No order is sent.", (620, 640), 40, ui.WHITE)
    if example:
        ui._example_pill(draw, 240, 300)
        _text(ui, draw, "Write it on the page.", (240, 380), 32, ui.CYAN)


WINDOWS = (
    ("bp-01-introduction", 0, 6, "roadmap", "Lesson one is the introduction."),
    ("bp-01-introduction", 6, 17, "warn", "This lesson is education only."),
    ("bp-01-introduction", 17, 32, "warn", "Money you put in can be lost."),
    ("bp-01-introduction", 32, 35, "paper", "No order is sent from this lesson."),
    ("bp-01-introduction", 35, 46, "ladder", "A grid bot places waiting orders for you."),
    ("bp-01-introduction", 46, 55, "notebook", "Plan, test, and check under written rules."),
    ("bp-01-introduction", 55, 58, "roadmap", "This lesson is education under written rules."),
    ("bp-01-introduction", 69, 82, "idle", "A one-way run leaves the grid with nothing to do."),
    ("bp-01-introduction", 94, 101, "warn", "Figures marked EXAMPLE are for teaching only."),
    ("bp-01-introduction", 101, 108, "balance", "Crypto is a digital asset."),
    ("bp-01-introduction", 108, 118, "shop", "An exchange swaps dollars and crypto."),
    ("bp-01-introduction", 118, 131, "balance", "Cash is currency you can use."),
    ("bp-01-introduction", 131, 134, "balance", "Coin is the crypto itself."),
    ("bp-01-introduction", 134, 146, "chip", "An order is an instruction to buy or sell."),
    ("bp-01-introduction", 146, 153, "balance", "A spot account means the coin is yours."),
    ("bp-01-introduction", 153, 162, "engine", "A bot places and refills the orders."),
    ("bp-01-introduction", 175, 184, "balance", "The sells need coin already in the account."),
    ("bp-01-introduction", 184, 195, "chip", "A limit order waits at a price you choose."),
    ("bp-01-introduction", 195, 202, "chip", "A fill is the trade at the line."),
    ("bp-01-introduction", 202, 218, "ladder", "The ladder is the picture of waiting."),
    ("bp-01-introduction", 218, 226, "stop", "Name three parts: range, levels, and stop."),
    ("bp-01-introduction", 264, 268, "chip", "The levels are the prices where orders wait."),
    ("bp-01-introduction", 268, 280, "balance", "Buys sit under the price you see now."),
    ("bp-01-introduction", 280, 285, "ladder", "You choose the range, the gaps, and the money."),
    ("bp-01-introduction", 285, 295, "chip", "After a fill, the bot places the opposite order."),
    ("bp-01-introduction", 306, 326, "fee", "A market stall buys a little cheaper and sells a little dearer."),
    ("bp-01-introduction", 326, 346, "balance", "One buy and the later sell of that coin is one pair."),
    ("bp-01-introduction", 346, 355, "fee", "A fee is what the exchange charges on a fill."),
    ("bp-01-introduction", 427, 440, "icon", "Worked check: the window, the low, and the high."),
    ("bp-01-introduction", 440, 451, "balance", "A crossing is not a finished pair."),
    ("bp-01-introduction", 451, 463, "balance", "A pair needs the buy and the later sell."),
    ("bp-01-introduction", 463, 469, "balance", "You can buy a fraction of a coin."),
    ("bp-01-introduction", 469, 475, "balance", "The gap times the coin size is the gross difference."),
    ("bp-01-introduction", 515, 520, "balance", "If price leaves through the bottom, the pair never finishes."),
    ("bp-01-introduction", 520, 526, "warn", "Past prices on this page are not a forecast."),
    ("bp-01-introduction", 540, 547, "balance", "The way down matters most."),
    ("bp-01-introduction", 547, 567, "stop", "The stop is two daily closes outside the range."),
    ("bp-01-introduction", 567, 578, "roadmap", "This course uses two daily closes."),
    ("bp-01-introduction", 578, 584, "icon", "This is a teaching rule, not a recommendation."),
    ("bp-01-introduction", 584, 592, "icon", "On this path the close finished above the top."),
    ("bp-01-introduction", 602, 612, "stop", "The loss can keep growing until the stop acts."),
    ("bp-01-introduction", 659, 669, "engine", "The bot does not predict the price."),
    ("bp-01-introduction", 669, 676, "warn", "This lesson does not forecast a result."),
    ("bp-01-introduction", 676, 687, "notebook", "A practice screen uses pretend money."),
    ("bp-01-introduction", 687, 704, "roadmap", "The course is a sequence of steps."),
    ("bp-01-introduction", 704, 719, "paper", "Later steps are a paper test, checks, and written rules."),
    ("bp-01-introduction", 719, 723, "paper", "Next you write a checklist on paper."),
    ("bp-01-introduction", 723, 737, "chip", "Keep one sentence: a grid waits inside a bounce."),
    ("bp-01-introduction", 737, 745, "balance", "Check: why does a grid start with some coin?"),
    ("bp-01-introduction", 754, 768, "ladder", "Check: the close is outside, and the next close is still outside."),
    ("bp-01-introduction", 768, 780, "paper", "Your turn, on paper."),
    ("bp-01-introduction", 780, 787, "notebook", "Pause and write the answer before you go on."),
    ("bp-01-introduction", 787, 805, "paper", "Real money waits for a written test on paper."),
    ("bp-01-introduction", 805, 816, "lock", "Bring a notebook, and leave every secret off it."),
    ("bp-01-introduction", 816, 828, "lock", "An API secret key can place trades."),
    ("bp-01-introduction", 828, 831, "lock", "Nobody from this course will ask for a secret."),
    ("bp-01-introduction", 831, 837, "balance", "The next lesson names the pair."),
    ("bp-01-introduction", 862, 871, "stop", "Two closes outside the range end the idea."),
    ("bp-01-introduction", 871, 888, "roadmap", "Next: what you are going to need."),
    ("bp-02-what-you-need", 7, 17, "warn", "This lesson is education only."),
    ("bp-02-what-you-need", 17, 26, "warn", "Money you put in can be lost."),
    ("bp-02-what-you-need", 26, 34, "icon", "A daily close is the last price of that day."),
    ("bp-02-what-you-need", 34, 37, "paper", "No order is sent from this lesson."),
    ("bp-02-what-you-need", 37, 48, "balance", "Crypto is a digital coin, such as bitcoin."),
    ("bp-02-what-you-need", 48, 57, "stop", "A stop is the rule if price leaves the range."),
    ("bp-02-what-you-need", 57, 70, "paper", "By the end you fill in seven items on paper."),
    ("bp-02-what-you-need", 70, 83, "ladder", "Seven items, each with a reason."),
    ("bp-02-what-you-need", 83, 89, "notebook", "The notebook is the plan you can check later."),
    ("bp-02-what-you-need", 89, 98, "balance", "The pair says which coin is bought, and which currency pays."),
    ("bp-02-what-you-need", 98, 103, "stop", "The stop sentence says what you will do."),
    ("bp-02-what-you-need", 103, 109, "balance", "The pair in this course is bitcoin in US dollars."),
    ("bp-02-what-you-need", 109, 116, "icon", "That public series is not your account."),
    ("bp-02-what-you-need", 116, 122, "icon", "Three words, before any number."),
    ("bp-02-what-you-need", 122, 133, "chip", "An order can wait for a price."),
    ("bp-02-what-you-need", 133, 142, "stop", "A stop is two daily closes outside the range."),
    ("bp-02-what-you-need", 142, 151, "roadmap", "The figures from the first lesson are marked example."),
    ("bp-02-what-you-need", 157, 169, "lock", "A private key can move your crypto."),
    ("bp-02-what-you-need", 169, 180, "lock", "Never type a secret onto this page."),
    ("bp-02-what-you-need", 180, 185, "lock", "A form that asks for a secret is not this lesson."),
    ("bp-02-what-you-need", 194, 200, "ladder", "Every close in the window stayed inside the range."),
    ("bp-02-what-you-need", 200, 208, "stop", "Worked check: pair, range, gaps, stop, and example."),
    ("bp-02-what-you-need", 208, 218, "stop", "The stop has to be a sentence."),
    ("bp-02-what-you-need", 218, 227, "notebook", "A notebook is what you can hold."),
    ("bp-02-what-you-need", 227, 235, "notebook", "Open the notebook before any screen."),
    ("bp-02-what-you-need", 235, 247, "notebook", "Write today's date, then the word example."),
    ("bp-02-what-you-need", 247, 252, "balance", "Write the pair first."),
    ("bp-02-what-you-need", 273, 287, "journal", "Keep US dollars and Australian dollars in different columns."),
    ("bp-02-what-you-need", 287, 292, "fee", "Do not mix a dollar price and an Australian fee on one row."),
    ("bp-02-what-you-need", 313, 324, "ladder", "Name the range before you copy either line onto the page."),
    ("bp-02-what-you-need", 324, 328, "stop", "The stop sentence has to say what you will do."),
    ("bp-02-what-you-need", 332, 340, "stop", "Two daily closes outside the range end the example."),
    ("bp-02-what-you-need", 340, 348, "stop", "Then you stop the bot and cancel the waiting orders."),
    ("bp-02-what-you-need", 348, 358, "shop", "A deposit is money sent into the account."),
    ("bp-02-what-you-need", 358, 370, "shop", "The exchange runs the identity check."),
    ("bp-02-what-you-need", 370, 374, "shop", "This course names no exchange and shows no balance."),
    ("bp-02-what-you-need", 374, 390, "shop", "AUSTRAC keeps a public register."),
    ("bp-02-what-you-need", 390, 398, "shop", "Listed means the business is on the register."),
    ("bp-02-what-you-need", 414, 421, "shop", "Check ASIC for the current position."),
    ("bp-02-what-you-need", 421, 428, "lock", "A second code sits beside the password."),
    ("bp-02-what-you-need", 428, 436, "notebook", "Then look for a practice screen."),
    ("bp-02-what-you-need", 436, 447, "chip", "A fill is the waiting order actually trading."),
    ("bp-02-what-you-need", 473, 478, "icon", "Add the two sides."),
    ("bp-02-what-you-need", 478, 487, "fee", "This fee row is Australian dollars."),
    ("bp-02-what-you-need", 487, 500, "fee", "If the gap is smaller than the fee, the pair costs more than it returns."),
    ("bp-02-what-you-need", 516, 531, "balance", "A stablecoin is built to stay near one US dollar."),
    ("bp-02-what-you-need", 531, 541, "journal", "A journal is a dated record of every trade."),
    ("bp-02-what-you-need", 541, 545, "journal", "The review note is a record of what happened."),
    ("bp-02-what-you-need", 555, 572, "fee", "For every transaction, write the date, the amount, and the fee."),
    ("bp-02-what-you-need", 572, 588, "journal", "The columns are the plan, then what happened."),
    ("bp-02-what-you-need", 588, 604, "journal", "The Australian dollar column is for tax records."),
    ("bp-02-what-you-need", 604, 614, "journal", "Leave two columns blank for now."),
    ("bp-02-what-you-need", 614, 628, "lock", "This course never asks you for a secret."),
    ("bp-02-what-you-need", 628, 636, "icon", "Moneysmart is the public guide for scam warnings."),
    ("bp-02-what-you-need", 636, 646, "stop", "Read the notes out loud before you finish."),
    ("bp-02-what-you-need", 646, 658, "lock", "If a word has no definition, define it before you go on."),
    ("bp-02-what-you-need", 658, 665, "notebook", "Write example on the notebook."),
    ("bp-02-what-you-need", 665, 673, "icon", "Recap: seven items, each with a written fact."),
    ("bp-02-what-you-need", 673, 690, "chip", "Next: how a grid bot works, order by order."),
    ("bp-03-what-is-a-grid-bot", 8, 18, "warn", "This lesson is education only."),
    ("bp-03-what-is-a-grid-bot", 18, 26, "warn", "Money you put in can be lost."),
    ("bp-03-what-is-a-grid-bot", 49, 60, "chip", "A limit order waits at a price you choose."),
    ("bp-03-what-is-a-grid-bot", 66, 79, "chip", "By the end you walk one grid, order by order."),
    ("bp-03-what-is-a-grid-bot", 79, 84, "roadmap", "Every figure in this lesson is marked example."),
    ("bp-03-what-is-a-grid-bot", 96, 106, "chip", "A rung is one price line."),
    ("bp-03-what-is-a-grid-bot", 131, 136, "ladder", "A touch uses that close, not a midnight price."),
    ("bp-03-what-is-a-grid-bot", 274, 287, "chip", "A cross is the price touching a rung."),
    ("bp-03-what-is-a-grid-bot", 447, 462, "fee", "Mark every one of those prices example."),
    ("bp-03-what-is-a-grid-bot", 462, 466, "warn", "The drawing does not say the sell will arrive."),
    ("bp-03-what-is-a-grid-bot", 466, 474, "journal", "A swap can belong in the journal."),
    ("bp-03-what-is-a-grid-bot", 474, 483, "balance", "Inventory is coin held against cash."),
    ("bp-03-what-is-a-grid-bot", 483, 490, "icon", "A sell can be written one rung higher."),
    ("bp-03-what-is-a-grid-bot", 490, 500, "balance", "One buy and the later sell of that coin is one pair."),
    ("bp-03-what-is-a-grid-bot", 500, 509, "balance", "A fill only swaps cash and coin."),
    ("bp-03-what-is-a-grid-bot", 509, 514, "fee", "The later sell, the fee, and the next price decide the outcome."),
    ("bp-03-what-is-a-grid-bot", 514, 523, "ladder", "A bounce is not a result by itself."),
    ("bp-03-what-is-a-grid-bot", 523, 532, "ladder", "A program asks for the top, the bottom, and how many gaps."),
    ("bp-03-what-is-a-grid-bot", 532, 540, "engine", "The program places what you wrote."),
    ("bp-03-what-is-a-grid-bot", 540, 558, "lock", "An API secret key can place trades."),
    ("bp-03-what-is-a-grid-bot", 558, 566, "stop", "A stop is two daily closes outside the range."),
    ("bp-03-what-is-a-grid-bot", 566, 592, "icon", "This example ended past the upper line."),
    ("bp-03-what-is-a-grid-bot", 592, 601, "balance", "On the way up, the sells can leave the page in cash."),
    ("bp-03-what-is-a-grid-bot", 601, 607, "stop", "Write the stop before you start."),
    ("bp-03-what-is-a-grid-bot", 607, 616, "paper", "One more example, still on paper."),
    ("bp-03-what-is-a-grid-bot", 653, 660, "ladder", "The lower buy has a sell waiting one gap above."),
    ("bp-03-what-is-a-grid-bot", 660, 668, "ladder", "The higher buy has a sell waiting one gap above."),
    ("bp-03-what-is-a-grid-bot", 668, 676, "icon", "If price rises only as far as the lower sell, the upper sell is still waiting."),
    ("bp-03-what-is-a-grid-bot", 696, 702, "icon", "Do not treat the gross as a score."),
    ("bp-03-what-is-a-grid-bot", 709, 718, "icon", "After that sell, a new buy can sit one rung lower."),
    ("bp-03-what-is-a-grid-bot", 755, 765, "ladder", "Under that split, no buy is still waiting when the window ends."),
    ("bp-03-what-is-a-grid-bot", 765, 769, "warn", "Three is a count of this window only."),
    ("bp-03-what-is-a-grid-bot", 769, 774, "ladder", "Buys above the middle are a different setup."),
    ("bp-03-what-is-a-grid-bot", 774, 788, "chip", "Check: a limit order waits at a price you choose."),
    ("bp-03-what-is-a-grid-bot", 788, 802, "ladder", "Check: six gaps sit between seven levels."),
    ("bp-03-what-is-a-grid-bot", 802, 821, "paper", "On paper, draw the top and the bottom."),
    ("bp-03-what-is-a-grid-bot", 821, 831, "chip", "Do not send an order from this lesson."),
    ("bp-03-what-is-a-grid-bot", 831, 844, "ladder", "Recap: limit orders waiting inside the range."),
    ("bp-03-what-is-a-grid-bot", 850, 859, "chip", "A cross is a touch. A fill is a trade."),
    ("bp-03-what-is-a-grid-bot", 859, 876, "stop", "Next: market regimes."),
)
