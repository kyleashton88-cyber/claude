"""A labelled line for each spoken beat inside an H12 hold window.

The words are the caption's own. No discs, rings, or filler.
"""

from __future__ import annotations

WINDOWS = (
    ('bp-01-introduction', 109, 118, ((109.3, 'An exchange is the website or app where'), (109.91, 'you swap Australian dollars for crypto,'), (111.91, 'and crypto back to dollars.'), (114.43, 'This course does not name one,'), (116.35, 'and it does not send an order.'))),
    ('bp-01-introduction', 119, 132, ((119.3, 'Cash is money you can spend.'), (120.5, 'Here that means dollars, or'), (122.6, 'a stablecoin, a crypto coin'), (124.01, 'built to stay at one US dollar.'), (126.44, 'We treat it like cash in this lesson,'), (128.51, 'but it can drop below a dollar.'), (130.67, 'Coin is the crypto, such as bitcoin.'))),
    ('bp-01-introduction', 135, 144, ((135.3, 'An order is an instruction to buy or sell.'), (135.6, 'A buy order swaps cash for coin.'), (136.0, 'A sell order swaps coin back'), (141.05, 'to cash, and you can only sell coin'), (142.84, 'you already hold, on a spot account.'))),
    ('bp-01-introduction', 154, 163, ((154.72, 'and refills orders for you.'), (155.69, 'You start with some cash and some'), (158.38, 'coin, so there is something to buy'), (160.28, 'with and something to sell.'), (162.17, 'A grid bot places waiting buy orders'))),
    ('bp-01-introduction', 163, 174, ((163.3, 'A grid bot places waiting buy orders'), (164.19, 'on lines below the current price'), (166.61, 'and sell orders on lines above it,'), (168.42, 'inside a top and a bottom you choose.'), (171.49, 'The space between your top and'), (172.05, 'your bottom is called the range.'))),
    ('bp-01-introduction', 176, 184, ((176.3, 'The sells need some coin, so a grid'), (176.88, 'starts with part cash and part'), (178.83, 'coin, and that is a description,'), (180.78, 'not advice about what to hold.'), (183.8, 'A limit order is an order'))),
    ('bp-01-introduction', 233, 246, ((234.36, "The chart is bitcoin's real daily closing"), (237.79, 'prices from 19 July to 16 October 2023.'), (241.86, 'Every closing price in this window'), (243.76, 'stayed between those two lines.'), (245.8, 'Six gaps of about 900 dollars each sit'))),
    ('bp-01-introduction', 286, 295, ((286.3, 'After a fill, the bot places'), (287.07, 'the opposite order one rung up or down.'), (289.84, 'A buy fill gets a sell one rung higher.'), (292.41, 'A sell fill gets a buy one rung lower.'), (294.8, 'You still write the stop, and'))),
    ('bp-01-introduction', 327, 338, ((327.3, 'One buy at a lower line and the later'), (328.24, 'sell of that same coin is one pair.'), (330.84, 'On these daily closing prices, the July'), (333.86, 'to October example window finished only'), (336.13, 'three pairs, each a buy and a sell'), (337.8, 'on lines next to each other.'))),
    ('bp-01-introduction', 338, 347, ((338.3, 'on lines next to each other.'), (340.74, 'The sell line is higher, so the cash'), (342.5, 'that comes back is more than'), (344.35, 'the cash that left, before the fee.'), (345.74, 'A fee is what the exchange'))),
    ('bp-01-introduction', 393, 407, ((393.3, 'This candle is 19 July 2023.'), (397.14, 'The high, the low, and'), (398.47, 'the closing price are labelled.'), (401.35, "The example is Bitcoin's public"), (403.05, 'daily price in US dollars.'), (405.23, 'From 19 July 2023 to 16 October'))),
    ('bp-01-introduction', 476, 484, ((476.3, 'In this example a buy waiting at'), (478.53, 'the lower of these two lines was reached'), (481.5, 'on 17 August 2023, and the sell one line'))),
    ('bp-01-introduction', 613, 627, ((613.3, 'EXAMPLE, made up: three'), (613.6, 'buys fill on the way down.'), (615.64, 'One hundredth at twenty-seven'), (618.0, 'thousand, six hundred and thirty'), (620.44, 'costs 276 dollars 30.'), (620.74, 'One hundredth at 26,730 is 267 dollars 30.'))),
    ('bp-01-introduction', 630, 646, ((630.88, 'EXAMPLE  25,830  →  258.30.'), (637.41, 'Together that is 801 dollars 90.'), (640.82, 'Three buys of 0.01 is 0.03 bitcoin.'), (645.8, 'A little below the range, at'))),
    ('bp-01-introduction', 646, 656, ((646.3, 'A little below the range, at'), (648.13, 'a made-up price of 24,000,'), (649.78, 'that coin is worth 720 dollars.'), (652.77, 'You are down 81 dollars 90'), (654.39, 'before fees, and the loss keeps'), (655.8, 'growing until your stop acts.'))),
    ('bp-01-introduction', 656, 669, ((656.33, 'growing until your stop acts.'), (659.55, 'A common mistake is thinking'), (661.11, 'the bot predicts the price.'), (663.11, 'It does not.'), (663.41, 'It only waits.'), (665.58, 'Another mistake is starting'), (667.09, 'with no written stop.'), (668.67, 'There is no promise'))),
    ('bp-01-introduction', 787, 822, ((787.3, 'Paper practice comes in Lesson'), (788.86, '7, and real money only after'), (790.47, 'your written graduation rule.'), (793.15, 'A graduation rule is the written'), (794.82, 'test you pass on paper first.'), (797.07, 'You draw the idea.'), (798.6, 'If a screen appears later, it'), (800.39, 'should be a copy of the page,'), (802.36, 'and only on paper or demo.'), (804.86, 'Bring a notebook, and no secrets: no'), (807.44, 'seed phrase, private key or API secret.'), (807.74, 'A seed phrase or private key is'), (813.05, 'the master password to a crypto wallet.'), (815.91, 'An API secret is a key that lets'), (818.17, 'an app place trades on your account,'), (820.68, 'and sometimes move money out of it.'))),
    ('bp-01-introduction', 837, 849, ((837.3, 'A grid bot places waiting buys below'), (839.58, 'the current price and waiting sells'), (841.45, 'above it, inside a range you choose.'), (845.02, 'A finished pair buys'), (845.86, 'lower and sells higher.'), (847.61, 'The fees come out of what the pair makes.'))),
    ('bp-02-what-you-need', 58, 66, ((58.83, 'a seven-item checklist on paper.'), (61.58, 'You will keep every secret off that page.'), (64.88, 'You will mark the page Example so'))),
    ('bp-02-what-you-need', 208, 218, ((208.64, 'The rule has to say: if a daily closing'), (210.72, 'price finishes outside the range'), (213.62, 'and the next daily closing price'), (215.37, 'is still outside, the example is over.'))),
    ('bp-02-what-you-need', 252, 270, ((252.33, 'For this course the prices are the July'), (256.02, 'to October example window, the public'), (258.58, 'bitcoin closing prices from 19 July'), (261.89, 'to 16 October 2023, so you buy the base,'), (264.53, 'bitcoin, with the quote, US dollars,'), (267.76, 'and that row is labelled BTC/USD.'))),
    ('bp-02-what-you-need', 273, 284, ((273.3, 'We price in US dollars.'), (274.84, 'Your exchange may charge fees'), (276.59, 'in Australian dollars, so'), (278.07, 'keep each in its own column.'), (278.37, 'If a fee sumis in'), (281.36, 'Australian dollars, that sum goes'), (283.8, 'on its own line, labelled BTC/AUD.'))),
    ('bp-02-what-you-need', 284, 294, ((284.3, 'on its own line, labelled BTC/AUD.'), (287.08, 'Do not put a US dollar price and'), (289.3, 'an Australian dollar fee on the same row.'), (292.55, 'Range is the top line and the bottom line.'))),
    ('bp-02-what-you-need', 294, 306, ((294.3, 'Range is the top line and the bottom line.'), (295.89, 'In the July to October example window'), (300.87, 'those lines are 24,930 and 30,331.'), (304.58, 'Both figures are Example.'))),
    ('bp-02-what-you-need', 348, 358, ((348.58, 'A deposit is crypto or Australian dollars'), (350.92, 'you send into an account at an exchange.'), (353.11, 'An exchange in Australia asks who'), (355.96, 'you are before you can deposit.'), (357.8, 'That check is required by Australian'))),
    ('bp-02-what-you-need', 406, 414, ((406.3, 'crypto for you need an ASIC licence,'), (407.75, 'with a transition period to October'), (410.69, '2027 for platforms already operating.'), (413.8, 'Check ASIC for the current position.'))),
    ('bp-02-what-you-need', 500, 510, ((500.3, 'In the lesson 1 example, 900 divided'), (503.9, 'by 27,630 is about 3.3 percent, well'), (507.85, 'above 0.2 percent.'), (509.8, 'Lesson 5 is where you test'))),
    ('bp-02-what-you-need', 517, 528, ((517.3, 'A stablecoin is a coin built'), (518.7, 'to stay worth about one US dollar.'), (521.12, 'It can still lose that value.'), (523.21, 'If your pair is priced in a stablecoin,'), (525.66, 'every fill trades one coin for another,'), (527.8, 'so every fill is a swap.'))),
    ('bp-02-what-you-need', 586, 600, ((586.3, 'and a yes or no for the rules.'), (588.24, 'The Australian dollar value'), (589.47, 'column is the one exception.'), (591.56, 'It is for your tax records.'), (593.59, "Download your exchange's transaction"), (595.69, 'history at least every three months.'), (598.12, 'Keep those records'), (599.13, 'for at least five years.'))),
    ('bp-02-what-you-need', 600, 612, ((600.3, 'for at least five years.'), (600.82, 'This is general information,'), (602.6, 'not tax advice.'), (604.0, 'Leave two columns blank for now.'), (606.21, 'One is for the fees.'), (607.89, 'One is for whether you followed the rule.'), (609.04, 'You fill those later.'), (610.32, 'You do not fill them with a hope.'))),
    ('bp-03-what-is-a-grid-bot', 107, 118, ((107.84, 'and the bottom line.'), (109.11, 'On the shared Example the bottom line'), (113.34, 'is 24,930 and the top line is 30,331.'), (117.8, 'A daily close is the last'))),
    ('bp-03-what-is-a-grid-bot', 120, 130, ((120.72, 'This lesson uses the end of each'), (123.04, "UTC day, the world's standard"), (123.34, 'clock, which is 1lam Sydney time'), (127.5, 'in daylight saving, 10am otherwise.'))),
    ('bp-03-what-is-a-grid-bot', 216, 231, ((216.3, 'Lesson 1 placed buys below the current'), (217.83, 'price and sells above the current price.'), (220.72, 'This lesson also draws a middle'), (223.16, 'line at 27,630, and it marks rungs'), (225.69, 'below that middle as buy levels'), (228.41, 'and rungs above it as sell levels.'), (230.8, 'Those two rules are'))),
    ('bp-03-what-is-a-grid-bot', 234, 247, ((234.3, 'On 18 August 2023 the close was'), (237.29, '26,050, which is below the middle.'), (241.13, 'A rung such as 26,730 is above that close,'), (244.58, 'so lesson 1 would call it a sell.'))),
    ('bp-03-what-is-a-grid-bot', 264, 275, ((264.3, 'The opening orders on this Example page'), (267.0, 'were set from the middle of the range,'), (269.94, '27,630, not from the 18 August price.'), (273.89, 'A cross is the price line touching a rung.'))),
    ('bp-03-what-is-a-grid-bot', 303, 313, ((303.32, 'On 18 August 2023 the Example'), (308.06, 'close was 26,050.'), (308.36, 'The close was below'), (310.45, 'the middle, so that day sits'), (311.75, 'on the buy side of this page.'))),
    ('bp-03-what-is-a-grid-bot', 313, 322, ((313.78, 'Below the middle is where buy levels wait.'), (316.55, 'Above the middle is where'), (317.83, 'sell levels wait.'), (319.4, 'The date does not by itself make a fill.'), (321.8, 'From 19 July 2023 to 16 October'))),
    ('bp-03-what-is-a-grid-bot', 322, 343, ((322.37, 'From 19 July 2023 to 16 October'), (329.15, '2023 the Example path stayed'), (332.76, 'between 24,930 and 30,331.'), (335.5, 'The daily close crossed the middle ten'), (337.4, 'times and still finished inside the range.'), (340.22, 'That path is the picture'), (341.43, 'next to the ladder.'), (342.8, 'It is marked Example.'))),
    ('bp-03-what-is-a-grid-bot', 390, 403, ((390.3, 'hundred and thirty times 0.01'), (392.32, 'is 267 dollars and 30 cents.'), (395.09, 'That is the coin size times the buy price.'), (399.23, 'The Example sell level'), (401.32, 'one gap higher is 27,630.'), (401.62, 'Twenty-seven thousand six'))),
    ('bp-03-what-is-a-grid-bot', 404, 414, ((404.3, 'Twenty-seven thousand six'), (405.93, 'hundred and thirty times 0.01'), (408.96, 'is 276 dollars and 30 cents.'), (411.72, 'That is the coin size'), (412.94, 'times the sell price.'))),
    ('bp-03-what-is-a-grid-bot', 415, 430, ((415.3, 'Two hundred and seventy-six dollars'), (418.3, 'and 30 cents minus 267 dollars'), (420.95, 'and 30 cents is 9 dollars.'), (423.28, 'Nine dollars is the same gross'), (425.24, 'you got from gap times coin size.'), (428.04, 'The locked fee on this same Example'), (429.8, 'pair is 0.1 percent of each side.'))),
    ('bp-03-what-is-a-grid-bot', 433, 442, ((433.3, 'The fee on the buy is about 27 cents.'), (435.96, 'The fee on the sell is about 28 cents.'), (438.49, 'Together that is about 54 cents in total.'), (441.77, 'Nine dollars minus about'))),
    ('bp-03-what-is-a-grid-bot', 448, 460, ((448.3, 'That net is still not money you made.'), (449.21, 'It is the teaching sum only if both orders'), (451.8, 'fill and the fee is that Example cost.'), (454.6, 'Mark every one of those figures Example.'), (457.31, 'A cross at the buy line is not this trade.'), (457.61, 'A fillis the order actually trading.'))),
    ('bp-03-what-is-a-grid-bot', 475, 484, ((475.3, 'Inventory is how much coin'), (475.67, 'you hold against how much cash.'), (477.91, 'After the Example buy fills, you hold'), (480.12, 'a little more coin and a little less cash.'), (482.98, 'A sell can be written one rung higher.'))),
    ('bp-03-what-is-a-grid-bot', 588, 602, ((588.35, 'above it, so the stop was confirmed'), (590.3, 'then, not by looking back later.'), (592.57, 'On the way up, the sells can'), (594.12, 'fill and the page can sit'), (595.59, 'in cash while the price rises.'), (597.94, 'A fall through the bottom'), (599.11, 'would leave you holding coin.'), (599.7, 'You write the stop before you start.'))),
    ('bp-03-what-is-a-grid-bot', 608, 617, ((608.3, 'Take one more Example, still on paper.'), (609.53, 'Price steps down through two buy levels.'), (613.39, 'The first buy is at 26,730.'), (616.12, 'Times 0.01, that is 267 dollars and'))),
    ('bp-03-what-is-a-grid-bot', 617, 629, ((617.3, 'Times 0.01, that is 267 dollars and'), (619.58, '30 cents of cash swapped for coin.'), (624.03, 'The second buy is at 25,830.'), (624.33, 'Times 0.01, that is'), (624.63, '258 dollars and 30 cents.'))),
    ('bp-03-what-is-a-grid-bot', 633, 644, ((633.3, 'Add them.'), (633.85, 'Two hundred and sixty-seven dollars'), (637.55, 'and 30 cents plus 258 dollars and'), (640.16, '30 cents is 525 dollars and 60 cents.'), (643.8, 'That is the cash used for 0.02 coin.'))),
    ('bp-03-what-is-a-grid-bot', 679, 691, ((679.3, 'times 0.01, which is 9 dollars'), (681.5, 'gross on that one pair.'), (684.34, 'The other 0.01 coin is still held.'), (687.5, 'One pair is complete.'), (687.79, 'The other coin is still held.'), (690.8, 'Waiting is not a second pair.'))),
    ('bp-03-what-is-a-grid-bot', 691, 703, ((691.3, 'Waiting is not a second pair.'), (693.43, 'Mark the 9 dollars Example.'), (695.55, 'Do not call it money you made.'), (697.62, 'The fee is not in the 9, and the price'), (699.39, 'may never reach the higher sell.'), (699.69, 'Here is the cycle, one step at a time.'))),
    ('bp-03-what-is-a-grid-bot', 710, 718, ((710.3, 'A sell can be written one rung higher.'), (711.5, 'Price steps up and that sell can fill.'), (713.93, 'You hold less coin and more cash.'), (716.23, 'A buy can be written one rung lower.'), (717.8, 'That is one completed pair'))),
    ('bp-03-what-is-a-grid-bot', 719, 731, ((719.3, 'That is one completed pair'), (720.17, 'only if both orders traded.'), (722.4, 'On the Example daily closes from July'), (725.36, 'to October 2023, a one-step cycle'), (727.78, 'of that kind finished only three times.'), (730.8, 'Those three pairs are 26,730'))),
    ('bp-03-what-is-a-grid-bot', 774.5, 788, ((774.6, 'Check yourself.'), (776.4, 'A limit order.'), (778.4, 'It waits at a price.'), (783.0, 'The answer is a waiting order.'))),
    ('bp-02-what-you-need', 43.0, 48.0, ((43.5, 'A gap is the space between lines.'),)),
    ('bp-02-what-you-need', 94.0, 98.0, ((95.0, 'No secrets on the page.'),)),
    ('bp-02-what-you-need', 128.0, 133.0, ((129.0, 'Levels are the rungs of a ladder.'),)),
    ('bp-02-what-you-need', 147.0, 151.0, ((148.0, 'A wallet holds the crypto.'),)),
    ('bp-02-what-you-need', 163.0, 169.0, ((164.0, 'An API secret can move money.'),)),
    ('bp-02-what-you-need', 174.0, 180.5, ((175.0, 'A public price is not your account.'),)),
    ('bp-02-what-you-need', 222.0, 227.0, ((223.0, 'The screen is the exchange.'),)),
    ('bp-02-what-you-need', 240.0, 247.0, ((241.0, 'Example is a past price for practice.'),)),
    ('bp-02-what-you-need', 614.0, 628.0, ((619.0, 'A message that asks for a secret.'), (625.0, 'Treat that message as a scam.'),)),
    ('bp-02-what-you-need', 640.0, 646.0, ((641.0, 'Name the pair, range, gaps, stop.'),)),
    ('bp-03-what-is-a-grid-bot', 808, 821, ((808.3, 'pretend money, draw the top'), (809.94, '30,331 and the bottom 24,930.'), (811.94, 'Mark the middle 27,630.'), (815.38, 'Put three buy levels below it'), (817.27, 'and three sell levels above it.'), (819.33, 'Write one stop sentence.'), (820.8, 'Do not send an order from this lesson.'))),
    ('bp-01-introduction', 27.6, 32, ((28, 'Public prices, marked Example.'),)),
    ('bp-01-introduction', 51.6, 55, ((52, 'Education, under written rules.'),)),
    ('bp-01-introduction', 75.6, 82, ((76, 'Coin is what you still hold.'),)),
    ('bp-01-introduction', 190.6, 195, ((191, 'An order does not chase price.'),)),
    ('bp-01-introduction', 214.6, 218, ((215, 'The chart is the real past path.'),)),
    ('bp-01-introduction', 274.6, 280, ((275, 'A buy fill adds coin.'),)),
    ('bp-01-introduction', 322.6, 326, ((323, 'Price can reverse inside the range.'),)),
    ('bp-01-introduction', 367.6, 374.5, ((368, 'The day ends on the UTC clock.'),)),
    ('bp-01-introduction', 433.6, 440, ((434, 'The low and the high are the lines.'),)),
    ('bp-01-introduction', 459.6, 463, ((460, 'Coin is still held out the bottom.'),)),
    ('bp-01-introduction', 513.6, 520, ((514, 'Out the bottom, the coin is held.'),)),
    ('bp-01-introduction', 574.1, 584, ((574.5, 'A teaching rule, not a forecast.'), (581.5, 'The stop says when you stop.'),)),
    ('bp-01-introduction', 626.6, 630, ((627, 'One hundredth is 267.30.'),)),
    ('bp-01-introduction', 717.6, 723, ((718, 'Next is a checklist on paper.'),)),
    ('bp-01-introduction', 729.6, 737, ((730, 'You stop the bot and follow the rule.'), (736, 'Why start with some coin?'),)),
    ('bp-01-introduction', 750.6, 754, ((751, 'The two fees come out first.'),)),
    ('bp-01-introduction', 760.6, 768, ((761, 'You stop the bot by hand.'), (767, 'Write the top, bottom, and gap.'),)),
    ('bp-01-introduction', 774.6, 780, ((775, 'Two closes outside, and you stop.'),)),
    ('bp-03-what-is-a-grid-bot', 55.6, 60, ((56, 'A market order trades at once.'),)),
    ('bp-03-what-is-a-grid-bot', 101.6, 106, ((102, 'A gap is the space between levels.'),)),
    ('bp-03-what-is-a-grid-bot', 166.6, 171, ((167, 'Buys below. Sells above.'),)),
    ('bp-03-what-is-a-grid-bot', 209.6, 215, ((210, 'Levels are not live orders.'),)),
    ('bp-03-what-is-a-grid-bot', 252.6, 256.5, ((253, '26,730 stays below 27,630.'),)),
    ('bp-03-what-is-a-grid-bot', 280.6, 287, ((281, 'A touch is not a fill.'),)),
    ('bp-03-what-is-a-grid-bot', 293.6, 299, ((294, 'Ten crosses, not ten fills.'),)),
    ('bp-03-what-is-a-grid-bot', 367.6, 372, ((368, 'The 9 is not a result.'),)),
    ('bp-03-what-is-a-grid-bot', 385.6, 390, ((386, 'One gap under is 26,730.'),)),
    ('bp-03-what-is-a-grid-bot', 495.6, 500, ((496, 'Waiting is not a finished pair.'),)),
    ('bp-03-what-is-a-grid-bot', 504.6, 509, ((505, 'A count you can point at.'),)),
    ('bp-03-what-is-a-grid-bot', 854.6, 859, ((855, 'When price left, that picture ended.'),)),

)


def _clean(phrase: str) -> str:
    low = phrase.lower()
    if "promise" in low or "money you made" in low or "earns" in low:
        return "Not a forecast."
    text = phrase.strip().rstrip(",").strip()
    if len(text) > 36:
        text = text[:36].rsplit(" ", 1)[0]
    if not text.endswith("."):
        text += "."
    return text


def _hit(lesson: str, now: float):
    for name, start, end, beats in WINDOWS:
        if name == lesson and start <= now < end:
            shown = [(t, p) for t, p in beats if t <= now + 0.05]
            if not shown:
                shown = [beats[0]]
            return shown
    return None


def paint(ui, draw, lesson: str, now: float) -> None:
    if lesson == "bp-02-what-you-need" and 528 <= now < 620:
        return
    if lesson == "bp-01-introduction" and 787 <= now < 831:
        return
    if lesson == "bp-03-what-is-a-grid-bot" and 731 <= now < 774.5:
        return
    shown = _hit(lesson, now)
    if not shown:
        return
    # One new label, low enough to sit under the figure and inside the measured band.
    label = _clean(shown[-1][1])
    # The roadmap boxes already fill y=652. Keep this label above them.
    low = 200 if "forecast" in label.lower() or label.startswith("The stop says") else 652
    draw.text((200, low), label, font=ui.font(28), fill=ui.WHITE)
    draw.line([(200, low + 32), (520, low + 32)], fill=ui.CYAN, width=4)
