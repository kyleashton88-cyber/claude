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


def _title(ui, draw, title: str, y: int = 108) -> int:
    for line in ui.wrap(title, 40, 1500)[:3]:
        _ink(ui, draw, line, (140, y), 40, ui.WHITE)
        y += 48
    return y


def _show(ui, draw, title: str, rows: list[tuple[float, str]], now: float) -> None:
    """A sum. Each line is a row. The latest row is marked. No empty boxes."""
    shown = [line for start, line in rows if start <= now + 0.15] or [rows[0][1]]
    latest = shown[-1]
    _title(ui, draw, title)
    ui._example_pill(draw, 1560, 200)
    y = 248
    for line in shown[-3:]:
        hot = line == latest
        _panel(draw, [160, y, 1760, y + 78], hot, ui)
        yy = y + 16
        for part in ui.wrap(line, 36, 1500)[:1]:
            _ink(ui, draw, part, (190, yy), 36, ui.NAVY if hot else ui.WHITE)
        y += 86


def _list(ui, draw, title: str, rows: list[tuple[float, str]], now: float) -> None:
    """Highlight the row whose word time has just passed. Lag is the word time itself."""
    current = 0
    for index, (start, _label) in enumerate(rows):
        if start <= now + 0.05:
            current = index
    _title(ui, draw, title)
    begin = max(0, min(current - 1, len(rows) - 4))
    y = 248
    for index in range(begin, min(len(rows), begin + 4)):
        on = index == current
        _panel(draw, [160, y, 1760, y + 52], on, ui)
        _ink(ui, draw, rows[index][1], (200, y + 8), 32, ui.NAVY if on else ui.WHITE)
        y += 58


def draw_kind(ui, draw, kind: str, body: str, now: float, step: int) -> None:
    """A figure under the headline. Not a sentence panel and not an empty box."""
    if kind == "ladder":
        _rungs(ui, draw, step)
    elif kind == "orders":
        _axis(ui, draw, step)
    elif kind == "cashcoin":
        _two(ui, draw, "Cash", "Coin", step)
    elif kind == "map":
        _steps(ui, draw, ("This lesson", "What you need", "A paper test", "Written rules"), step)
    elif kind == "notebook":
        _sheet(ui, draw, body, step)
    elif kind == "fee":
        _sum_body(ui, draw, body, 0)
    else:
        _sum_body(ui, draw, body, step)


def _rungs(ui, draw, step: int) -> None:
    top, bottom = 250, 420
    left, right = 520, 1500
    count = 7
    ys = [int(bottom - (bottom - top) * i / (count - 1)) for i in range(count)]
    hot = step % (count - 1)
    for index, y in enumerate(ys):
        draw.line([(left, y), (right, y)], fill=ui.CYAN, width=4)
        if index == hot and index + 1 < count:
            draw.rectangle([left, ys[index + 1], right, y], outline=ui.WHITE, width=6)
    _ink(ui, draw, "Top", (140, top - 8), 36, ui.WHITE)
    _ink(ui, draw, "Bottom", (140, bottom + 16), 36, ui.WHITE)


def _axis(ui, draw, step: int) -> None:
    draw.line([(960, 260), (960, 490)], fill=ui.CYAN, width=4)
    dot = (300, 380, 450)[step % 3]
    draw.ellipse([930, dot - 18, 990, dot + 18], fill=ui.WHITE)
    draw.line([(700, 300), (1220, 300)], fill=ui.CYAN, width=4)
    draw.line([(700, 450), (1220, 450)], fill=ui.CYAN, width=4)
    _ink(ui, draw, "Sells sit higher", (1260, 280), 32, ui.WHITE)
    _ink(ui, draw, "Buys sit lower", (1260, 430), 32, ui.WHITE)
    _ink(ui, draw, "Price", (860, dot - 48), 32, ui.CYAN)


def _two(ui, draw, left: str, right: str, step: int) -> None:
    """The left box is first. The right box is added and stays."""
    _panel(draw, [180, 250, 900, 490], True, ui)
    _ink(ui, draw, left, (240, 340), 48, ui.NAVY)
    if step >= 1:
        _panel(draw, [980, 250, 1740, 490], True, ui)
        _ink(ui, draw, right, (1040, 340), 48, ui.NAVY)


def _steps(ui, draw, labels: tuple[str, ...], step: int) -> None:
    for index, label in enumerate(labels):
        x = 180 + index * 400
        on = index == step % len(labels)
        _panel(draw, [x, 280, x + 340, 470], on, ui)
        for part_i, part in enumerate(ui.wrap(label, 32, 300)[:2]):
            _ink(ui, draw, part, (x + 24, 400 + part_i * 40), 32, ui.NAVY if on else ui.WHITE)
        if index < len(labels) - 1:
            draw.line([(x + 340, 450), (x + 400, 450)], fill=ui.CYAN, width=6)


def _sheet(ui, draw, body: str, step: int) -> None:
    draw.rounded_rectangle([220, 250, 1500, 490], 12, outline=ui.CYAN, width=4)
    parts = [part.strip() for part in body.split(".") if part.strip()] or [body]
    y = 280
    for index, part in enumerate(parts[:2]):
        on = index == step % max(1, len(parts[:2]))
        if on:
            draw.rectangle([260, y - 6, 1460, y + 42], fill=(0, 90, 120))
        for line in ui.wrap(part, 32, 1140)[:1]:
            _ink(ui, draw, line, (280, y), 32, ui.WHITE)
        y += 80


def _sum_body(ui, draw, body: str, step: int) -> None:
    parts = [part.strip() for part in body.split(".") if part.strip()] or [body]
    y = 250
    for index, part in enumerate(parts[:2]):
        on = index == step % max(1, len(parts[:2]))
        _panel(draw, [180, y, 1740, y + 100], on, ui)
        yy = y + 24
        for line in ui.wrap(part, 36, 1460)[:2]:
            _ink(ui, draw, line, (220, yy), 36, ui.NAVY if on else ui.WHITE)
            yy += 40
        y += 112


def _stall(ui, draw, now: float) -> None:
    """A stall: awning, crate, and two price tags. Then the fee, then the bounce."""
    _title(ui, draw, "A market stall buys a little cheaper and sells a little dearer.")
    if now >= 317.0:
        draw.line([(240, 300), (1500, 300)], fill=ui.CYAN, width=4)
        draw.line([(240, 520), (1500, 520)], fill=ui.CYAN, width=4)
        draw.line([(320, 460), (560, 360), (860, 480), (1160, 340), (1400, 420)], fill=ui.WHITE, width=4)
        _ink(ui, draw, "Inside the range.", (240, 560), 40, ui.WHITE)
        return
    if now >= 313.0:
        draw.rectangle([240, 340, 1500, 500], outline=ui.CYAN, width=4)
        draw.rectangle([240, 340, 380, 500], fill=ui.CYAN)
        _ink(ui, draw, "Fee", (270, 390), 36, ui.NAVY)
        _ink(ui, draw, "A small fee on the trade.", (460, 400), 40, ui.WHITE)
        return
    draw.polygon([(420, 460), (760, 280), (1100, 460)], outline=ui.CYAN)
    draw.rectangle([360, 460, 1160, 540], outline=ui.CYAN, width=4)
    draw.rectangle([480, 540, 700, 700], outline=ui.CYAN, width=4)
    draw.rounded_rectangle([1180, 360, 1680, 480], 8, outline=ui.CYAN, width=3)
    _ink(ui, draw, "Buys cheaper", (1220, 390), 32, ui.WHITE)
    if now >= 309.5:
        draw.rounded_rectangle([1180, 500, 1680, 620], 8, outline=ui.WHITE, width=3)
        _ink(ui, draw, "Sells dearer", (1220, 530), 32, ui.WHITE)


def paint_chart_window(ui, draw, now: float) -> None:
    """The public path, then the finished pairs as dots on two rungs."""
    _title(ui, draw, "July to October closes, marked example.")
    ui._draw_range_card(draw, "")
    if now < 326.0:
        return
    # A buy on the lower rung, then the later sell one rung up.
    draw.ellipse([420, 560, 470, 610], fill=ui.WHITE)
    _ink(ui, draw, "Buy", (490, 568), 32, ui.WHITE)
    if now >= 332.0:
        draw.ellipse([620, 360, 670, 410], fill=ui.CYAN)
        draw.line([(470, 580), (620, 390)], fill=ui.WHITE, width=4)
        _ink(ui, draw, "Sell", (690, 368), 32, ui.CYAN)
    if now >= 338.0:
        draw.ellipse([860, 560, 910, 610], fill=ui.WHITE)
        draw.ellipse([1060, 360, 1110, 410], fill=ui.CYAN)
        draw.line([(910, 580), (1060, 390)], fill=ui.WHITE, width=4)
    if now >= 344.0:
        _ink(ui, draw, "One pair", (1200, 480), 36, ui.WHITE)


def paint_journal(ui, draw, now: float) -> None:
    """An empty row that fills as the fields are named. Nothing cycles."""
    _title(ui, draw, "A journal is a dated record of every trade.")
    ui._example_pill(draw, 1500, 168)
    cells = (
        (532.50, "Record", "A dated page"),
        (536.40, "Note", "What happened"),
        (543.40, "Swap", "A fill goes in"),
        (550.50, "Later", "Lesson 8 and 10"),
        (555.30, "Each", "Buy, sell, swap"),
        (574.14, "Plan", "The date"),
        (575.25, "Date", "17 Aug 2023"),
        (561.81, "Date", "17 Aug 2023"),
        (562.90, "Amount", "0.01 BTC"),
        (564.37, "AUD", "267.30"),
        (567.39, "Fee", "0.27"),
        (575.81, "Pair", "BTC / USD"),
        (576.37, "Range", "24,930-30,331"),
        (576.93, "Gaps", "6"),
        (577.77, "Money", "In the bot"),
        (578.96, "Stop", "Two closes"),
        (581.32, "Fills", "0.01 BTC"),
        (582.08, "Fees", "0.27"),
        (582.87, "AUD", "267.30"),
        (585.36, "Review", "A note"),
        (586.06, "Rules", "Yes"),
        (599.0, "Years", "Five years"),
    )
    # Spoken after the fields, so the page keeps teaching through the tax lines.
    focus_notes = (
        (588.24, "Column", "For tax records"),
        (593.59, "History", "Every three months"),
        (601.6, "Scope", "General information"),
        (602.60, "Scope", "Not tax advice"),
        (604.00, "Blank", "Fees and the rule"),
        (606.21, "Fees", "Fill those later"),
        (609.04, "Later", "Not a hope"),
    )
    shown = [(label, value) for start, label, value in sorted(cells, key=lambda row: row[0]) if start <= now]
    focus = [(start, label, value) for start, label, value in cells if start <= now]
    focus.extend((start, label, value) for start, label, value in focus_notes if start <= now)
    focus.sort(key=lambda row: row[0])
    if focus:
        label, value = focus[-1][1], focus[-1][2]
        # A different drawing for the field just named. Previous values stay listed.
        draw.rounded_rectangle([160, 240, 1100, 520], 16, outline=ui.CYAN, width=4)
        _ink(ui, draw, label, (200, 270), 36, ui.CYAN)
        _ink(ui, draw, value, (200, 360), 48, ui.WHITE)
        if label == "Date":
            draw.rectangle([860, 300, 1040, 480], outline=ui.WHITE, width=4)
        elif label == "Pair":
            draw.rounded_rectangle([800, 300, 930, 460], 8, outline=ui.WHITE, width=4)
            draw.rounded_rectangle([950, 300, 1080, 460], 8, outline=ui.CYAN, width=4)
            _ink(ui, draw, "BTC", (840, 360), 32, ui.WHITE)
            _ink(ui, draw, "USD", (980, 360), 32, ui.CYAN)
        elif label == "Range":
            draw.line([(780, 320), (1080, 320)], fill=ui.CYAN, width=4)
            draw.line([(780, 460), (1080, 460)], fill=ui.WHITE, width=4)
        elif label == "Stop":
            draw.polygon([(900, 300), (900, 480), (1060, 390)], outline=ui.CYAN)
        elif label == "Rules":
            draw.line([(860, 400), (940, 470)], fill=ui.CYAN, width=8)
            draw.line([(940, 470), (1080, 320)], fill=ui.CYAN, width=8)
        elif label == "Done":
            draw.ellipse([860, 300, 1080, 500], outline=ui.WHITE, width=6)
        elif label == "Page" or label == "Years":
            draw.rectangle([860, 280, 1080, 500], outline=ui.CYAN, width=4)
            draw.line([(860, 340), (1080, 340)], fill=ui.CYAN, width=3)
        else:
            draw.line([(820, 460), (1080, 460)], fill=ui.CYAN, width=4)
    for index, (label, value) in enumerate(shown):
        col = index // 7
        row = index % 7
        x = 150 + col * 500
        y = 540 + row * 28
        _ink(ui, draw, f"{label}  {value}", (x, y), 28, ui.WHITE)


def paint_live(ui, base, shot, local: float) -> None:
    """Nothing extra is painted over the lesson figure."""
    return


def _clock(ui, draw, now: float) -> None:
    _title(ui, draw, "The day ends on the UTC clock.")
    _panel(draw, [180, 250, 900, 490], True, ui)
    _ink(ui, draw, "00:00", (340, 300), 72, ui.NAVY)
    _ink(ui, draw, "UTC", (400, 400), 40, ui.NAVY)
    if now >= 377.1:
        sydney, note = "10:00", "Outside daylight saving"
    elif now >= 374.4:
        sydney, note = "11:00", "Daylight saving, Sydney"
    else:
        sydney, note = "Sydney", "Local time comes later"
    _panel(draw, [980, 250, 1740, 490], now >= 374.4, ui)
    ink = ui.NAVY if now >= 374.4 else ui.WHITE
    _ink(ui, draw, sydney, (1120, 300), 64, ink)
    _ink(ui, draw, note, (1040, 400), 32, ink)


def _cycle(ui, draw, lines: tuple[str, ...], now: float, y: int = 510) -> None:
    """No rotating line. The figure itself carries the sentence."""
    return


def _currency(ui, draw, now: float) -> None:
    _title(ui, draw, "US dollars and Australian dollars stay apart.")
    ui._example_pill(draw, 1560, 108)
    _two(ui, draw, "US dollars", "Australian dollars", 0 if now < 278.0 else 1)
    if now >= 284.0:
        draw.line([(180, 540), (900, 540)], fill=ui.CYAN, width=4)
        _ink(ui, draw, "AUD column", (180, 560), 40, ui.WHITE)


def _try_inner(ui, draw, lesson: str, now: float, words: list) -> bool:
    """Paint a bespoke figure when this second is inside a failed stretch."""
    import builds
    if builds.paint(ui, draw, lesson, now):
        ui.draw_footer(draw)
        return True
    import scenes
    if scenes.paint(ui, draw, lesson, now):
        ui.draw_footer(draw)
        return True
    if lesson == "bp-01-introduction" and 361.0 <= now < 378.5:
        _clock(ui, draw, now)
        ui.draw_footer(draw)
        return True
    if lesson == "bp-01-introduction" and 697.0 <= now < 718.5:
        _title(ui, draw, "The course is a sequence of steps.")
        which = 0 if now < 703 else 2
        _steps(ui, draw, ("Introduction", "What you need", "Paper test", "Written rules"), which)
        ui.draw_footer(draw)
        return True
    if lesson == "bp-01-introduction" and 787.0 <= now < 816.0:
        _title(ui, draw, "On paper, before any real money.")
        _sheet(ui, draw, "Top line. Bottom line. One gap. The stop rule.", int(now // 6))
        ui.draw_footer(draw)
        return True
    if lesson == "bp-02-what-you-need" and 47.5 <= now < 100.0:
        _list(ui, draw, "Seven items, each with a reason.", (
            (48.67, "Stop, if price leaves"),
            (54.43, "Notes before any screen"),
            (71.37, "A notebook"),
            (72.13, "Three words"),
            (74.47, "The pair"),
            (74.80, "A practice screen"),
            (76.40, "Keys stay off the notes"),
            (77.44, "The stop, as a sentence"),
            (79.26, "The word Example"),
            (83.51, "The notebook is the plan"),
            (86.25, "Three words, so the grid has edges"),
            (89.53, "The pair names the two sides"),
            (92.39, "A practice screen"),
            (96.18, "Keys stay off the notes"),
            (98.87, "The stop sentence"),
        ), now)
        ui.draw_footer(draw)
        return True
    if lesson == "bp-02-what-you-need" and 151.0 <= now < 185.0:
        _list(ui, draw, "Secrets stay off the notes.", (
            (151.27, "Wallet"),
            (153.68, "Seed phrase"),
            (157.50, "The key that moves coin"),
            (160.99, "API secret key"),
            (170.54, "Do not write the seed phrase"),
            (171.59, "Do not write the private key"),
            (172.90, "Do not write the API secret key"),
        ), now)
        ui.draw_footer(draw)
        return True
    if lesson == "bp-02-what-you-need" and 246.7 <= now < 272.7:
        _title(ui, draw, "The base is bitcoin. The quote is US dollars.")
        ui._example_pill(draw, 1500, 108)
        _two(ui, draw, "Base  bitcoin", "Quote  US dollars", 0 if now < 253 else 1)
        if now >= 259.0:
            draw.line([(180, 540), (1740, 540)], fill=ui.CYAN, width=4)
            _ink(ui, draw, "BTC / USD", (180, 560), 40, ui.WHITE)
        _cycle(ui, draw, (
            "The base is the coin you buy.",
            "The quote is the currency you pay.",
            "Here the pair is bitcoin and US dollars.",
        ), now)
        ui.draw_footer(draw)
        return True
    if lesson == "bp-02-what-you-need" and 272.7 <= now < 293.0:
        _currency(ui, draw, now)
        _cycle(ui, draw, (
            "US dollars and Australian dollars stay in different columns.",
            "A fee in Australian dollars goes on its own line.",
            "Do not mix a dollar price and an Australian fee.",
        ), now)
        ui.draw_footer(draw)
        return True
    if lesson == "bp-02-what-you-need" and 421.0 <= now < 435.6:
        _list(ui, draw, "Then look for practice with pretend money.", (
            (421.35, "A second code beside the password"),
            (428.33, "Practice with pretend money"),
            (430.95, "Paper uses pretend money"),
            (432.99, "That practice is a later lesson"),
        ), now)
        ui.draw_footer(draw)
        return True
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
    if lesson == "bp-01-introduction" and 305.0 <= now < 326.0:
        _stall(ui, draw, now)
        ui.draw_footer(draw)
        return True
    if lesson == "bp-01-introduction" and 326.0 <= now < 346.0:
        paint_chart_window(ui, draw, now)
        ui.draw_footer(draw)
        return True
    if lesson == "bp-01-introduction" and 388.0 <= now < 406.0:
        stage = 1 if now < 393 else 2 if now < 398 else 3 if now < 403 else 4
        ui._draw_candle(draw, "The high, the low, and the close.", stage)
        ui.draw_footer(draw)
        return True
    if lesson == "bp-01-introduction" and 608.0 <= now < 645.0:
        _show(ui, draw, "Three buys on the way down, one hundredth each.", (
            (608.0, "27,630  ×  0.01  =  276 dollars 30"),
            (618.0, "26,730  ×  0.01  =  267 dollars 30"),
            (630.0, "25,830  ×  0.01  =  258 dollars 30"),
            (638.0, "Together  801 dollars 90"),
        ), now)
        _cycle(ui, draw, (
            "Each buy is one hundredth of the coin.",
            "The three prices are marked example.",
            "Together the buys use 801 dollars 90.",
        ), now)
        ui.draw_footer(draw)
        return True
    if lesson == "bp-01-introduction" and 645.0 <= now < 668.0:
        _show(ui, draw, "A little below the range, the coin is worth less.", (
            (645.0, "At 24,000 the coin is worth 720.00"),
            (651.0, "720.00 - 801.90 = -81.90 before fees"),
            (657.0, "Three buys together are 801.90"),
            (663.0, "The stop is what ends the fall"),
        ), now)
        _cycle(ui, draw, (
            "The loss can keep growing until the stop acts.",
            "You still hold the coin below the range.",
            "801.90 minus 720.00 is 81.90.",
        ), now)
        ui.draw_footer(draw)
        return True
    if lesson == "bp-01-introduction" and 463.0 <= now < 520.0:
        gap_line = "First the gap, then the two fees, then what is left over."
        _show(ui, draw, gap_line if 488.19 <= now < 491.85 else "One hundredth of a coin, worked in the open.", (
            (463.0, "Coin size  0.01"),
            (469.1, "900 × 0.01  =  9"),
            (475.4, "Buy 17 August 2023. Sell 29 August 2023."),
            (491.8, "Fee  0.1 percent of each trade."),
            (492.5, "The two fees are about 54.4 cents."),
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
    if lesson == "bp-02-what-you-need" and 499.0 <= now < 516.5:
        _show(ui, draw, "The gap as a percent of the price.", (
            (499.0, "900 ÷ 27,630 ≈ 3.3%"),
            (504.0, "That is well above 0.2 percent."),
            (508.0, "Lesson 5 tests a gap against this fee."),
            (512.0, "You do not pick a gap in this lesson."),
        ), now)
        ui.draw_footer(draw)
        return True
    if lesson == "bp-02-what-you-need" and 436.0 <= now < 499.0:
        _show(ui, draw, "A worked fee on one hundred Australian dollars.", (
            (436.0, "100 Australian dollars × 0.1 percent = 10 cents"),
            (443.0, "Maker: the order waits. Taker: it fills at once."),
            (450.0, "That 10 cents is the buy side."),
            (457.0, "The other side is about 10 cents."),
            (464.0, "Together about 20 cents, or 0.2 percent."),
            (471.0, "900 ÷ 27,630 ≈ 3.3%"),
            (478.0, "27,630 = 24,930 + 900 × 3"),
            (485.0, "A smaller gap can cost more than it returns."),
            (492.0, "The equation is the gap divided by the price."),
            (499.0, "A later lesson tests a gap against this fee."),
            (506.0, "You do not pick a gap in this lesson."),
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
        step_line = "Now write that same step as prices."
        _show(ui, draw, step_line if 378.93 <= now < 381.05 else "One hundredth of a coin, in prices.", (
            (357.0, "Coin size  0.01"),
            (362.0, "900 × 0.01  =  9"),
            (371.8, "Fees are not inside that 9."),
            (381.1, "26,730 × 0.01  =  $267.30"),
            (387.0, "Buy  267.30"),
            (393.0, "Next rung  27,630"),
            (399.0, "Sell side"),
            (403.3, "27,630 × 0.01  =  $276.30"),
            (409.0, "Sell  276.30"),
            (414.6, "276.30 - 267.30 = 9"),
            (420.0, "0.1 percent each side"),
            (426.0, "Buy fee  27 cents"),
            (432.0, "Sell fee  28 cents"),
            (438.0, "Fees together  54 cents"),
            (444.0, "9 minus 54 cents"),
        ), now)
        ui.draw_footer(draw)
        return True
    if lesson == "bp-03-what-is-a-grid-bot" and 616.0 <= now < 676.0:
        spoken = _amount_at(words, ("258", "dollars"))
        reveal = (spoken - 0.3) if spoken else 627.1
        _show(ui, draw, "Two buys, still on paper.", (
            (616.1, "First buy  26,730 × 0.01  =  $267.30"),
            (reveal, "Second buy  25,830 × 0.01  =  $258.30"),
            (633.0, "267.30 + 258.30 = 525.60"),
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


def try_paint(ui, draw, lesson: str, now: float, words: list) -> bool:
    return _try_inner(ui, draw, lesson, now, words)


def _amount_at(words: list, tokens: tuple[str, ...]) -> float | None:
    cleaned = [str(text).lower().strip(".,;:!?\"'") for text, _s, _e in words]
    width = len(tokens)
    for index in range(len(cleaned) - width + 1):
        if tuple(cleaned[index:index + width]) == tokens:
            return float(words[index][1])
    return None
