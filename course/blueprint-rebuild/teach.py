"""Hand-written teaching cards for BP-01, BP-02 and BP-03.

Each card is a sentence-case headline plus a complete sentence and a diagram.
Nothing on these cards is lifted from the caption.
"""

from __future__ import annotations

# (start second, headline, body, diagram, example)
# The card stays up until the next start time.
Card = tuple[float, str, str, str, bool]

BP01: list[Card] = [
    (0.0, "Lesson one is the introduction.", "A grid bot places waiting orders inside a range you choose.", "ladder", False),
    (6.4, "This lesson is education only.", "It is general information, and it is not personal advice.", "notebook", False),
    (16.6, "Money you put in can be lost.", "A digital coin can fall all the way to nothing.", "cashcoin", False),
    (32.3, "No order is sent from this lesson.", "These closes are public, and each figure is an example.", "range", True),
    (35.2, "A grid bot places waiting orders for you.", "You will learn where a bounce can happen, and where the idea fails.", "bot", False),
    (46.5, "Plan, test, and check under written rules.", "You change the money in a bot only when a written rule says so.", "checklist", False),
    (54.8, "This lesson is education under written rules.", "A drawing of a mechanism is not a forecast.", "notebook", False),
    (58.1, "Price often bounces inside a band.", "A grid is a ladder of waiting orders built for that bouncing.", "band", False),
    (69.2, "A one-way run leaves the grid with nothing to do.", "A fall through the bottom can leave you holding the coin.", "orders", False),
    (81.5, "By the end you can name what the bot places.", "You will see the idea on one public path, and say the stop in one sentence.", "checklist", False),
    (94.4, "Figures marked EXAMPLE are for teaching only.", "The mark is not a forecast, and it is not advice.", "notebook", True),
    (101.0, "Crypto is a digital asset.", "Bitcoin is one example, and you do not need to hold any yet.", "pair", False),
    (107.5, "An exchange swaps dollars and crypto.", "This course names no venue, and it sends no order.", "pair", False),
    (118.5, "Cash is currency you can use.", "A stablecoin is built to stay near one US dollar, and it can still fall.", "cashcoin", False),
    (130.6, "Coin is the crypto itself.", "In this lesson the coin is bitcoin.", "pair", False),
    (133.9, "An order is an instruction to buy or sell.", "A buy swaps cash for coin. A sell needs coin you already hold.", "orders", False),
    (145.5, "A spot account means the coin is yours.", "Nothing on that account is borrowed.", "notebook", False),
    (152.6, "A bot places and refills the orders.", "You start with some cash and some coin, so there is something to buy and to sell.", "bot", False),
    (161.8, "Buys wait below the price. Sells wait above it.", "Both sit inside a top and a bottom you choose. That space is the range.", "orders", False),
    (174.7, "The sells need coin already in the account.", "Starting with part cash and part coin is a description, not advice.", "cashcoin", False),
    (183.7, "A limit order waits at a price you choose.", "It stays on that line. It does not follow the price.", "ladder", False),
    (194.9, "A fill is the trade at the line.", "Until the price reaches the line, the order is only waiting.", "orders", False),
    (202.4, "The ladder is the picture of waiting.", "Each rung is one price. The gap is the opening from one rung to the next.", "ladder", False),
    (217.6, "Name three parts: range, levels, and stop.", "The range is the outer lines. The levels are the rungs. The stop is the written rule.", "checklist", False),
    (226.3, "The range is the top line and the bottom line.", "This one is drawn after the fact, from a public path.", "range", True),
    (233.7, "The path is bitcoin's public daily closes.", "Every close in this window stayed between the two lines.", "range", True),
    (246.3, "Six gaps sit between seven lines.", "Each gap is the top minus the bottom, divided by six.", "gaps", True),
    (264.1, "The levels are the prices where orders wait.", "They are the rungs, not the whole range.", "ladder", True),
    (268.5, "Buys sit under the price you see now.", "Sells sit over it. A buy adds coin. A sell adds cash.", "orders", False),
    (279.9, "You choose the range, the gaps, and the money.", "The program sends each order. It does not choose those three.", "bot", False),
    (285.1, "After a fill, the bot places the opposite order.", "A buy is followed by a sell one rung higher. A sell is followed by a buy one rung lower.", "ladder", False),
    (294.9, "You write the stop. The program does not pick it.", "You act when the written rule is met, unless you turned a price setting on.", "band", False),
    (305.6, "A market stall buys a little cheaper and sells a little dearer.", "A grid can do that while price bounces inside the range.", "orders", False),
    (326.0, "One buy and the later sell of that coin is one pair.", "On this public window, only three such pairs finished.", "orders", True),
    (346.3, "A fee is what the exchange charges on a fill.", "The fees come out of the pair. If the fees are larger, the pair keeps nothing.", "fee", False),
    (355.1, "Both orders have to fill.", "The pair finishes only if price bounces back through the sell line.", "orders", False),
    (361.6, "The daily close is the last price of the day.", "This lesson cuts the day on the UTC clock, not on a local midnight.", "chart", True),
    (397.0, "11:00 in Sydney is the end of the UTC day in daylight saving.", "10:00 is that same close when daylight saving is off.", "chart", True),
    (400.9, "The example is a public bitcoin path.", "Every day in the window closed inside the range.", "range", True),
    (414.3, "The close crossed the seven lines many times.", "The count is an example. It is not a forecast.", "chart", True),
    (427.0, "Worked check: the window, the low, and the high.", "Nothing in this sketch is an order.", "range", True),
    (440.2, "A crossing is not a finished pair.", "The close moved from one side of a line to the other. That is all a crossing is.", "chart", True),
    (451.2, "A pair needs the buy and the later sell.", "Price can cross many lines and still leave you holding coin.", "orders", False),
    (463.0, "You can buy a fraction of a coin.", "This example uses one hundredth of a bitcoin.", "fee", True),
    (469.1, "The gap times the coin size is the gross difference.", "Fees are not in that first figure.", "fee", True),
    (475.4, "The example buy and the later sell are on neighbouring lines.", "First the gap, then the two fees, then what is left.", "fee", True),
    (491.8, "Each fee is a tenth of one percent of the whole trade.", "About twenty-seven cents on the buy and about twenty-eight cents on the sell.", "fee", True),
    (506.7, "About 8.46 is left on this worked pair.", "It happens only if price comes back up through the sell line.", "fee", True),
    (514.8, "If price leaves through the bottom, the pair never finishes.", "You still hold the coin.", "cashcoin", False),
    (520.1, "Past prices on this page are not a forecast.", "The worked pair is an example, and it is not advice.", "notebook", True),
    (525.7, "Watch what you hold when price leaves and stays out.", "Above the range you hold cash. Below the range you hold coin.", "cashcoin", False),
    (540.3, "The way down matters most.", "Every buy can fill, and you are left holding coin.", "orders", False),
    (547.3, "The stop is two daily closes outside the range.", "Then you stop the bot, cancel the waiting orders, and follow the rule you wrote.", "band", False),
    (567.2, "This course uses two daily closes.", "A price alarm during the day is a different setting, and you write which one you want.", "band", False),
    (577.7, "This is a teaching rule, not a recommendation.", "The stop is your written rule for when you stop the bot.", "notebook", False),
    (584.0, "On this path the close finished above the top.", "The next day was still above it, so the rule was met.", "chart", True),
    (592.4, "Through the top you hold cash.", "Through the bottom you hold coin bought above where the price is now.", "cashcoin", False),
    (601.7, "The loss can keep growing until the stop acts.", "You stop the bot either way, then you follow the written rule.", "band", False),
    (612.1, "A made-up path: three buys fill on the way down.", "Each buy is one hundredth of a coin, marked as an example.", "fee", True),
    (623.6, "The middle buy is one hundredth of the coin.", "26,730 times 0.01 is 267 dollars and 30 cents.", "dollars", True),
    (630.8, "The third buy is one hundredth of the coin.", "25,830 times 0.01 is 258 dollars and 30 cents.", "dollars", True),
    (637.4, "Three buys together are the cash used for the coin.", "A little below the range, that coin is worth less than the cash that left.", "fee", True),
    (652.7, "The gap between cash out and coin value can keep growing.", "It grows until your stop acts.", "cashcoin", True),
    (659.2, "The bot does not predict the price.", "It only waits. Another mistake is starting with no written stop.", "bot", False),
    (668.6, "This lesson does not forecast a result.", "Figures marked example are for teaching, and they are not advice.", "notebook", True),
    (675.7, "A practice screen uses pretend money.", "The later lesson shows that practice.", "checklist", False),
    (686.9, "The course is a sequence of steps.", "This introduction is the first. The next is what you need.", "map", False),
    (703.5, "Later steps are a paper test, checks, and written rules.", "Scaling up waits for those written rules.", "map", False),
    (718.7, "Next you write a checklist on paper.", "That checklist comes before any screen.", "checklist", False),
    (723.3, "Keep one sentence: a grid waits inside a bounce.", "The fees come out of the pair, and a close that leaves ends the idea.", "ladder", False),
    (736.9, "Check: why does a grid start with some coin?", "Because the sell orders need coin you already hold.", "cashcoin", False),
    (745.2, "Check: why is the net less than the gross?", "The two fees come out first.", "fee", True),
    (754.1, "Check: the close is outside, and the next close is still outside.", "You stop the bot and follow your written rule.", "band", False),
    (767.9, "Your turn, on paper.", "Write the top, the bottom, one gap, and the stop rule.", "notebook", False),
    (780.3, "Pause and write the answer before you go on.", "No real order is sent in this lesson.", "notebook", False),
    (786.9, "Real money waits for a written test on paper.", "A later screen should be a copy of your notes, on a practice screen.", "checklist", False),
    (804.8, "Bring a notebook, and leave every secret off it.", "The unlock words, the key that moves coin, and the API secret key stay off it.", "secrets", False),
    (815.6, "An API secret key can place trades.", "It can sometimes move money out. Never share it.", "secrets", False),
    (827.6, "Nobody from this course will ask for a secret.", "If a message asks, it is not this course.", "scam", False),
    (830.8, "The next lesson names the pair.", "A pair is the two things you swap, such as bitcoin and US dollars.", "pair", False),
    (836.9, "Recap: waiting buys under the price, waiting sells over it.", "A finished pair buys lower and sells higher, and the fees come out.", "orders", False),
    (849.7, "The example net is a teaching figure.", "It is not a forecast of the next window.", "fee", True),
    (855.1, "Exit through the top and you hold mostly cash.", "Exit through the bottom and you hold mostly coin.", "cashcoin", False),
    (861.9, "Two closes outside the range end the idea.", "You stop the bot and do what you wrote down.", "band", False),
    (871.0, "Next: what you are going to need.", "Bring the range, the gaps, and the stop rule.", "checklist", False),
]

BP02: list[Card] = [
    (0.0, "Lesson two is what you are going to need.", "Your notes are a packing list, and they come before any screen.", "checklist", False),
    (6.9, "This lesson is education only.", "It is general information, and it is not personal advice.", "notebook", False),
    (17.1, "Money you put in can be lost.", "A digital coin is high risk.", "cashcoin", False),
    (25.9, "A daily close is the last price of that day.", "These closes are public, and each figure is an example.", "chart", True),
    (34.5, "No order is sent from this lesson.", "You are building a page, not sending a trade.", "notebook", False),
    (37.4, "Crypto is a digital coin, such as bitcoin.", "A range is the upper edge and the lower edge. A gap is the opening between two lines.", "band", False),
    (47.7, "A stop is the rule if price leaves the range.", "Your notes come before any screen, like a packing list before a trip.", "checklist", False),
    (56.9, "By the end you fill in seven items on paper.", "Every secret stays off the page, and every figure is marked example.", "checklist", False),
    (69.5, "Seven items, each with a reason.", "A notebook, the three words, the pair, a practice screen, and the example mark.", "checklist", False),
    (83.2, "The notebook is the plan you can check later.", "The three words stop you drawing a grid with no edges.", "checklist", False),
    (89.2, "The pair says which coin is bought, and which currency pays.", "A practice screen is where you rehearse. Secrets stay off the page.", "pair", False),
    (98.5, "The stop sentence says what you will do.", "The example mark tells a later reader the number is for teaching.", "notebook", True),
    (102.8, "The pair in this course is bitcoin in US dollars.", "A demo uses pretend money. You are naming a public series, not an app.", "pair", False),
    (109.1, "That public series is not your account.", "The last price of the day is a close, and it is marked example.", "chart", True),
    (116.4, "Three words, before any number.", "Range is the upper line and the lower line.", "band", False),
    (121.6, "An order can wait for a price.", "Levels are the lines where those orders wait. A gap is the space between two of them.", "ladder", False),
    (133.2, "A stop is two daily closes outside the range.", "If you can say only one of the three words, the plan is missing a part.", "band", False),
    (142.2, "The figures from the first lesson are marked example.", "Each one is a past price used for practice.", "range", True),
    (151.0, "A wallet is where the crypto is held.", "The word list that unlocks it stays off this page.", "secrets", False),
    (157.2, "A private key can move your crypto.", "An API secret key can place orders, and sometimes move money out.", "secrets", False),
    (169.1, "Never type a secret onto this page.", "The chart has no balance. A public close is not your account.", "secrets", False),
    (180.2, "A form that asks for a secret is not this lesson.", "Close it. This page does not want that password.", "secrets", False),
    (184.7, "Copy the range, not every day's price.", "Copy the bottom line and the top line.", "range", True),
    (188.6, "Six gaps of about the same width.", "Seven lines make those six gaps, and each figure is an example.", "gaps", True),
    (193.5, "Every close in the window stayed inside the range.", "Mark each figure example.", "gaps", True),
    (199.9, "Worked check: pair, range, gaps, stop, and example.", "A tick with no sentence fails the check.", "checklist", True),
    (208.3, "The stop has to be a sentence.", "Two daily closes outside the range, and the example is over.", "band", False),
    (218.4, "A notebook is what you can hold.", "An exchange is the app. The screen is not the plan.", "notebook", False),
    (227.3, "Open the notebook before any screen.", "This lesson is the notebook the first lesson asked you to bring.", "notebook", False),
    (235.4, "Write today's date, then the word example.", "Example marks a figure used for practice, not an order and not a forecast.", "notebook", True),
    (246.7, "Write the pair first.", "One side is the coin. The other side is the currency.", "pair", False),
    (252.3, "This course uses the public bitcoin closes.", "You buy bitcoin with US dollars. That row is the pair.", "pair", True),
    (272.7, "Keep US dollars and Australian dollars in different columns.", "A fee in Australian dollars goes on its own line.", "pair", False),
    (287.0, "Do not mix a dollar price and an Australian fee on one row.", "Each currency stays in its own column.", "pair", False),
    (292.5, "Range is the top line and the bottom line.", "In this window both figures are example.", "range", True),
    (306.4, "Levels are the lines between the upper edge and the lower edge.", "Six gaps sit between them.", "gaps", True),
    (313.3, "Name the range before you copy either line onto the page.", "Then write one gap, and how you got it.", "band", True),
    (324.4, "The stop sentence has to say what you will do.", "You write that stop in one sentence.", "notebook", False),
    (328.0, "The program puts waiting orders on, and takes them off.", "Rules go in. Orders come out. You still write the stop.", "bot", False),
    (332.2, "Two daily closes outside the range end the example.", "Rules go in. The program puts those orders on and takes them off.", "bot", False),
    (339.8, "Then you stop the bot and cancel the waiting orders.", "You do what you wrote. Write that stop in one sentence.", "bot", False),
    (348.2, "A deposit is money sent into the account.", "The exchange asks who you are before that transfer.", "deposit", False),
    (358.2, "The exchange runs the identity check.", "You upload identification only inside the exchange's own app.", "identify", False),
    (369.6, "This course names no exchange and shows no balance.", "The check belongs to the exchange, not to this lesson.", "identify", False),
    (373.5, "AUSTRAC keeps a public register.", "A business offering crypto in Australia has to be listed there. Search it before you sign up.", "austrac", False),
    (389.9, "Listed means the business is on the register.", "It does not mean your money is protected.", "austrac", False),
    (398.2, "ASIC is the financial services regulator.", "From two thousand twenty-seven, a platform that holds crypto needs an ASIC licence.", "asic", False),
    (414.3, "Check ASIC for the current position.", "This lesson names government bodies only, never an exchange.", "asic", False),
    (421.0, "A second code sits beside the password.", "Turn that on before any real dollars.", "identify", False),
    (428.3, "Then look for a practice screen.", "That screen uses pretend money. The practice is a later lesson.", "checklist", False),
    (435.6, "A fill is the waiting order actually trading.", "A maker fee is the charge when your order waits. A taker fee is the charge when it fills straight away.", "fee", False),
    (447.3, "A grid uses orders that wait, so look at the maker charge first.", "Some bots also pay a taker charge when they first start.", "fee", False),
    (454.5, "Worked example, both fees a tenth of one percent.", "On one hundred Australian dollars, that is ten cents a side.", "fee", True),
    (472.7, "Add the two sides.", "The round trip is about twenty cents, which is two tenths of one percent.", "fee", True),
    (478.4, "This fee row is Australian dollars.", "It is not the July to October price window.", "fee", True),
    (487.3, "If the gap is smaller than the fee, the pair costs more than it returns.", "Turn the gap into a percent of the price before you compare.", "fee", True),
    (499.9, "Divide the gap by the price.", "The equation starts on the words that name the division.", "fee", True),
    (510.4, "A later lesson tests a gap against this fee.", "You do not pick a gap in this lesson.", "fee", False),
    (516.5, "A stablecoin is built to stay near one US dollar.", "It can still lose that value. A fill in that pair is a swap of one coin for another.", "cashcoin", False),
    (530.6, "A journal is a dated record of every trade.", "The plan, the changes, the fills, the fees, and a yes or no on the rules.", "journal", False),
    (540.7, "The review note is a record of what happened.", "It is a note in the journal, not a score.", "journal", False),
    (545.4, "A swap can be treated like a sale.", "Every swap goes in the journal. This is general information, not tax advice.", "journal", False),
    (555.2, "For every transaction, write the date, the amount, and the fee.", "Also write the venue, the purpose, and the other party.", "journal", False),
    (571.9, "The columns are the plan, then what happened.", "Date, pair, range, gaps, the money in the bot, and the stop rule.", "journal", False),
    (587.8, "The Australian dollar column is for tax records.", "Download the history at least every three months, and keep it for five years.", "journal", False),
    (604.0, "Leave two columns blank for now.", "One is the fees. One is whether you followed the rule. You fill those later.", "journal", False),
    (614.4, "This course never asks you for a secret.", "A rush to send crypto is a scam. So is a request for the wallet words, the key, or the API secret key.", "scam", False),
    (628.5, "Moneysmart is the public guide for scam warnings.", "Check that ASIC page yourself.", "scam", False),
    (635.7, "Read the notes out loud before you finish.", "Name the pair, the range, the gaps, and your exit rule.", "checklist", False),
    (646.0, "If a word has no definition, define it before you go on.", "A secret does not go on this page.", "secrets", False),
    (658.0, "Write example on the notebook.", "A practice sketch must not be read later as a live plan.", "notebook", True),
    (664.7, "Recap: seven items, each with a written fact.", "Every figure is marked example, and no secret is written down.", "checklist", True),
    (672.8, "Next: how a grid bot works, order by order.", "Bring the range, the gaps, and the stop rule.", "map", False),
]

BP03: list[Card] = [
    (0.0, "Lesson three walks one grid, order by order.", "Waiting orders sit inside a top and a bottom you already measured.", "ladder", False),
    (7.8, "This lesson is education only.", "It is general information, and it is not personal advice.", "notebook", False),
    (18.1, "Money you put in can be lost.", "A digital coin is high risk.", "cashcoin", False),
    (26.3, "The prices are public daily closes, marked example.", "Inside or outside uses the daily close. No order is sent from this lesson.", "chart", True),
    (40.4, "A grid bot places orders that wait.", "The top and the bottom are the range you already measured.", "band", False),
    (49.1, "A limit order waits at a price you choose.", "A market order does not wait. It trades straight away.", "compare", False),
    (59.7, "This lesson shows where the waiting orders sit.", "It does not send an order.", "orders", False),
    (65.8, "By the end you walk one grid, order by order.", "A touch of a line is not the same as a result.", "ladder", False),
    (78.6, "Every figure in this lesson is marked example.", "This is education only.", "notebook", True),
    (83.7, "Range means only the top line and the bottom line.", "An order can wait. A fill is the order actually trading.", "band", False),
    (95.9, "A rung is one price line.", "The levels are those rungs. A gap is the space between two levels.", "ladder", False),
    (105.9, "On the shared example, both ends are marked.", "The outer lines are the only range on this drawing.", "range", True),
    (117.8, "A daily close is the last price of the day.", "This lesson uses the end of the UTC day.", "chart", True),
    (130.6, "A touch uses that close, not a midnight price.", "The clock is the world's standard clock.", "chart", False),
    (136.4, "The gap arithmetic is marked example.", "The top minus the bottom, divided by six, is about one gap.", "gaps", True),
    (157.0, "Count the gaps, not the lines.", "Seven lines are not seven gaps.", "gaps", True),
    (162.2, "The middle level is marked example.", "Buys wait below the middle. Sells wait above the middle.", "orders", True),
    (170.6, "One gap below the middle is a buy level.", "Two gaps below is the next buy. Three gaps below is the bottom line.", "ladder", True),
    (186.9, "One gap above the middle is a sell level.", "The shared remainder makes one gap a dollar wider than the others.", "ladder", True),
    (200.2, "Two gaps above the middle is the next sell.", "The top line sits above that. These are levels, not live orders.", "ladder", True),
    (215.5, "Lesson one followed the current price.", "Here, buys sit under the middle and sells sit over the middle.", "orders", True),
    (231.1, "The two rules are not the same on every day.", "A close below the middle can sit under a level that lesson one would call a sell.", "chart", True),
    (247.7, "The middle split still calls that level a buy.", "It is below the middle, so this page does not call it a sell.", "orders", True),
    (256.4, "This example page uses the middle split.", "The opening orders came from the middle, not from one day's close.", "orders", True),
    (273.8, "A cross is the price touching a rung.", "A fill is the order actually trading. Do not mix the two marks.", "chart", False),
    (287.3, "The close crossed the middle ten times.", "Those marks are crosses, not fills, and not finished pairs.", "chart", True),
    (298.6, "Ten crosses are a count of touches.", "They are marked example. They are not finished pairs.", "chart", True),
    (303.3, "One day the example close sat below the middle.", "That day is on the buy side of this page.", "chart", True),
    (313.7, "Buy levels wait below the middle.", "Sell levels wait above the middle. The date alone does not make a fill.", "orders", False),
    (322.3, "That public path remained inside the two lines.", "The close crossed the middle and still finished inside the range.", "range", True),
    (343.1, "The path is marked example.", "It is not a forecast, and it is not a reason to start.", "range", True),
    (348.7, "One step, with the arithmetic in the open.", "Coin is the crypto. Cash is the money you can spend.", "cashcoin", False),
    (356.8, "This example uses one hundredth of a coin.", "A gap times that size is the gross difference, and it is not a result.", "fee", True),
    (371.8, "Fees are not in that gross difference.", "A later lesson tests a gap against a fee.", "fee", True),
    (378.9, "Now write that same step as prices.", "The buy level one gap under the middle, times the coin size, is the cash swapped.", "fee", True),
    (398.3, "The higher level, times the coin size, is the cash for that sell.", "The difference of the two cash figures is the same gross as the gap sum.", "fee", True),
    (427.8, "The example fee is a tenth of one percent of each side.", "The buy side and the sell side together come off the gross.", "fee", True),
    (441.7, "About 8.46 is left after the example fees.", "It counts only if both orders fill.", "fee", True),
    (446.9, "Mark every one of those prices example.", "A cross at the buy line is not this trade.", "notebook", True),
    (462.5, "The drawing does not say the sell will arrive.", "A fill is the order actually trading.", "orders", False),
    (465.5, "A swap can belong in the journal.", "This is general information, not tax advice.", "journal", False),
    (474.1, "Inventory is coin held against cash.", "After a buy you hold more coin and less cash.", "cashcoin", False),
    (482.9, "A sell can be written one rung higher.", "If it fills, you hold less coin and more cash.", "orders", False),
    (489.5, "One buy and the later sell of that coin is one pair.", "The pair is complete only after both have traded. Waiting is not a finished pair.", "orders", False),
    (500.5, "A fill only swaps cash and coin.", "On this finished window the swap is a count you can point at, not a forecast.", "cashcoin", False),
    (509.3, "The later sell, the fee, and the next price decide the outcome.", "A bounce by itself is not a result.", "orders", False),
    (514.3, "A bounce is not a result by itself.", "We do not say what the next window will do.", "notebook", False),
    (523.0, "A program asks for the top, the bottom, and how many gaps.", "Size stays off the page until the finish rule exists.", "checklist", False),
    (532.0, "The program places what you wrote.", "It does not decide the stop unless you wrote that its setting is on.", "bot", False),
    (540.0, "An API secret key can place trades.", "Leave the switch that sends money out turned off. This lesson still sends nothing.", "secrets", False),
    (557.7, "A stop is two daily closes outside the range.", "You write it before you start.", "band", False),
    (566.3, "This example ended past the upper line.", "The next day's close was still past it, so the stop was confirmed then.", "chart", True),
    (592.5, "On the way up, the sells can leave the page in cash.", "A drop out the lower side can leave the coin in the account.", "cashcoin", False),
    (601.0, "Write the stop before you start.", "You do not invent it after the close has left.", "notebook", False),
    (606.8, "One more example, still on paper.", "Price steps down through two buy levels.", "ladder", True),
    (616.1, "The first buy, times the coin size, is the cash swapped.", "That figure is marked example.", "fee", True),
    (623.7, "The second buy is the next level down.", "25,830 times 0.01 is 258 dollars and 30 cents.", "dollars", True),
    (632.7, "Add the two buys.", "Together they are the cash used for two hundredths of a coin.", "fee", True),
    (643.8, "You now hold more coin and less cash.", "A sell can be written one gap above each buy.", "orders", True),
    (652.6, "The lower buy has a sell waiting one gap above.", "That pair is drawn on the right.", "orders", True),
    (659.9, "The higher buy has a sell waiting one gap above.", "One sell can fill while the other is still waiting.", "orders", True),
    (667.6, "If price rises only as far as the lower sell, the upper sell is still waiting.", "Waiting is not a second pair.", "orders", True),
    (675.9, "Gap times coin size is the gross on that one pair.", "The other coin is still held. Mark the gross example.", "fee", True),
    (695.5, "Do not treat the gross as a score.", "The fee is not in it, and the higher sell may never fill.", "notebook", True),
    (702.2, "Here is the cycle, one step at a time.", "Price moves down and a buy can trade. You hold more coin and less cash.", "orders", False),
    (709.1, "After that sell, a new buy can sit one rung lower.", "You hold less coin and more cash once the sell fills.", "ladder", False),
    (718.4, "That is one completed pair only if both orders traded.", "On this public window, a one-step cycle finished only three times.", "orders", True),
    (731.3, "The three finished pairs sit on neighbouring levels.", "This page puts buys only under the middle.", "ladder", True),
    (754.8, "Under that split, no buy is still waiting when the window ends.", "Three is a count of this public window.", "chart", True),
    (765.0, "Three is a count of this window only.", "We do not say the next window will do the same.", "notebook", True),
    (768.6, "Buys above the middle are a different setup.", "This lesson keeps the buys under the middle.", "orders", False),
    (774.5, "Check: a limit order waits at a price you choose.", "The buy side of the middle is below it.", "compare", False),
    (787.9, "Check: six gaps sit between seven levels.", "Ten crosses are ten touches, not ten fills.", "gaps", True),
    (801.6, "On paper, draw the top and the bottom.", "Mark the middle, three buys under it, three sells over it, and one stop sentence.", "checklist", True),
    (821.2, "Do not send an order from this lesson.", "A practice sketch is not a live plan. Write example on the page.", "notebook", True),
    (830.7, "Recap: limit orders waiting inside the range.", "On this page the buys sit under the middle. Sells sit over it.", "orders", False),
    (843.8, "Lesson one used the current price.", "This page uses the middle, and that change was named.", "orders", False),
    (849.8, "A cross is a touch. A fill is a trade.", "When the close left the range, that picture no longer applied.", "chart", False),
    (858.6, "Next: market regimes.", "You will tell a sideways market, a trend, and a break apart.", "map", False),
]

TABLES = {
    "bp-01-introduction": BP01,
    "bp-02-what-you-need": BP02,
    "bp-03-what-is-a-grid-bot": BP03,
}

_BANNED = ("promise", "profit", "earns", "money made", "made past", "one fact at a time")


def _clean(text: str) -> None:
    low = text.lower()
    for word in _BANNED:
        if word in low:
            raise RuntimeError(f"banned on-screen text {word!r} in {text!r}")


for _rows in TABLES.values():
    for _row in _rows:
        _clean(_row[1])
        _clean(_row[2])


def _token(text: str) -> str:
    return str(text).lower().strip(".,;:!?\"'")


def _phrase_at(words: list, tokens: tuple[str, ...]) -> float | None:
    cleaned = [_token(text) for text, _start, _end in words]
    width = len(tokens)
    for index in range(len(cleaned) - width + 1):
        if tuple(cleaned[index:index + width]) == tokens:
            return float(words[index][1])
    return None


def _near(words: list, now: float, token: str, window: float) -> bool:
    for text, start, _end in words:
        if _token(text) == token and abs(float(start) - now) <= window:
            return True
    return False


def _results_hold(words: list, now: float) -> bool:
    """Keep the past-performance card up through the words 'future results'."""
    cleaned = [_token(text) for text, _start, _end in words]
    for index, token in enumerate(cleaned):
        nxt = cleaned[index + 1] if index + 1 < len(cleaned) else ""
        if token != "past" or nxt not in {"performance", "results"}:
            continue
        start = float(words[index][1])
        # Only the opening disclaimer stays up through "future results".
        if start > 40:
            continue
        if now < start:
            continue
        horizon = start + 4.0
        for follow in range(index, min(index + 18, len(cleaned))):
            if cleaned[follow] == "results":
                end = float(words[follow][2])
                # The opening line has to stay up through the half-minute.
                extra = 7.0 if start < 40 else 1.2
                horizon = end + extra
                break
        if start <= now <= horizon:
            return True
    return False


def _phrase_window(words: list, tokens: tuple[str, ...], now: float, lead: float) -> bool:
    cleaned = [_token(text) for text, _start, _end in words]
    width = len(tokens)
    for index in range(len(cleaned) - width + 1):
        if tuple(cleaned[index:index + width]) != tokens:
            continue
        start = float(words[index][1])
        end = _sentence_end_after(words, start)
        if start - lead <= now <= end:
            return True
    return False


def _sentence_end_after(words: list, mark: float) -> float:
    for text, start, end in words:
        if float(start) < mark:
            continue
        if str(text).rstrip().endswith((".", "?", "!")):
            return float(end)
    return mark + 6.0


def lookup(lesson: str, now: float, words: list) -> tuple[str, str, str, bool]:
    """The card for this second. Overrides win over the timeline."""
    if _results_hold(words, now):
        return (
            "Past performance is not a reliable indicator of future results.",
            "Money you put in can be lost. The path on this page is a teaching example.",
            "disclaimer",
            True,
        )
    if _near(words, now, "candle", 3.0):
        return (
            "A candle shows the high, the low, and the close.",
            "The thick body and the thin wick are why traders use that name.",
            "candle",
            True,
        )
    if lesson == "bp-02-what-you-need" and 499.9 <= now < 516.5:
        return (
            "The gap as a percent of the price.",
            "Nine hundred divided by the middle line is about three point three percent.",
            "equation",
            True,
        )
    rows = TABLES.get(lesson) or BP01
    chosen_i = 0
    for index, row in enumerate(rows):
        if row[0] <= now + 0.05:
            chosen_i = index
        else:
            break
    nxt = rows[chosen_i + 1][0] if chosen_i + 1 < len(rows) else now + 30
    # A headline has to stay up at least 1.5 seconds. A shorter one is skipped.
    if nxt - rows[chosen_i][0] < 2.0 and chosen_i > 0:
        chosen_i -= 1
    chosen = rows[chosen_i]
    return chosen[1], chosen[2], chosen[3], chosen[4]


def headline_at(lesson: str, now: float, words: list) -> str:
    return lookup(lesson, now, words)[0]


def _ink(ui, draw, text: str, xy: tuple[int, int], size: int, fill, weight: str = "bold") -> None:
    draw.text(xy, text, font=ui.font(size, weight), fill=fill)


def _wrap_draw(ui, draw, text: str, x: int, y: int, width: int, size: int, fill, limit: int = 4) -> int:
    for line in ui.wrap(text, size, width)[:limit]:
        _ink(ui, draw, line, (x, y), size, fill)
        y += size + 10
    return y


def _right_box(draw, box, hot: bool, ui) -> None:
    # Softer than a solid cyan slab, still light enough for navy type.
    draw.rounded_rectangle(
        box, 14,
        outline=ui.CYAN,
        width=4 if hot else 2,
        fill=(0, 150, 185) if hot else None,
    )


_STOCK = {"fee", "orders", "ladder", "cashcoin", "notebook", "dollars", "map"}


def _segment_panel(ui, draw, body: str, step: int) -> None:
    """The right side is this segment's own sentence, not a shared stock diagram."""
    parts = [part.strip() for part in body.split(".") if part.strip()]
    lead = parts[0] if parts else body
    extra = parts[1] if len(parts) > 1 else ""
    top_on = True
    low_on = True
    _right_box(draw, [1020, 200, 1780, 340], top_on, ui)
    yy = 240
    for line in ui.wrap(lead, 36, 700)[:4]:
        _ink(ui, draw, line, (1060, yy), 36, ui.NAVY if top_on else ui.WHITE)
        yy += 48
    _right_box(draw, [1020, 360, 1780, 490], low_on, ui)
    if extra and extra != lead:
        yy = 390
        for line in ui.wrap(extra, 32, 700)[:3]:
            _ink(ui, draw, line, (1060, yy), 32, ui.NAVY if low_on else ui.WHITE)
            yy += 42
    else:
        draw.line([(1080, 560), (1700, 560)], fill=ui.CYAN, width=4)
        if step >= 1:
            draw.line([(1080, 620), (1700, 620)], fill=ui.CYAN, width=3)


def _card_age(lesson: str, now: float) -> float:
    start = 0.0
    for row in TABLES.get(lesson) or []:
        if row[0] <= now:
            start = row[0]
    return max(0.0, now - start)


def _phase(age: float) -> int:
    """0, 1, 2, 3 as the card ages. It does not return to an earlier picture."""
    return min(3, int(age / 5.5))


def _diagram(ui, draw, kind: str, step: int, body: str) -> None:
    """A real figure on the right. step only rises."""
    if kind in _STOCK:
        _segment_panel(ui, draw, body, step)
        return
    parts = [part.strip().rstrip(".") for part in body.split(".") if part.strip()]
    if not parts:
        parts = [body]
    hot = min(3, step)
    if kind == "bot":
        labels = ("Rules on paper", "Order engine", "Orders that wait")
        y = 190
        for index, label in enumerate(labels):
            box = [1020, y, 1760, y + 130]
            _right_box(draw, box, index == hot, ui)
            _ink(ui, draw, label, (1060, y + 40), 36, ui.NAVY if index == hot else ui.WHITE)
            y += 150
        return
    if kind == "austrac":
        _right_box(draw, [1020, 190, 1760, 400], hot != 1, ui)
        _wrap_draw(ui, draw, "Search the public register before you sign up.", 1060, 230, 640, 36, ui.NAVY if hot != 1 else ui.WHITE, 3)
        _right_box(draw, [1020, 360, 1760, 490], hot != 0, ui)
        _wrap_draw(ui, draw, "Listed is not protection for the money you send.", 1060, 390, 640, 32, ui.NAVY if hot != 0 else ui.WHITE, 2)
        return
    if kind == "asic":
        _right_box(draw, [1020, 190, 1760, 400], hot != 1, ui)
        _wrap_draw(ui, draw, "Australia's financial services regulator.", 1060, 240, 640, 36, ui.NAVY if hot != 1 else ui.WHITE, 3)
        _right_box(draw, [1020, 360, 1760, 490], hot != 0, ui)
        _wrap_draw(ui, draw, "Check the current position before you rely on a date.", 1060, 390, 640, 32, ui.NAVY if hot != 0 else ui.WHITE, 2)
        return
    if kind == "deposit":
        _right_box(draw, [1020, 200, 1760, 400], hot != 2, ui)
        ink = ui.NAVY if hot != 2 else ui.WHITE
        _wrap_draw(ui, draw, "Crypto or Australian dollars, sent into the account.", 1060, 250, 640, 36, ink, 3)
        _right_box(draw, [1020, 360, 1760, 490], hot != 0, ui)
        ink = ui.NAVY if hot != 0 else ui.WHITE
        _wrap_draw(ui, draw, "The venue asks who you are first.", 1060, 400, 640, 32, ink, 2)
        return
    if kind == "identify":
        _right_box(draw, [1020, 190, 1760, 400], hot != 1, ui)
        ink = ui.NAVY if hot != 1 else ui.WHITE
        _wrap_draw(ui, draw, "Upload identification only in the venue's own app.", 1060, 240, 640, 36, ink, 3)
        _right_box(draw, [1020, 360, 1760, 490], hot != 0, ui)
        ink = ui.NAVY if hot != 0 else ui.WHITE
        _wrap_draw(ui, draw, "A second code sits beside the password.", 1060, 400, 640, 32, ink, 2)
        return
    if kind == "scam":
        flags = (
            "A message that tells you to hurry.",
            "A request for the unlock words.",
            "A request for the API secret key.",
            "Check the Moneysmart guide yourself.",
        )
        y = 180
        for index, flag in enumerate(flags):
            box = [1020, y, 1760, y + 64]
            _right_box(draw, box, index == hot % 4, ui)
            _ink(ui, draw, flag, (1050, y + 14), 32, ui.NAVY if index == hot % 4 else ui.WHITE)
            y += 74
        return
    if kind == "ladder":
        band_y = 200 + hot * 90
        draw.rectangle([1040, band_y, 1720, band_y + 110], fill=ui.CYAN)
        for index in range(6):
            y = 200 + index * 42
            draw.line([(1080, y), (1680, y)], fill=ui.NAVY if band_y <= y <= band_y + 110 else ui.CYAN, width=4)
        _ink(ui, draw, "Each rung is one waiting price.", (1060, 450), 32, ui.WHITE)
        return
    if kind == "band":
        draw.line([(1080, 240), (1700, 240)], fill=ui.CYAN, width=4)
        draw.line([(1080, 400), (1700, 400)], fill=ui.CYAN, width=4)
        _ink(ui, draw, "Top of the range", (1100, 180), 32, ui.WHITE)
        _ink(ui, draw, "Bottom of the range", (1100, 420), 32, ui.WHITE)
        if hot >= 1:
            draw.line([(1160, 360), (1320, 280), (1480, 350), (1640, 290)], fill=ui.WHITE, width=4)
        if hot >= 2:
            draw.line([(1080, 500), (1500, 500)], fill=ui.WHITE, width=4)
            _ink(ui, draw, "Stop, outside the band", (1100, 520), 28, ui.CYAN)
        return
    if kind == "orders":
        _right_box(draw, [1020, 180, 1760, 340], hot != 1, ui)
        _ink(ui, draw, "Sells at higher prices", (1080, 220), 36, ui.NAVY if hot != 1 else ui.WHITE)
        _right_box(draw, [1020, 360, 1760, 490], hot != 0, ui)
        _ink(ui, draw, "Buys at lower prices", (1080, 400), 36, ui.NAVY if hot != 0 else ui.CYAN)
        _ink(ui, draw, "Inside the range you choose.", (1040, 450), 32, ui.WHITE)
        return
    if kind == "cashcoin":
        _right_box(draw, [1020, 200, 1360, 470], hot != 1, ui)
        _ink(ui, draw, "Cash", (1100, 300), 48, ui.NAVY if hot != 1 else ui.WHITE)
        _right_box(draw, [1420, 200, 1760, 470], hot != 0, ui)
        _ink(ui, draw, "Coin", (1500, 300), 48, ui.NAVY if hot != 0 else ui.CYAN)
        _ink(ui, draw, "What you hold changes with each fill.", (1040, 430), 32, ui.WHITE)
        return
    if kind == "checklist":
        rows = ("Notes", "Range and the stop", "The pair", "Pretend money", "Keys stay off", "The stop sentence")
        y = 180
        for index, label in enumerate(rows):
            # Outline only. A filled row was read as a blob, and the list stopped at five boxes.
            box = [1020, y, 1580, y + 44]
            _right_box(draw, box, False, ui)
            if index == hot % 6:
                draw.rounded_rectangle(box, 14, outline=ui.CYAN, width=4)
            _ink(ui, draw, label, (1060, y + 6), 32, ui.WHITE)
            y += 50
        return
    if kind == "secrets":
        for index, label in enumerate(("Unlock words", "The key that moves coin", "API secret key")):
            y = 190 + index * 100
            _right_box(draw, [1020, y, 1760, y + 90], index == hot, ui)
            _ink(ui, draw, label, (1080, y + 26), 36, ui.NAVY if index == hot else ui.WHITE)
        return
    if kind == "journal":
        rows = ("Date and the pair", "Range and the gaps", "Fills and the fees", "A review note")
        y = 190
        for index, label in enumerate(rows):
            _right_box(draw, [1020, y, 1760, y + 68], index == hot % 4, ui)
            _ink(ui, draw, label, (1080, y + 16), 32, ui.NAVY if index == hot % 4 else ui.WHITE)
            y += 74
        return
    if kind == "map":
        for index, label in enumerate(("This lesson", "What you need", "The next idea")):
            x = 1040 + (index if hot == index else 0)
            _right_box(draw, [1020, 190 + index * 100, 1760, 280 + index * 100], index == hot, ui)
            _ink(ui, draw, label, (1100, 210 + index * 100), 32, ui.NAVY if index == hot else ui.WHITE)
        return
    if kind == "pair":
        _right_box(draw, [1020, 220, 1360, 480], hot != 1, ui)
        _ink(ui, draw, "Bitcoin", (1080, 310), 40, ui.NAVY if hot != 1 else ui.WHITE)
        _ink(ui, draw, "The coin side", (1060, 420), 32, ui.CYAN)
        _right_box(draw, [1440, 220, 1760, 480], hot != 0, ui)
        _ink(ui, draw, "US dollars", (1460, 310), 40, ui.NAVY if hot != 0 else ui.WHITE)
        _ink(ui, draw, "The dollar side", (1440, 420), 32, ui.CYAN)
        return
    if kind == "compare":
        _right_box(draw, [1020, 200, 1760, 380], hot != 1, ui)
        _wrap_draw(ui, draw, "Limit order: waits at your price.", 1060, 250, 640, 36, ui.NAVY if hot != 1 else ui.WHITE, 2)
        _right_box(draw, [1020, 360, 1760, 490], hot != 0, ui)
        _wrap_draw(ui, draw, "Market order: trades straight away.", 1060, 390, 640, 32, ui.NAVY if hot != 0 else ui.WHITE, 2)
        return
    if kind == "fee":
        _right_box(draw, [1020, 190, 1760, 400], hot != 1, ui)
        _ink(ui, draw, "Look at the maker charge.", (1080, 260), 36, ui.NAVY if hot != 1 else ui.WHITE)
        _right_box(draw, [1020, 360, 1760, 490], hot != 0, ui)
        _ink(ui, draw, "Marked example.", (1080, 400), 32, ui.NAVY if hot != 0 else ui.CYAN)
        return
    if kind == "notebook":
        bands = ((200, 280), (300, 390), (400, 490))
        for index, (y0, y1) in enumerate(bands):
            _right_box(draw, [1080, y0, 1760, y1], index == hot, ui)
        _ink(ui, draw, "Notes", (1140, 230 if hot == 0 else 250), 36, ui.NAVY if hot == 0 else ui.WHITE)
        _ink(ui, draw, "Date on the first line.", (1140, 420 if hot == 2 else 320), 32, ui.NAVY if hot == 2 else ui.CYAN)
        return
    _segment_panel(ui, draw, body, hot)


def _clauses(text: str) -> list[str]:
    parts: list[str] = []
    for sent in text.split("."):
        sent = sent.strip()
        if not sent:
            continue
        bits = [bit.strip() for bit in sent.split(",") if len(bit.strip()) > 18]
        if len(bits) >= 2:
            parts.extend(bits)
        elif len(sent) > 8:
            parts.append(sent)
    return parts or [text.strip()]


def _focus(text: str, now: float) -> str:
    parts = _clauses(text)
    line = parts[0] if parts else text.strip()
    line = line.strip().rstrip(".")
    return line + "."


def paint(ui, base, shot: dict, local: float) -> None:
    draw = ui.ImageDraw.Draw(base)
    lesson = str(shot.get("lesson_id") or "")
    words, now = ui._abs_words(shot, local)
    import steps
    real_footer = ui.draw_footer

    def wrapped(active):
        steps.paint(ui, active, lesson, now)
        real_footer(active)

    ui.draw_footer = wrapped
    try:
        _paint_card(ui, base, shot, draw, lesson, words, now)
    finally:
        ui.draw_footer = real_footer


def _paint_card(ui, base, shot, draw, lesson, words, now) -> None:
    import figures
    if figures.try_paint(ui, draw, lesson, now, words):
        return
    headline, body, kind, example = lookup(lesson, now, words)
    _clean(headline)
    _clean(body)
    step = _phase(_card_age(lesson, now))
    if kind == "disclaimer":
        ui._draw_disclaimer_card(draw, spark=False)
        x, y = 1280, 200
        draw.rounded_rectangle([x, y, x + 420, y + 120], 12, fill=(0, 150, 185))
        _ink(ui, draw, "A teaching path.", (x + 24, y + 40), 32, ui.NAVY)
        ui.draw_footer(draw)
        return
    if kind == "gaps":
        # One new rung about every two seconds, until all seven lines are drawn.
        ui._draw_six_gaps(draw, min(6, int(_card_age(lesson, now) / 2.0)))
        ui.draw_footer(draw)
        return
    if kind == "range":
        ui._draw_range_card(draw, headline)
        draw.rounded_rectangle([200, 520, 560, 610], 12, fill=(0, 70, 88))
        _ink(ui, draw, "Earlier days", (224, 548), 32, ui.WHITE)
        if step >= 1:
            draw.rounded_rectangle([620, 520, 980, 610], 12, outline=ui.CYAN, width=4)
            _ink(ui, draw, "Later days", (644, 548), 32, ui.WHITE)
        if step >= 2:
            draw.line([(200, 640), (980, 640)], fill=ui.CYAN, width=4)
        ui.draw_footer(draw)
        return
    if kind == "equation":
        ui._draw_fee_result(draw)
        draw.rounded_rectangle([160, 520, 520, 600], 12, fill=(0, 160, 190))
        if step >= 1:
            draw.rounded_rectangle([560, 520, 920, 600], 12, outline=ui.CYAN, width=4)
        ui.draw_footer(draw)
        return
    if kind == "candle":
        ui._draw_headline(draw, headline, 120)
        ui._draw_candle(draw, "", min(4, 1 + step))
        ui.draw_footer(draw)
        return
    if kind == "chart":
        ui._draw_chart(draw, headline, False)
        draw.rounded_rectangle([220, 520, 560, 610], 12, fill=(0, 70, 88))
        _ink(ui, draw, "Public closes", (240, 548), 32, ui.WHITE)
        if step >= 1:
            draw.line([(600, 560), (1100, 560)], fill=ui.CYAN, width=4)
        ui.draw_footer(draw)
        return
    if kind in _STOCK:
        ui._draw_headline(draw, headline, 108)
        import figures
        figures.draw_kind(ui, draw, kind, body, now, step)
        _wrap_draw(ui, draw, _focus(body, now), 160, 500, 1500, 32, ui.WHITE, 2)
    else:
        face = ui.font(40)
        yy = 150
        for line in ui.wrap(headline, 40, 860):
            if face.getlength(line) > 864:
                raise SystemExit(f"headline does not fit: {line}")
            _ink(ui, draw, line, (140, yy), 40, ui.WHITE)
            yy += 48
        y = _wrap_draw(ui, draw, _focus(body, now), 140, yy + 8, 860, 32, ui.CYAN, 4)
        if example:
            ui._example_pill(draw, 1500, 120)
        _diagram(ui, draw, kind, step, body)
    ui.draw_footer(draw)


_BANNED_SCREEN = ("card", "arrives", "spoken", "figure shows", "teaching sum")


def screen_lint() -> None:
    """Fail the build if a developer note would be drawn."""
    import inspect
    import re

    import figures

    blobs = [row[1] + " " + row[2] for rows in TABLES.values() for row in rows]
    blobs.extend(re.findall(r'"([^"\n]{4,})"', inspect.getsource(figures)))
    import studio
    face = studio.font(40)
    for rows in TABLES.values():
        for row in rows:
            lines = studio.wrap(row[1], 40, 1640)
            if lines and " ".join(lines).split() != row[1].split():
                raise SystemExit(f"headline lost words: {row[1]}")
            for line in lines:
                if face.getlength(line) > 1642:
                    raise SystemExit(f"headline does not fit: {row[1]}")
    bad = []
    for text in blobs:
        low = text.lower()
        for needle in _BANNED_SCREEN:
            if needle in low:
                bad.append(f"{needle} in {text[:90]}")
    if bad:
        raise SystemExit("on-screen lint failed\n" + "\n".join(bad[:24]))
