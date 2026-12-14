"""Pictures that change on the spoken beat inside every hold window.

Each beat adds a new drawn shape. Nothing here loops back to an earlier beat.
"""

from __future__ import annotations

WINDOWS = (
    ('bp-01-introduction', 22, 33, 'Money you put in can be lost.', ((22.4, 'Past performance is not a reliable'), (23.89, 'indicator of future results.'), (27.04, 'The prices are public historical prices'), (29.03, 'at the end of each day, marked Example.'), (32.34, 'No order is sent from this lesson.'))),
    ('bp-01-introduction', 47, 56, 'Plan, test, and check under written rules.', ((47.4, 'You will know how to plan one, test it'), (48.67, 'on paper, run it, check it, and change'), (51.07, 'the capital you give to bots only'), (52.76, 'under written risk rules.'), (54.85, 'This is education, not'), (55.7, 'a promise of results.'))),
    ('bp-01-introduction', 70, 83, 'A one-way run leaves the grid with nothing to do.', ((70.4, 'When price runs one way and stays'), (71.08, 'there, the grid has nothing left to do.'), (73.95, 'And if price falls through'), (75.5, 'the bottom, coin means the crypto'), (77.08, 'itself, and you are left holding'), (79.15, 'the coin, and it is worth less.'), (81.56, 'By the end you will know'), (82.7, 'what a grid bot places.'))),
    ('bp-01-introduction', 109, 119, 'An exchange swaps dollars and crypto.', ((109.45, 'An exchange is the website or app where'), (109.91, 'you swap Australian dollars for crypto,'), (111.91, 'and crypto back to dollars.'), (114.43, 'This course does not name one,'), (116.35, 'and it does not send an order.'), (118.53, 'Cash is money you can spend.'))),
    ('bp-01-introduction', 119, 132, 'Cash is currency you can use', ((119.4, 'Cash is money you can spend.'), (120.5, 'Here that means dollars, or'), (122.6, 'a stablecoin, a crypto coin'), (124.01, 'built to stay at one US dollar.'), (126.44, 'We treat it like cash in this lesson,'), (128.51, 'but it can drop below a dollar.'), (130.67, 'Coin is the crypto, such as bitcoin.'))),
    ('bp-01-introduction', 135, 147, 'An order is an instruction to buy or sell.', ((135.4, 'An order is an instruction to buy or sell.'), (135.8, 'A buy order swaps cash for coin.'), (136.2, 'A sell order swaps coin back'), (141.05, 'to cash, and you can only sell coin'), (142.84, 'you already hold, on a spot account.'), (144.37, 'A spot account is the normal'), (146.04, 'account on an exchange.'))),
    ('bp-01-introduction', 154, 163, 'A bot places and refills the orders', ((154.72, 'and refills orders for you.'), (155.69, 'You start with some cash and some'), (158.38, 'coin, so there is something to buy'), (160.28, 'with and something to sell.'), (162.17, 'A grid bot places waiting buy orders'))),
    ('bp-01-introduction', 176, 185, 'The sells need coin already in the account.', ((176.4, 'The sells need some coin, so a grid'), (176.88, 'starts with part cash and part'), (178.83, 'coin, and that is a description,'), (180.78, 'not advice about what to hold.'), (183.94, 'A limit order is an order'), (184.7, 'that waits at a price you choose.'))),
    ('bp-01-introduction', 185, 196, 'A limit order waits at a price you choose.', ((185.4, 'that waits at a price you choose.'), (187.49, 'It does not chase the price.'), (189.47, 'Chasing the price would mean'), (191.04, 'moving the order to follow'), (192.49, 'wherever the price has gone.'), (195.2, 'An order fills when the price reaches'))),
    ('bp-01-introduction', 210, 219, 'The ladder is the picture of waiting.', ((210.4, 'The gap is the space between two rungs.'), (212.61, 'The ladder is the analogy, and the chart'), (214.73, 'beside it is the real past path.'), (217.91, 'The range is the top rung'), (218.7, 'and the bottom rung.'))),
    ('bp-01-introduction', 269, 281, 'Buys sit under the price you see now.', ((269.4, 'Buy orders wait on lines'), (269.93, 'below the current price.'), (271.81, 'Sell orders wait on lines above it.'), (274.24, 'Each fill changes what you hold: a buy'), (276.74, 'fill adds coin, and a sell fill adds cash.'), (279.93, 'You choose the range,'), (280.7, 'the gaps and the money.'))),
    ('bp-01-introduction', 286, 296, 'After a fill, the bot places the opposite order.', ((286.4, 'After a fill, the bot places'), (287.07, 'the opposite order one rung up or down.'), (289.84, 'A buy fill gets a sell one rung higher.'), (292.41, 'A sell fill gets a buy one rung lower.'), (294.91, 'You still write the stop, and'))),
    ('bp-01-introduction', 318, 327, 'A market stall buys a little cheaper and sells a little dearer.', ((318.4, 'A grid can do that while price'), (318.8, 'bounces inside the range.'), (320.91, 'A bounce means price moves down and back'), (323.11, 'up, or up and back down, and stays inside.'), (326.0, 'One buy at a lower line and the later'))),
    ('bp-01-introduction', 327, 347, 'One buy and the later sell of that coin is one pair.', ((327.4, 'One buy at a lower line and the later'), (328.24, 'sell of that same coin is one pair.'), (330.84, 'On these daily closing prices, the July'), (333.86, 'to October example window finished only'), (336.13, 'three pairs, each a buy and a sell'), (338.21, 'on lines next to each other.'), (340.74, 'The sell line is higher, so the cash'), (342.5, 'that comes back is more than'))),
    ('bp-01-introduction', 347, 356, 'A fee is what the exchange charges on a fill.', ((347.4, 'A fee is what the exchange'), (347.8, 'charges when an order fills.'), (349.77, 'The fees come out of what the pair makes.'), (351.87, 'If the fees are larger than'), (353.37, 'that, the pair keeps nothing.'), (355.17, 'This is not a promise.'))),
    ('bp-01-introduction', 362, 375, 'The day ends on the UTC clock', ((362.4, 'The daily closing price'), (363.03, 'is the last price of the day.'), (365.06, 'Crypto trades all day, so'), (366.0, 'the day is cut at a set time.'), (368.79, 'This lesson uses the end of each'), (371.11, "UTC day, the world's standard"), (373.25, 'clock, which is 1lam Sydney time'), (373.65, 'clock, which is 11am Sydney time'))),
    ('bp-01-introduction', 389, 407, 'The high, the low, and the close.', ((389.56, 'Here we only need the high,'), (391.35, 'the low and the closing price.'), (393.2, 'This candle is 19 July 2023.'), (393.6, 'The high, the low, and'), (398.47, 'the closing price are labelled.'), (401.35, "The example is Bitcoin's public"), (403.05, 'daily price in US dollars.'), (405.23, 'From 19 July 2023 to 16 October'))),
    ('bp-01-introduction', 428, 441, 'Worked check: the window, the low, and the high.', ((428.4, 'Worked check: 19 July'), (429.83, '2023 to 16 October 2023.'), (433.68, 'The low is the bottom line.'), (435.66, 'The high is the top line.'), (437.4, 'Nothing on this card is an order.'), (440.21, 'Those 28 crossings, each time the price'))),
    ('bp-01-introduction', 476, 489, 'One hundredth of a coin, worked in the open.', ((476.4, 'In this example a buy waiting at'), (478.53, 'the lower of these two lines was reached'), (481.5, 'on 17 August 2023, and the sell one line'), (484.69, 'above was reached on 29 August 2023.'), (486.84, 'First the gap, then the two fees,'))),
    ('bp-01-introduction', 507, 521, 'One hundredth of a coin, worked in the open.', ((507.4, 'That is about 8 dollars 46'), (508.57, 'after fees, for one small pair.'), (511.18, 'It happens only if the price comes'), (513.07, 'back up through the sell line.'), (514.85, 'If the price leaves through'), (516.65, 'the bottom, you still hold the coin,'), (519.0, 'and the pair never finishes.'), (520.13, 'This card is not money you made.'))),
    ('bp-01-introduction', 568, 585, 'This course uses two daily closes.', ((568.4, "A bot's automatic stop is a price"), (569.18, 'that can fire during the day.'), (571.39, 'This course uses the two daily'), (573.13, 'closing prices, unless your written'), (575.21, 'plan says you turned on a price stop.'), (577.74, 'This is a teaching rule,'), (579.09, 'not a recommendation.'), (581.05, 'The stop is your written rule'))),
    ('bp-01-introduction', 609, 630, 'Three buys on the way down, one hundredth each.', ((609.4, 'The bot does not decide the stop'), (609.95, 'unless you turned that setting on.'), (612.12, 'EXAMPLE, made up: three'), (613.55, 'buys fill on the way down.'), (615.64, 'One hundredth at twenty-seven'), (618.0, 'thousand, six hundred and thirty'), (620.44, 'costs 276 dollars 30.'), (620.84, 'One hundredth at 26,730 is 267 dollars 30.'))),
    ('bp-01-introduction', 630, 646, 'Three buys on the way down, one hundredth each.', ((630.88, 'One hundredth at 25,830 is 258 dollars 30.'), (637.41, 'Together that is 801 dollars 90.'), (640.82, 'Three buys of 0.01 is 0.03 bitcoin.'), (645.7, 'A little below the range, at'))),
    ('bp-01-introduction', 646, 669, 'A little below the range, the coin is worth less.', ((646.4, 'A little below the range, at'), (648.13, 'a made-up price of 24,000,'), (649.78, 'that coin is worth 720 dollars.'), (652.77, 'You are down 81 dollars 90'), (654.39, 'before fees, and the loss keeps'), (656.33, 'growing until your stop acts.'), (659.55, 'A common mistake is thinking'), (661.11, 'the bot predicts the price.'))),
    ('bp-01-introduction', 712, 724, 'The course is a sequence of steps.', ((712.4, 'Then scaling up under written rules.'), (713.53, 'Then an optional wrap-up of the spot page,'), (716.16, 'and what this course does not cover.'), (718.98, 'The next lesson is a checklist'), (720.37, 'you write on paper, before any screen.'), (723.32, 'In short: a grid waits, it buys lower'))),
    ('bp-01-introduction', 724, 738, 'Keep one sentence: a grid waits inside a bounce.', ((724.4, 'In short: a grid waits, it buys lower'), (725.8, 'and sells higher while price bounces,'), (727.99, 'the fees come out of what the pair'), (729.76, 'makes, and if a daily closing price'), (731.85, 'leaves and stays out, you stop the bot'), (734.4, 'and follow the rule you wrote.'), (736.98, 'Check yourself.'), (737.7, 'Why does a grid start with some'))),
    ('bp-01-introduction', 746, 755, 'Check: why is the net less than the gross?', ((746.4, 'In the example pair, why is the net about'), (748.09, '8 dollars 46 and not the full 9 dollars?'), (751.63, 'The two fees come out first.'), (754.1, 'Price closes above your top'))),
    ('bp-01-introduction', 769, 781, 'Your turn, on paper.', ((769.4, 'On paper, write the top and the bottom,'), (771.34, 'one gap, and the stop rule.'), (773.95, 'Say what you will do if a daily closing'), (776.13, 'price leaves the range and the next'), (778.09, 'closing price is still outside.'), (780.35, 'Pause the video and write'))),
    ('bp-01-introduction', 823, 832, 'Real money waits for a written test on paper.', ((823.4, 'Never share a seed phrase,'), (825.37, 'a private key or an API secret.'), (827.65, 'Nobody from this course will ask for one.'), (831.12, 'The pair, in the next lesson,'))),
    ('bp-02-what-you-need', 38, 49, 'Cash', ((38.4, 'Crypto is a digital coin, such as bitcoin.'), (40.69, 'A range is the top and the bottom,'), (42.86, 'a gap is the space between two lines,'), (45.45, 'and the step is how wide that gap is.'), (47.99, 'A stop is the rule for what you will'))),
    ('bp-02-what-you-need', 58, 71, 'By the end you fill in seven items on paper.', ((58.83, 'a seven-item checklist on paper.'), (61.58, 'You will keep every secret off that page.'), (64.88, 'You will mark the page Example so'), (66.72, 'nobody can read it as an order.'), (69.93, 'The seven items are: a notebook,'))),
    ('bp-02-what-you-need', 90, 99, 'The pair says which coin is bought, and which currency pays.', ((90.4, 'The pair names what you buy'), (90.8, 'and what you pay with.'), (92.39, 'Paper or a demo is learner'), (93.86, 'plates, or training wheels.'), (95.91, 'No secrets keeps the keys off the page.'), (98.7, 'The written stop is the action.'))),
    ('bp-02-what-you-need', 124, 134, 'Range, levels, and the gap.', ((124.4, 'or sell that can wait for a price.'), (126.19, 'Levels are the price lines where orders'), (128.55, 'wait, like the rungs of a ladder, and'), (130.86, 'a gap is the space between two of them.'), (133.46, 'A stop is the rule for what you will'))),
    ('bp-02-what-you-need', 143, 152, 'The figures from the first lesson are marked example', ((143.4, 'The figures from lesson 1 are'), (144.03, 'on the card, marked Example.'), (146.22, 'If you can only say one of the'), (147.9, 'three words, the page is missing a part.'), (151.27, 'A wallet is where your crypto is held.'))),
    ('bp-02-what-you-need', 158, 170, 'A private key can move your crypto.', ((158.4, 'A private key is a secret'), (158.8, 'that can move your crypto.'), (160.99, 'An API secret is a password that lets'), (163.75, 'a program place orders on an account,'), (166.44, 'and sometimes move money out of it.'), (169.13, 'You never type a seed phrase, a private'))),
    ('bp-02-what-you-need', 170, 181, 'Never type a secret onto this page.', ((170.4, 'You never type a seed phrase, a private'), (171.94, 'key, or an API secret onto this page.'), (175.26, 'The chart has no balance on it.'), (177.65, 'A public closing price'), (178.64, 'is not your account.'), (180.28, 'If a form asks for a secret,'))),
    ('bp-02-what-you-need', 219, 228, 'A notebook is what you can hold.', ((219.4, 'A page is the notebook you can hold.'), (221.22, 'An exchange is the app or website'), (222.9, 'where people buy and sell crypto.'), (225.68, 'The screen is the exchange.'), (227.32, 'Lesson 1 ended by asking'))),
    ('bp-02-what-you-need', 236, 247, "Write today's date, then the word example.", ((236.4, "Write today's date on the first line."), (237.91, 'Under it, write the word Example.'), (239.44, 'Example means a real past'), (241.61, 'price used for practice.'), (243.54, 'It is not an order and not a forecast.'), (246.7, 'Write the pair first.'))),
    ('bp-02-what-you-need', 247, 273, 'The base is bitcoin. The quote is US dollars.', ((247.4, 'Write the pair first.'), (248.6, 'The base is what you buy.'), (250.51, 'The quote is what you pay with.'), (252.33, 'For this course the prices are the July'), (256.02, 'to October example window, the public'), (258.58, 'bitcoin closing prices from 19 July'), (261.89, 'to 16 October 2023, so you buy the base,'), (264.53, 'bitcoin, with the quote, US dollars,'))),
    ('bp-02-what-you-need', 273, 294, 'US dollars and Australian dollars stay apart.', ((273.4, 'We price in US dollars.'), (274.84, 'Your exchange may charge fees'), (276.59, 'in Australian dollars, so'), (278.07, 'keep each in its own column.'), (279.71, 'If a fee sumis in'), (281.36, 'Australian dollars, that sum goes'), (284.01, 'on its own line, labelled BTC/AUD.'), (287.08, 'Do not put a US dollar price and'))),
    ('bp-02-what-you-need', 381, 391, 'AUSTRAC keeps a public register.', ((381.4, 'as a virtual asset service provider.'), (384.14, 'AUSTRAC keeps a public'), (385.41, 'register you can search.'), (387.26, 'Check that register before you sign up.'), (390.24, 'The register says the business is listed.'))),
    ('bp-02-what-you-need', 500, 517, 'The gap as a percent of the price.', ((500.4, 'In the lesson 1 example, 900 divided'), (503.9, 'by 27,630 is about 3.3 percent, well'), (507.85, 'above 0.2 percent.'), (510.41, 'Lesson 5 is where you test'), (512.22, 'a gap against this fee.'), (513.8, 'You do not pick a gap in this lesson.'), (516.7, 'A stablecoin is a coin built'))),
    ('bp-02-what-you-need', 517, 529, 'A stablecoin is built to stay near one US dollar.', ((517.4, 'A stablecoin is a coin built'), (518.7, 'to stay worth about one US dollar.'), (521.12, 'It can still lose that value.'), (523.21, 'If your pair is priced in a stablecoin,'), (525.66, 'every fill trades one coin for another,'), (528.2, 'so every fill is a swap.'))),
    ('bp-02-what-you-need', 615, 629, 'This course never asks you for a secret.', ((615.4, 'Nobody from this course will ask'), (616.83, 'for a seed phrase, a private'), (618.78, 'key, or an API secret.'), (620.72, 'If a message rushes you to send'), (622.69, 'crypto, or asks for one'), (624.35, 'of those, treat it as ascam.'), (624.83, 'It is not this course.'), (628.54, "ASIC's Moneysmart website is the public"))),
    ('bp-02-what-you-need', 637, 647, 'Read the notes out loud before you finish.', ((637.53, 'Now cover the chart and say your page'), (638.05, 'out loud: the pair, the range,'), (640.01, 'the gaps and the stop rule.'), (641.88, 'Name the pair, the range, the gaps,'), (644.44, 'and the stop rule, then stop.'), (646.09, 'If a word on it has not been defined,'))),
    ('bp-03-what-is-a-grid-bot', 50, 61, 'A limit order waits at a price you choose.', ((50.4, 'A limit order is an order'), (50.8, 'that waits at a price you choose.'), (53.03, 'A market order does not wait.'), (55.06, 'It buys or sells straight away, at'), (57.13, 'the prices people are already offering.'), (59.72, 'This lesson shows how those'), (60.7, 'waiting orders sit on a page.'))),
    ('bp-03-what-is-a-grid-bot', 97, 107, 'A rung is one price line.', ((97.4, 'where an order waits.'), (99.45, 'The levels are those rungs.'), (101.11, 'A gap is the space between two levels.'), (103.84, 'The step is how wide that gap is.'), (106.13, 'The range is the top line'), (106.7, 'and the bottom line.'))),
    ('bp-03-what-is-a-grid-bot', 163, 172, 'The gap arithmetic is marked example', ((163.4, 'The middle level in'), (164.56, 'this Example is 27,630.'), (166.82, 'Buys wait below the middle.'), (168.68, 'Sells wait above the middle.'), (170.67, 'One gap of about 900'))),
    ('bp-03-what-is-a-grid-bot', 205, 216, 'The levels, one gap at a time.', ((205.4, 'The top line, 30,331, sits above that.'), (208.7, 'Those are levels.'), (210.08, 'They are not orders until'), (211.44, 'you write them, and this lesson'), (213.06, 'does not write a live order.'), (215.53, 'Lesson 1 placed buys below the current'))),
    ('bp-03-what-is-a-grid-bot', 264, 275, 'This page splits buys and sells at the middle.', ((264.4, 'The opening orders on this Example page'), (267.0, 'were set from the middle of the range,'), (269.94, '27,630, not from the 18 August price.'), (273.89, 'A cross is the price line touching a rung.'))),
    ('bp-03-what-is-a-grid-bot', 275, 288, 'A cross is the price touching a rung.', ((277.17, 'A cross is the price line touching a rung.'), (277.57, 'A fillis the order actually trading.'), (279.33, 'A ring on a teaching chart can'), (280.76, 'mean the price touched the rung.'), (282.96, 'A white square can mean an order traded.'), (285.4, 'Do not mix those marks.'), (287.3, 'On this Example chart the daily'))),
    ('bp-03-what-is-a-grid-bot', 362, 372, 'One hundredth of a coin, in prices.', ((362.4, 'A gap of about 900 times 0.01is 9.'), (366.49, 'That 9 is the gross difference'), (368.28, 'between a buy level and'), (369.85, 'the sell level one gap higher.'), (371.7, 'It is not a result.'))),
    ('bp-03-what-is-a-grid-bot', 382, 390, 'One hundredth of a coin, in prices.', ((382.4, 'The Example buy level one gap'), (384.63, 'under the middle is 26,730.'), (386.71, 'Twenty-six thousand seven'), (389.29, 'hundred and thirty times 0.01'))),
    ('bp-03-what-is-a-grid-bot', 390, 404, 'One hundredth of a coin, in prices.', ((390.4, 'hundred and thirty times 0.01'), (392.1, 'is 267 dollars and 30 cents.'), (395.09, 'That is the coin size times the buy price.'), (399.23, 'The Example sell level'), (401.32, 'one gap higher is 27,630.'), (403.35, 'Twenty-seven thousand six'))),
    ('bp-03-what-is-a-grid-bot', 404, 415, 'One hundredth of a coin, in prices.', ((404.4, 'Twenty-seven thousand six'), (405.93, 'hundred and thirty times 0.01'), (408.73, 'is 276 dollars and 30 cents.'), (411.72, 'That is the coin size'), (412.94, 'times the sell price.'), (414.68, 'Two hundred and seventy-six dollars'))),
    ('bp-03-what-is-a-grid-bot', 415, 433, 'One hundredth of a coin, in prices.', ((415.4, 'Two hundred and seventy-six dollars'), (418.3, 'and 30 cents minus 267 dollars'), (420.95, 'and 30 cents is 9 dollars.'), (423.28, 'Nine dollars is the same gross'), (425.24, 'you got from gap times coin size.'), (428.04, 'The locked fee on this same Example'), (430.15, 'pair is 0.1 percent of each side.'), (432.7, 'The fee on the buy is about 27 cents.'))),
    ('bp-03-what-is-a-grid-bot', 433, 442, 'One hundredth of a coin, in prices.', ((433.4, 'The fee on the buy is about 27 cents.'), (435.96, 'The fee on the sell is about 28 cents.'), (438.49, 'Together that is about 54 cents in total.'), (441.7, 'Nine dollars minus about'))),
    ('bp-03-what-is-a-grid-bot', 448, 463, 'Mark every one of those prices example.', ((448.61, 'That net is still not money you made.'), (449.21, 'It is the teaching sum only if both orders'), (451.8, 'fill and the fee is that Example cost.'), (454.6, 'Mark every one of those figures Example.'), (457.31, 'A cross at the buy line is not this trade.'), (459.93, 'A fillis the order actually trading.'), (462.56, 'This picture does not promise'))),
    ('bp-03-what-is-a-grid-bot', 475, 484, 'Inventory is coin held against cash.', ((475.4, 'Inventory is how much coin'), (475.8, 'you hold against how much cash.'), (477.91, 'After the Example buy fills, you hold'), (480.12, 'a little more coin and a little less cash.'), (482.98, 'A sell can be written one rung higher.'))),
    ('bp-03-what-is-a-grid-bot', 491, 501, 'One buy and the later sell of that coin is one pair.', ((491.4, 'of that same coin is one pair.'), (492.55, 'The pair is complete only'), (494.64, 'when both have filled.'), (496.25, 'Other buys can still be waiting.'), (497.42, 'Waiting is not a finished pair.'), (500.58, 'A fill only swaps cash and coin.'))),
    ('bp-03-what-is-a-grid-bot', 501, 510, 'A fill only swaps cash and coin', ((501.4, 'A fill only swaps cash and coin.'), (502.87, 'In hindsight, on this finished window,'), (505.03, 'that swap is a count you can point at.'), (507.58, 'It is not a forecast.'), (509.38, 'Whether you are ahead depends'))),
    ('bp-03-what-is-a-grid-bot', 515, 524, 'A bounce is nota result by itself.', ((515.4, 'This course does not say a bot earns'), (516.25, 'while the price moves back and forth.'), (518.74, 'That sentence would be a promise.'), (520.85, 'We do not make it.'), (523.28, 'The Example settings a program'))),
    ('bp-03-what-is-a-grid-bot', 549, 567, 'An API secret key can place trades.', ((549.4, 'A withdrawal permission is'), (550.62, 'the switch that lets an app'), (551.85, 'send money out of the account.'), (553.95, 'Leave that switch off.'), (555.64, 'This lesson still sends nothing.'), (557.79, 'A stop is the rule for what you will'), (559.77, 'do if a daily close finishes outside'), (562.2, 'the range and the next daily close'))),
    ('bp-03-what-is-a-grid-bot', 576, 602, 'This example ended past the upper line.', ((576.4, 'Thirty-three thousand and eighty-six'), (578.23, 'minus thirty thousand three hundred'), (580.49, 'and thirty-one is two thousand seven'), (582.35, 'hundred and fifty-five.'), (584.42, 'The close was above the top line.'), (586.82, "The next day's close was still"), (588.35, 'above it, so the stop was confirmed'), (590.3, 'then, not by looking back later.'))),
    ('bp-03-what-is-a-grid-bot', 608, 617, 'One more example, still on paper.', ((608.77, 'Take one more Example, still on paper.'), (609.53, 'Price steps down through two buy levels.'), (613.39, 'The first buy is at 26,730.'), (616.12, 'Times 0.01, that is 267 dollars and'))),
    ('bp-03-what-is-a-grid-bot', 617, 629, 'Two buys, still on paper.', ((617.4, 'Times 0.01, that is 267 dollars and'), (619.58, '30 cents of cash swapped for coin.'), (624.03, 'The second buy is at 25,830.'), (624.43, 'Times 0.01, that is'), (628.7, '258 dollars and 30 cents.'))),
    ('bp-03-what-is-a-grid-bot', 633, 644, 'Two buys, still on paper.', ((633.4, 'Add them.'), (633.85, 'Two hundred and sixty-seven dollars'), (637.55, 'and 30 cents plus 258 dollars and'), (640.16, '30 cents is 525 dollars and 60 cents.'), (643.7, 'That is the cash used for 0.02 coin.'))),
    ('bp-03-what-is-a-grid-bot', 679, 703, 'Gap times coin size is the gross on that one pair.', ((679.4, 'times 0.01, which is 9 dollars'), (681.5, 'gross on that one pair.'), (684.34, 'The other 0.01 coin is still held.'), (684.74, 'One pair is complete.'), (685.14, 'The other coin is still held.'), (691.18, 'Waiting is not a second pair.'), (693.43, 'Mark the 9 dollars Example.'), (695.55, 'Do not call it money you made.'))),
    ('bp-03-what-is-a-grid-bot', 710, 719, 'After that sell, a new buy can sit one rung lower.', ((710.4, 'A sell can be written one rung higher.'), (711.5, 'Price steps up and that sell can fill.'), (713.93, 'You hold less coin and more cash.'), (716.23, 'A buy can be written one rung lower.'), (718.47, 'That is one completed pair'))),
    ('bp-03-what-is-a-grid-bot', 732, 740, 'Three finished pairs in this window.', ((732.4, 'Those three pairs are 26,730'), (737.21, 'with 27,630, then 25,830 with 26,730,'))),
    ('bp-03-what-is-a-grid-bot', 775, 789, 'Check: a limit order waits at a price you choose.', ((776.41, 'Whatis a limit order?'), (777.83, 'The answer is: an order'), (778.91, 'that waits at a price you choose.'), (781.29, 'Which side of 27,630 is the buy side?'), (785.87, 'The answer is: below the middle.'), (787.93, 'How many gaps are there'), (788.7, 'between seven levels?'))),
    ('bp-03-what-is-a-grid-bot', 851, 860, 'Across is a touch. A fill is a trade.', ((852.03, 'A fillis a trade.'), (853.06, 'When the Example close left'), (854.83, 'the range in October,'), (855.78, 'that picture no longer applied.'), (858.63, 'Next lesson: Market regimes.'))),
)


LESSON = {
    "BP-01": "bp-01-introduction",
    "BP-02": "bp-02-what-you-need",
    "BP-03": "bp-03-what-is-a-grid-bot",
}


def _marks(beats, end):
    """Spoken beats, plus a second mark when one phrase would sit still past 7 seconds."""
    marks = []
    for index, (when, phrase) in enumerate(beats):
        marks.append((when, phrase, index, 0))
        nxt = beats[index + 1][0] if index + 1 < len(beats) else end
        if nxt - when > 7.2:
            marks.append((when + 6.2, phrase, index, 1))
    return marks


def _current(lesson, now):
    for name, start, end, headline, beats in WINDOWS:
        if name == lesson and start <= now < end:
            marks = _marks(beats, end)
            spoken = [mark for mark in marks if mark[0] <= now + 0.15]
            if not spoken:
                spoken = [marks[0]]
            return headline, spoken
    return None


def _label(phrase: str) -> str:
    low = phrase.lower()
    if "past performance" in low or "future results" in low:
        return "Past prices stay in the past."
    if "historical" in low or "end of each day" in low or "marked example" in low:
        return "Public daily closes."
    if "no order" in low:
        return "No order is sent."
    if "plan" in low or "paper" in low or "written" in low:
        return "Write it on paper."
    if "one way" in low or "nothing left" in low:
        return "The path leaves the band."
    if "falls through" in low or "holding" in low or "worth less" in low:
        return "Coin left in the account."
    if "by the end" in low or "what a grid" in low:
        return "Name what the bot places."
    if "exchange" in low or "swap" in low:
        return "Dollars and coin swap."
    if "does not name" in low or "does not send" in low:
        return "This page sends nothing."
    if "cash" in low or "dollar" in low or "stablecoin" in low:
        return "Cash can still fall."
    if "coin" in low and "bitcoin" in low:
        return "The coin is bitcoin."
    if "order" in low and "buy" in low:
        return "A buy swaps cash for coin."
    if "sell order" in low or "sell coin" in low:
        return "A sell needs coin you hold."
    if "spot" in low:
        return "A spot account."
    if "refill" in low or "something to buy" in low:
        return "Cash and coin to start."
    if "waiting buy" in low:
        return "Buys wait under the price."
    if "sells need" in low or "part cash" in low:
        return "Sells need coin already."
    if "limit" in low or "does not chase" in low or "follow" in low:
        return "The order stays on its line."
    if "fills when" in low:
        return "The price reaches the line."
    if "gap" in low or "rung" in low or "ladder" in low or "range is" in low:
        return "Top 30,331. Bottom 24,930."
    if "below the current" in low or "above it" in low or "adds coin" in low or "adds cash" in low:
        return "Buys under. Sells over."
    if "choose the range" in low:
        return "You choose the range."
    if "opposite" in low or "one rung higher" in low or "one rung lower" in low:
        return "A fill places the opposite order."
    if "bounce" in low or "stays inside" in low:
        return "Price bounces inside."
    if "one pair" in low or "three pairs" in low or "comes back" in low:
        return "One buy and a later sell."
    if "fee" in low or "keeps nothing" in low:
        return "A fee comes off the fill."
    if "closing price" in low or "utc" in low or "sydney" in low or "cut at" in low:
        return "The day ends on the UTC clock."
    if "high" in low or "low" in low or "candle" in low or "july" in low:
        return "High, low, and the close."
    if "worked check" in low or "bottom line" in low or "top line" in low or "not an order" in low or "crossings" in low:
        return "Low and high of the window."
    if "17 august" in low or "29 august" in low or "two fees" in low:
        return "17 August, then 29 August."
    if "8 dollars" in low or "comes" in low and "back" in low:
        return "About 8.46 after fees."
    if "leaves through" in low or "never finishes" in low:
        return "The pair never finishes."
    if "automatic stop" in low or "during the day" in low or "two daily" in low or "teaching rule" in low or "written rule" in low:
        return "Two daily closes."
    if "276" in low or "267" in low or "three" in low and "buys" in low:
        return "Three example buys."
    if "258" in low or "801" in low or "0.03" in low:
        return "Together 801.90."
    if "24,000" in low or "720" in low or "81 dollars" in low or "predicts" in low:
        return "801.90 minus 720.00."
    if "scaling" in low or "wrap-up" in low or "checklist" in low or "in short" in low:
        return "The next step on the path."
    if "fees come out" in low or "stop the bot" in low or "check yourself" in low or "some coin" in low:
        return "Buys lower. Sells higher."
    if "above your top" in low or "above the top" in low:
        return "The close is above the top."
    if "8 dollars 46" in low or "two fees come" in low:
        return "The fees come out first."
    if "on paper, write" in low or "stop rule" in low or "still outside" in low or "pause" in low:
        return "Write the stop on paper."
    if "seed" in low or "private key" in low or "api" in low or "next lesson" in low:
        return "Secrets stay off the page."
    if "digital coin" in low or "top and the bottom" in low or "how wide" in low:
        return "Range, gap, and stop."
    if "seven" in low or "notebook" in low or "secret" in low:
        return "Seven items on paper."
    if "pair names" in low or "learner" in low or "plates" in low:
        return "The pair, then a practice screen."
    if "levels are" in low or "space between" in low:
        return "Levels and one gap."
    if "lesson 1" in low or "missing a part" in low or "wallet" in low:
        return "Example marks a past price."
    if "private key" in low or "api secret" in low or "move money" in low:
        return "A key can move coin."
    if "never type" in low or "no balance" in low or "not your account" in low or "form asks" in low:
        return "The page stays blank."
    if "notebook you can" in low or "app or website" in low or "the screen" in low:
        return "The notebook is the plan."
    if "today" in low or "word example" in low or "not a forecast" in low or "pair first" in low:
        return "Date, then the word example."
    if "base" in low or "quote" in low or "october" in low or "us dollars" in low:
        return "Base bitcoin. Quote US dollars."
    if "australian" in low or "own column" in low or "own line" in low:
        return "US dollars and AUD stay apart."
    if "austrac" in low or "register" in low or "listed" in low:
        return "A public register."
    if "3.3" in low or "0.2" in low or "lesson 5" in low or "do not pick" in low:
        return "900 divided by 27,630."
    if "stablecoin" in low or "one coin for another" in low or "swap" in low:
        return "A stablecoin can still fall."
    if "scam" in low or "moneysmart" in low or "not this course" in low:
        return "Nobody here asks for a secret."
    if "out loud" in low or "name the pair" in low or "not been defined" in low:
        return "Name the pair and the stop."
    if "market order" in low or "straight away" in low or "already offering" in low:
        return "A market order does not wait."
    if "waiting orders sit" in low:
        return "Waiting orders on a page."
    if "step is how" in low or "bottom line" in low:
        return "A rung, a gap, the range."
    if "27,630" in low or "below the middle" in low or "above the middle" in low:
        return "Middle 27,630."
    if "30,331" in low or "not orders" in low or "live order" in low or "current" in low:
        return "Levels, not live orders."
    if "18 august" in low or "middle of the range" in low:
        return "Orders from the middle."
    if "touching" in low or "actually trading" in low or "ring" in low or "white square" in low or "mix those" in low:
        return "A touch is not a fill."
    if "times 0.01" in low or "gross" in low or "not a result" in low:
        return "900 times 0.01 is 9."
    if "26,730" in low:
        return "26,730 times 0.01."
    if "267 dollars" in low or "coin size times the buy" in low:
        return "267 dollars and 30 cents."
    if "27,630" in low or "276" in low or "sell price" in low:
        return "276 dollars and 30 cents."
    if "is 9 dollars" in low or "same gross" in low or "27 cents" in low or "0.1 percent" in low:
        return "The fees are about 54 cents."
    if "28 cents" in low or "54 cents" in low or "nine dollars minus" in low:
        return "About 8.46 left."
    if "example cost" in low or "mark every" in low or "not this trade" in low:
        return "Mark the figures example."
    if "inventory" in low or "more coin" in low or "one rung higher" in low:
        return "More coin, less cash."
    if "both have filled" in low or "still be waiting" in low or "finished pair" in low:
        return "Both fills make one pair."
    if "swaps cash" in low or "hindsight" in low or "not a forecast" in low or "ahead" in low:
        return "A fill swaps cash and coin."
    if "back and forth" in low or "promise" in low or "do not make" in low or "settings" in low:
        return "A bounce is not a result."
    if "withdrawal" in low or "switch" in low or "sends nothing" in low:
        return "Withdrawal stays off."
    if "stop is the rule" in low or "daily close" in low:
        return "Two closes outside."
    if "33,086" in low or "eighty-six" in low or "fifty-five" in low or "above the top" in low or "still" in low and "above" in low or "confirmed" in low:
        return "Close 33,086 is above."
    if "two buy" in low or "26,730" in low or "267 dollars and" in low:
        return "First buy 267.30."
    if "25,830" in low or "258 dollars" in low:
        return "Second buy 258.30."
    if "add them" in low or "525" in low or "0.02" in low:
        return "Together 525.60."
    if "other 0.01" in low or "one pair is complete" in low or "second pair" in low or "9 dollars example" in low or "money you made" in low:
        return "One pair. The other coin waits."
    if "price steps up" in low or "less coin" in low or "rung lower" in low or "completed pair" in low:
        return "Then a buy one rung lower."
    if "26,730" in low and "27,630" in low:
        return "Three finished pairs."
    if "what is a limit" in low or "below the middle" in low or "how many gaps" in low:
        return "Below the middle. Six gaps."
    if "fill is a trade" in low or "left the range" in low or "no longer" in low or "market regimes" in low:
        return "A cross is a touch."
    return "The next part of this line."


def _shape(ui, draw, index, sub, phrase):
    """A new filled shape for this beat. The slot is unique, so the frame changes."""
    col = index % 4
    row = 0 if index < 4 else 1
    cx = 300 + col * 400
    cy = 360 + row * 220 + sub * 30
    low = phrase.lower()
    if any(k in low for k in ("stop", "outside", "above the top", "above your top", "confirmed")):
        _stop_mini(ui, draw, cx, cy, up="above" in low)
        return
    if "fee" in low or "54" in low or "8.46" in low or "8 dollars" in low:
        draw.rectangle([cx - 120, cy - 30, cx + 120, cy + 30], outline=ui.CYAN, width=4)
        draw.rectangle([cx - 120, cy - 30, cx - 70, cy + 30], fill=ui.CYAN)
        return
    if "buy" in low and "sell" in low:
        draw.ellipse([cx - 140, cy - 20, cx - 60, cy + 60], fill=ui.WHITE)
        draw.ellipse([cx + 40, cy - 80, cx + 120, cy], fill=ui.CYAN)
        draw.line([(cx - 60, cy), (cx + 40, cy - 40)], fill=ui.WHITE, width=6)
        return
    if "touch" in low or "cross" in low:
        draw.line([(cx - 140, cy), (cx + 140, cy)], fill=ui.CYAN, width=6)
        draw.ellipse([cx - 28, cy - 28, cx + 28, cy + 28], outline=ui.WHITE, width=6)
        return
    if "cash" in low or "dollar" in low or "coin" in low:
        draw.ellipse([cx - 90, cy - 70, cx + 50, cy + 70], outline=ui.CYAN, width=6)
        draw.ellipse([cx - 20, cy - 70, cx + 120, cy + 70], outline=ui.WHITE, width=6)
        return
    # Default: a filled disc whose place is this beat, plus a pointer.
    draw.ellipse([cx - 90, cy - 90, cx + 90, cy + 90], fill=(0, 150, 185) if index % 2 == 0 else ui.WHITE)
    draw.polygon([(cx + 70, cy), (cx + 130, cy - 36), (cx + 130, cy + 36)], outline=ui.CYAN)
    if sub:
        draw.ellipse([cx - 28, cy - 28, cx + 28, cy + 28], outline=ui.NAVY, width=4)


def _stop_mini(ui, draw, cx, cy, up: bool) -> None:
    draw.line([(cx - 120, cy - 50), (cx + 120, cy - 50)], fill=ui.CYAN, width=4)
    draw.line([(cx - 120, cy + 40), (cx + 120, cy + 40)], fill=ui.WHITE, width=4)
    if up:
        draw.line([(cx - 80, cy + 20), (cx, cy - 90), (cx + 80, cy - 110)], fill=ui.WHITE, width=4)
        draw.ellipse([cx - 16, cy - 110, cx + 16, cy - 78], outline=ui.WHITE, width=4)
        draw.ellipse([cx + 64, cy - 130, cx + 96, cy - 98], outline=ui.CYAN, width=4)
    else:
        draw.line([(cx - 80, cy - 20), (cx - 20, cy + 70)], fill=ui.WHITE, width=4)
        draw.ellipse([cx - 10, cy + 78, cx + 30, cy + 118], outline=ui.WHITE, width=4)
        draw.ellipse([cx + 70, cy + 78, cx + 110, cy + 118], outline=ui.CYAN, width=4)


def _facts(ui, draw, lesson, now) -> None:
    lines = []
    if lesson == "bp-01-introduction" and 476 <= now < 521:
        lines = ["900 x 0.01 = 9", "Fees about 54.4 cents", "About 8.46 left"]
    elif lesson == "bp-01-introduction" and 609 <= now < 646:
        lines = ["27,630 x 0.01 = 276.30", "26,730 x 0.01 = 267.30", "25,830 x 0.01 = 258.30"]
    elif lesson == "bp-01-introduction" and 646 <= now < 669:
        lines = ["801.90 - 720.00 = -81.90"]
    elif lesson == "bp-02-what-you-need" and 500 <= now < 518:
        lines = ["900 divided by 27,630 is about 3.3%"]
    elif lesson == "bp-03-what-is-a-grid-bot" and 136 <= now < 171:
        lines = ["30,331 - 24,930 = 5,401", "5,401 divided by 6 is about 900"]
    if not lines:
        return
    ui._example_pill(draw, 1500, 200)
    y = 730
    for line in lines[:1]:
        draw.text((160, y), line, font=ui.font(32), fill=ui.WHITE)
        y += 40


def paint(ui, draw, lesson: str, now: float) -> bool:
    found = _current(lesson, now)
    if not found:
        return False
    headline, spoken = found
    ui._draw_headline(draw, headline, 110)
    # Every beat spoken so far keeps its shape. The newest one is added, never swapped back.
    for when, phrase, index, sub in spoken:
        _shape(ui, draw, index, sub, phrase)
    phrase = spoken[-1][1]
    label = _label(phrase)
    draw.text((160, 690), label, font=ui.font(32), fill=ui.WHITE)
    _facts(ui, draw, lesson, now)
    return True
