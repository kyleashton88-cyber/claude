"""Redraw the 18 BP-03 stills that failed the 9b9c141 rescore.

Each still is that beat's own picture. Numbers are the approved Example only.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

import build_visuals as bv

OUT = Path(__file__).resolve().parent / "BP-03" / "stills"
MARGIN = 96


def canvas():
    image = bv.background()
    draw = ImageDraw.Draw(image)
    bv.panel(draw, (MARGIN, MARGIN, bv.W - MARGIN, bv.H - MARGIN))
    return image, draw


def title(draw, text: str) -> None:
    draw.text((140, 128), text, font=bv.font(40), fill=bv.WHITE)


def words(draw, xy, text: str, fill=bv.WHITE, size: int = 32) -> None:
    draw.text(xy, text, font=bv.font(size), fill=fill)


def save(image: Image.Image, beat: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    image.save(OUT / f"{beat}.png")


def b005() -> None:
    image, draw = canvas()
    title(draw, "Last UTC close, inside or outside")
    draw.line([(200, 420), (1500, 420)], fill=bv.CYAN, width=5)
    draw.line([(200, 700), (1500, 700)], fill=bv.CYAN, width=5)
    words(draw, (200, 370), "EXAMPLE  30,331  already measured", bv.CYAN, 28)
    words(draw, (200, 716), "EXAMPLE  24,930  already measured", bv.CYAN, 28)
    draw.ellipse([760, 530, 808, 578], fill=bv.WHITE)
    words(draw, (830, 538), "Last close, inside", bv.WHITE, 32)
    draw.ellipse([1180, 300, 1228, 348], outline=bv.WHITE, width=4)
    words(draw, (1250, 308), "Last close, outside", bv.WHITE, 32)
    words(draw, (200, 860), "No order is sent from this lesson.", bv.WHITE, 32)
    save(image, "005")


def b006() -> None:
    image, draw = canvas()
    title(draw, "Orders wait inside a measured band")
    draw.line([(220, 360), (1400, 360)], fill=bv.CYAN, width=6)
    draw.line([(220, 760), (1400, 760)], fill=bv.CYAN, width=6)
    words(draw, (1440, 340), "Top, already measured", bv.CYAN, 28)
    words(draw, (1440, 740), "Bottom, already measured", bv.CYAN, 28)
    for y in (460, 560, 660):
        draw.rounded_rectangle([700, y, 748, y + 36], 6, outline=bv.WHITE, width=3)
    words(draw, (780, 548), "Waiting orders", bv.WHITE, 32)
    save(image, "006")


def b010() -> None:
    image, draw = canvas()
    title(draw, "One grid, one order at a time")
    xs = (240, 720, 1200)
    labels = ("First order waits", "Then the next", "Then the one after")
    for index, x in enumerate(xs):
        draw.rounded_rectangle([x, 360, x + 400, 760], 16, outline=bv.CYAN, width=3)
        draw.line([(x + 40, 560), (x + 360, 560)], fill=bv.CYAN, width=4)
        draw.ellipse([x + 170, 536, x + 218, 584], outline=bv.WHITE, width=4)
        words(draw, (x + 24, 640), labels[index], bv.WHITE, 28)
        if index < 2:
            draw.line([(x + 400, 540), (x + 470, 540)], fill=bv.WHITE, width=4)
    save(image, "010")


def b003() -> None:
    image = bv.background()
    draw = ImageDraw.Draw(image)
    draw.text((140, 160), "Money put in can be lost.", font=bv.font(64), fill=bv.WHITE)
    line = "Past performance is not a reliable indicator of future results."
    draw.text((140, 280), line, font=bv.font(36), fill=bv.CYAN)
    draw.line([(420, 460), (620, 560), (820, 520), (1040, 680), (1260, 760), (1480, 860)], fill=bv.CYAN, width=6)
    save(image, "003")


def b012() -> None:
    image, draw = canvas()
    title(draw, "A price line is not a result")
    draw.line([(220, 420), (980, 420)], fill=bv.CYAN, width=6)
    draw.line([(220, 700), (980, 700)], fill=bv.CYAN, width=6)
    words(draw, (240, 370), "EXAMPLE  30,331", bv.CYAN, 32)
    words(draw, (240, 720), "EXAMPLE  24,930", bv.CYAN, 32)
    words(draw, (240, 540), "The lesson range", bv.WHITE, 36)
    draw.rounded_rectangle([1120, 400, 1720, 680], 16, outline=bv.WHITE, width=3)
    words(draw, (1180, 500), "Not a result", bv.WHITE, 40)
    save(image, "012")


def b018() -> None:
    image, draw = canvas()
    title(draw, "One UTC day")
    draw.line([(200, 520), (1680, 520)], fill=bv.CYAN, width=5)
    words(draw, (200, 430), "00:00", bv.WHITE, 36)
    words(draw, (1500, 430), "24:00", bv.WHITE, 36)
    draw.ellipse([1608, 492, 1664, 548], fill=bv.WHITE)
    words(draw, (200, 680), "The last price is at the end of the UTC day.", bv.WHITE, 32)
    save(image, "018")


def b022() -> None:
    image, draw = canvas()
    title(draw, "EXAMPLE")
    words(draw, (200, 420), "5,401  ÷  6  ≈  900", bv.WHITE, 72)
    words(draw, (200, 560), "Five thousand four hundred and one, divided by six gaps.", bv.CYAN, 32)
    save(image, "022")


def b023() -> None:
    image, draw = canvas()
    title(draw, "EXAMPLE  seven levels, six gaps")
    x = 220
    for i in range(7):
        y = 300 + i * 90
        draw.line([(x, y), (x + 700, y)], fill=bv.CYAN, width=4)
        if i < 6:
            words(draw, (x + 740, y + 28), "about 900", bv.WHITE, 28)
    save(image, "023")


def b042() -> None:
    image, draw = canvas()
    title(draw, "Buy levels wait below the middle")
    draw.line([(200, 480), (1500, 480)], fill=bv.WHITE, width=6)
    words(draw, (1520, 456), "Middle  27,630", bv.WHITE, 28)
    words(draw, (200, 360), "Sells wait above", bv.CYAN, 32)
    for i, price in enumerate(("26,730", "25,830", "24,930")):
        y = 560 + i * 80
        draw.line([(280, y), (900, y)], fill=bv.CYAN, width=4)
        words(draw, (940, y - 16), f"EXAMPLE  buy  {price}", bv.CYAN, 28)
    words(draw, (200, 860), "18 August close sits on the buy side.", bv.WHITE, 28)
    save(image, "042")


def b046() -> None:
    image, draw = canvas()
    title(draw, "EXAMPLE  the path stayed inside")
    draw.line([(200, 340), (1400, 340)], fill=bv.CYAN, width=4)
    draw.line([(200, 760), (1400, 760)], fill=bv.CYAN, width=4)
    pts = [(240, 560), (480, 420), (720, 600), (980, 400), (1240, 520)]
    draw.line(pts, fill=bv.WHITE, width=5)
    words(draw, (200, 820), "Not a forecast. Not a reason to start.", bv.WHITE, 32)
    save(image, "046")


def b047() -> None:
    image, draw = canvas()
    title(draw, "Coin and cash")
    draw.rounded_rectangle([180, 320, 860, 760], 18, outline=bv.CYAN, width=4)
    words(draw, (230, 400), "Coin", bv.CYAN, 48)
    words(draw, (230, 500), "The crypto,", bv.WHITE, 32)
    words(draw, (230, 550), "such as bitcoin.", bv.WHITE, 32)
    draw.rounded_rectangle([980, 320, 1700, 760], 18, outline=bv.WHITE, width=4)
    words(draw, (1040, 400), "Cash", bv.WHITE, 48)
    words(draw, (1040, 500), "The money", bv.WHITE, 32)
    words(draw, (1040, 550), "you can spend.", bv.WHITE, 32)
    save(image, "047")


def b061() -> None:
    image, draw = canvas()
    title(draw, "A swap is treated like a sale")
    draw.rounded_rectangle([180, 340, 860, 760], 16, outline=bv.CYAN, width=3)
    words(draw, (230, 460), "Coin  →  cash", bv.WHITE, 40)
    words(draw, (230, 560), "Treated like a sale", bv.CYAN, 32)
    draw.rounded_rectangle([1000, 340, 1700, 760], 16, outline=bv.WHITE, width=3)
    words(draw, (1060, 460), "The sell may", bv.WHITE, 36)
    words(draw, (1060, 530), "not arrive", bv.WHITE, 36)
    save(image, "061")


def b068() -> None:
    image, draw = canvas()
    title(draw, "EXAMPLE  the later sell is still open")
    draw.line([(240, 400), (1200, 700)], fill=bv.WHITE, width=5)
    draw.ellipse([360, 470, 412, 522], fill=bv.WHITE)
    words(draw, (440, 480), "Buy filled", bv.WHITE, 32)
    draw.rounded_rectangle([860, 360, 920, 408], 6, outline=bv.CYAN, width=3)
    words(draw, (960, 360), "Later sell still open", bv.CYAN, 32)
    words(draw, (240, 820), "A count you can point at. Not a forecast.", bv.WHITE, 32)
    save(image, "068")


def b069() -> None:
    image, draw = canvas()
    title(draw, "A fee is a cost")
    draw.line([(200, 700), (700, 360), (1100, 620), (1600, 400)], fill=bv.WHITE, width=5)
    words(draw, (200, 800), "Price moves. This is not a promise the bot earns.", bv.WHITE, 32)
    save(image, "069")


def b082() -> None:
    image, draw = canvas()
    title(draw, "Two ways the page can be left")
    draw.line([(200, 640), (700, 340)], fill=bv.WHITE, width=6)
    words(draw, (200, 760), "Price rises: you can be left in cash.", bv.WHITE, 28)
    draw.line([(1000, 360), (1500, 700)], fill=bv.CYAN, width=6)
    words(draw, (1000, 760), "Through the bottom: you can be left in coin.", bv.CYAN, 28)
    words(draw, (200, 880), "The stop is written before the start.", bv.WHITE, 32)
    save(image, "082")


def b083() -> None:
    image, draw = canvas()
    title(draw, "Write the stop before you start")
    draw.rounded_rectangle([180, 320, 860, 780], 16, outline=bv.CYAN, width=3)
    words(draw, (230, 420), "Stop sentence", bv.WHITE, 36)
    words(draw, (230, 500), "Written first", bv.CYAN, 32)
    draw.rounded_rectangle([1000, 320, 1700, 780], 16, outline=bv.WHITE, width=3)
    words(draw, (1060, 420), "Do not invent it", bv.WHITE, 36)
    words(draw, (1060, 500), "after the close leaves", bv.WHITE, 32)
    draw.line([(1480, 600), (1620, 700)], fill=bv.CYAN, width=8)
    save(image, "083")


def b088() -> None:
    image, draw = canvas()
    title(draw, "More coin, less cash")
    words(draw, (180, 240), "EXAMPLE", bv.CYAN, 32)
    rows = (
        ("Buy  25,830", "Sell one gap above  26,730"),
        ("Buy  26,730", "Sell one gap above  27,630"),
    )
    y = 340
    for buy, sell in rows:
        draw.rounded_rectangle([180, y, 820, y + 140], 12, outline=bv.CYAN, width=3)
        words(draw, (210, y + 48), buy, bv.WHITE, 32)
        draw.line([(860, y + 70), (1040, y + 70)], fill=bv.WHITE, width=4)
        draw.rounded_rectangle([1080, y, 1740, y + 140], 12, outline=bv.WHITE, width=3)
        words(draw, (1110, y + 48), sell, bv.CYAN, 28)
        y += 200
    words(draw, (180, 860), "After the buys: more coin, less cash.", bv.WHITE, 32)
    save(image, "088")


def b097() -> None:
    image, draw = canvas()
    title(draw, "EXAMPLE  one pair, then a lower buy")
    draw.rounded_rectangle([180, 300, 820, 520], 12, outline=bv.CYAN, width=3)
    words(draw, (220, 360), "Buy traded", bv.WHITE, 32)
    draw.rounded_rectangle([180, 560, 820, 780], 12, outline=bv.WHITE, width=3)
    words(draw, (220, 620), "Sell traded", bv.WHITE, 32)
    words(draw, (220, 820), "A pair only if both traded.", bv.CYAN, 28)
    draw.line([(900, 480), (1100, 640)], fill=bv.CYAN, width=4)
    draw.rounded_rectangle([1140, 600, 1720, 820], 12, outline=bv.CYAN, width=3)
    words(draw, (1180, 660), "New buy", bv.WHITE, 36)
    words(draw, (1180, 720), "one rung lower", bv.CYAN, 32)
    save(image, "097")


def b102() -> None:
    image, draw = canvas()
    title(draw, "Buys stay below the middle")
    draw.rounded_rectangle([160, 280, 900, 900], 16, outline=bv.CYAN, width=4)
    words(draw, (200, 320), "This lesson", bv.CYAN, 32)
    draw.line([(220, 480), (820, 480)], fill=bv.WHITE, width=4)
    words(draw, (240, 440), "Middle", bv.WHITE, 28)
    for y in (560, 660, 760):
        draw.line([(280, y), (760, y)], fill=bv.CYAN, width=4)
    words(draw, (300, 800), "Buys below", bv.WHITE, 28)
    draw.rounded_rectangle([1000, 280, 1740, 900], 16, outline=bv.WHITE, width=3)
    words(draw, (1040, 310), "Not this lesson", bv.WHITE, 32)
    for y in (420, 500):
        draw.line([(1120, y), (1600, y)], fill=bv.CYAN, width=3)
        draw.line([(1120, y - 12), (1600, y + 14)], fill=bv.CYAN, width=3)
    words(draw, (1120, 530), "Buys above the middle", bv.WHITE, 28)
    draw.line([(1060, 640), (1680, 640)], fill=bv.WHITE, width=4)
    words(draw, (1080, 600), "Middle", bv.WHITE, 28)
    save(image, "102")


def main() -> None:
    for fn in (
        b003, b005, b006, b010, b012, b018, b022, b023, b042, b046, b047,
        b061, b068, b069, b082, b083, b088, b097, b102,
    ):
        fn()
        print(fn.__name__, flush=True)


if __name__ == "__main__":
    main()
