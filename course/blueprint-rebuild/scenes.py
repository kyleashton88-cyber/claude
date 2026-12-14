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
    for name, start, end, family, headline in WINDOWS:
        if name == lesson and start <= now < end:
            if _kept(lesson, now):
                return False
            ui._draw_headline(draw, headline, 120)
            _draw(ui, draw, family, now, start, headline)
            return True
    return False


def _draw(ui, draw, family: str, now: float, start: float, headline: str) -> None:
    phase = _phase(now, start, 3)
    low = headline.lower()
    if "daily close" in low or "public closes" in low:
        family = "ladder"
    if family == "warn" and (now - start) >= 4:
        family = "ladder"
    if family == "roadmap":
        _roadmap(ui, draw, now, start)
    elif family == "warn":
        _warn(ui, draw)
    elif family == "paper":
        _paper(ui, draw, phase)
    elif family == "notebook":
        _notebook(ui, draw, phase)
    elif family == "idle":
        _idle(ui, draw, phase)
    elif family == "balance":
        _balance(ui, draw, phase)
    elif family == "shop":
        _shop(ui, draw, phase)
    elif family == "chip":
        _chip(ui, draw, phase)
    elif family == "engine":
        _engine(ui, draw, phase)
    elif family == "stop":
        _stop(ui, draw, phase)
    elif family == "fee":
        _fee(ui, draw, phase)
    elif family == "journal":
        _journal(ui, draw)
    elif family == "ladder":
        _ladder(ui, draw, phase)
    elif family == "lock":
        _lock(ui, draw, phase)
    else:
        _chip(ui, draw, phase)


def _text(ui, draw, text: str, xy, size: int, fill) -> None:
    draw.text(xy, text, font=ui.font(size), fill=fill)


def _roadmap(ui, draw, now: float, start: float) -> None:
    lit = int(max(0.0, now - start) // 2.5) % 11
    for index, name in enumerate(STEPS):
        col = index if index < 6 else index - 6
        row = 0 if index < 6 else 1
        x = 120 + col * 290
        y = 280 + row * 160
        on = index == lit
        draw.rounded_rectangle([x, y, x + 260, y + 120], 12, outline=ui.CYAN, width=4 if on else 2, fill=(0, 150, 185) if on else None)
        ink = ui.NAVY if on else ui.WHITE
        _text(ui, draw, f"{index + 1}", (x + 16, y + 16), 32, ink)
        _text(ui, draw, name, (x + 16, y + 58), 32, ink)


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
        on = index == phase % 4
        if on:
            draw.rectangle([280, y - 8, 1460, y + 48], fill=(0, 90, 120))
        _text(ui, draw, row, (300, y), 32, ui.WHITE)


def _idle(ui, draw, phase: int) -> None:
    draw.line([(200, 480), (900, 300), (1500, 220)], fill=ui.WHITE, width=4)
    _text(ui, draw, "Top of the range", (200, 240), 32, ui.CYAN)
    note = ("Buys are idle.", "Sells are used up.", "The grid has nothing left to do.")[phase]
    _text(ui, draw, note, (200, 560), 36, ui.WHITE)


def _balance(ui, draw, phase: int) -> None:
    draw.rounded_rectangle([200, 280, 820, 560], 16, outline=ui.CYAN, width=4, fill=(0, 150, 185) if phase == 0 else None)
    draw.rounded_rectangle([1000, 280, 1620, 560], 16, outline=ui.CYAN, width=4, fill=(0, 150, 185) if phase == 1 else None)
    left = ui.NAVY if phase == 0 else ui.WHITE
    right = ui.NAVY if phase == 1 else ui.WHITE
    _text(ui, draw, "Cash", (420, 340), 48, left)
    _text(ui, draw, "Coin", (1220, 340), 48, right)
    _text(ui, draw, "EXAMPLE  0.01", (420, 440), 32, left)
    _text(ui, draw, "Base and quote", (200, 600), 36, ui.WHITE)


def _shop(ui, draw, phase: int) -> None:
    draw.rounded_rectangle([200, 260, 900, 520], 16, outline=ui.CYAN, width=4)
    _text(ui, draw, "The venue", (360, 360), 48, ui.WHITE)
    _text(ui, draw, "Dollars  and  coin", (280, 440), 32, ui.CYAN)
    notes = ("Who you are is checked first.", "A public register can be searched.", "Listed is not protection.")
    _text(ui, draw, notes[phase], (200, 580), 36, ui.WHITE)


def _chip(ui, draw, phase: int) -> None:
    draw.line([(240, 420), (1500, 420)], fill=ui.CYAN, width=4)
    x = (400, 780, 1160)[phase]
    draw.rounded_rectangle([x, 360, x + 220, 480], 10, fill=(0, 150, 185))
    label = ("Waits", "Fills", "The next order")[phase]
    _text(ui, draw, label, (x + 24, 396), 32, ui.NAVY)
    _text(ui, draw, "EXAMPLE  26,730", (240, 520), 36, ui.WHITE)


def _engine(ui, draw, phase: int) -> None:
    boxes = ((180, "Rules on paper"), (720, "The engine"), (1260, "Orders that wait"))
    for index, (x, label) in enumerate(boxes):
        on = index == phase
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
        y = 360 if index < 2 else 460
        on = index == phase
        _text(ui, draw, label, (x, y), 36, ui.CYAN if on else ui.WHITE)
    _text(ui, draw, "EXAMPLE  24,930", (200, 560), 32, ui.WHITE)


def _fee(ui, draw, phase: int) -> None:
    draw.rectangle([240, 340, 1500, 460], outline=ui.CYAN, width=4)
    draw.rectangle([240, 340, 320, 460], fill=ui.CYAN)
    draw.rectangle([1420, 340, 1500, 460], fill=ui.CYAN)
    _text(ui, draw, "0.1 percent", (250, 480), 32, ui.WHITE)
    notes = ("The maker order waits.", "The taker order fills at once.", "Both sides are charged.")
    _text(ui, draw, notes[phase], (400, 380), 36, ui.WHITE)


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
        draw.line([(left, y), (right, y)], fill=ui.CYAN, width=3)
    hot = ys[6 - (phase % 3) * 2]
    draw.line([(left, hot), (right, hot)], fill=ui.WHITE, width=6)
    _text(ui, draw, "Top of the range  30,331", (280, 200), 32, ui.WHITE)
    _text(ui, draw, "Bottom of the range  24,930", (280, 560), 32, ui.WHITE)


def _lock(ui, draw, phase: int) -> None:
    draw.rounded_rectangle([700, 280, 1100, 560], 20, outline=ui.CYAN, width=6)
    draw.arc([760, 180, 1040, 420], 200, 340, fill=ui.CYAN, width=6)
    word = ("No seed phrase.", "No private key.", "No API secret key.")[phase]
    _text(ui, draw, word, (560, 600), 40, ui.WHITE)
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
