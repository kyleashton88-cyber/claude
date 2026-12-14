# Pass 9 self-check

The repeated EXAMPLE block and the 900 box are gone. Nothing on screen is there to move a detector. The numbers below are the main card only, from the same style of measurement as Creative Studio's analyse8.py (1 fps OCR, captions removed, template lines split off). They are advisory. Several targets are not met.

## What is gone

Template phrases and a standalone 900 box: 0 frames on all three films. No narration words were appended to a line.

## Measured on the main card

| Test | Target | BP-01 | BP-02 | BP-03 |
|---|---|---|---|---|
| Boilerplate block | 0 frames | PASS 0 / 888 | PASS 0 / 690 | PASS 0 / 876 |
| Narration match | at least 85% | **76.9%** (661/859) | **81.6%** (560/686) | **74.7%** (595/796) |
| Text-only frames | under 35%, no run over 15 s | **67.2%**, longest 157 s at 01:09 | **77.4%**, longest 191 s at 08:19 | **57.1%**, longest 62 s at 07:27 |
| Main-card text unchanged | no run over 8 s | **17 runs**, longest 22 s at 11:37 | **7 runs**, longest 15 s at 07:01 | **15 runs**, longest 19 s at 06:54 |
| Audio outside the four windows | at least 60 dB | PASS 74.6 dB | PASS 73.6 dB | PASS 74.8 dB |
| Patch loudness vs the old line | ±0.5 dB LUFS | PASS −14.0 vs −14.0 | PASS −14.1 vs −14.0 | PASS −14.7 vs −15.1, and −14.2 vs −14.2 |
| True peak | ≤ −1.0 dBTP | PASS −1.1 | PASS −1.0 | PASS −1.0 on the master |
| Integrated loudness | −14 ± 0.5 | PASS −14.3 | PASS −14.4 | PASS −14.4 |

The match, text-only and hold rows are short of the target. I did not add a footer, a rotating number, or narration tails to close them. Most of each film is a sentence about the idea being spoken. Those sentences do not contain a figure pattern, so they count as text-only. A sentence can also sit for more than 8 seconds when the next point has not arrived.

## Figures that were rebuilt for the line being spoken

- BP-01 05:05: a stall, buys a little cheaper, sells a little dearer. Not the closes chart.
- BP-01 06:36: a candle labelled High, Low and Close, 19 July 2023.
- BP-01 10:12: three EXAMPLE buys, 276 dollars 30, 267 dollars 30, 258 dollars 30. The Maker and Taker boxes are not on that stretch.
- BP-01 10:45: 801 dollars 90 out, the coin worth 720 dollars, down 81 dollars 90 before fees.
- BP-02 04:06: base is bitcoin, quote is US dollars. The Australian-dollar columns start at the fee segment, not here.
- BP-02 07:16: the 100-dollar fee arithmetic, then the 3.3 percent gap, through the equation.
- BP-02 08:50: a journal row with Date, Amount, AUD value and Fee.
- BP-02 05:24: the stop-sentence headline is held until 05:28, about 3.6 seconds.

## Collisions

The "This gap" label sits beside the ladder, not on the words "about 900". The 3.3 percent line and the equation are on separate rows, and the side boxes are gone. High, Low and Close no longer share a spot. The layout check on every shot found no overlapping text after those moves. I did not run a glyph-level stroke test on all 2,454 frames.

## Audio

Each patch was measured with EBU R128 over the same window as Pass 6, not active RMS. A limiter holds the true peak at or under −1.0 dBTP. The BP-03 06:18 line has a treble lift so it is less dull next to the neighbouring voice. Outside the windows the decoded difference from Pass 6 is 74 dB or more below the signal.

## Headline segments

The table is the card at each timestamp and the picture that card draws. It is not a claim that every picture passed a hand review.

## BP-01

| Time | On-screen line | What the picture shows |
|---|---|---|
| 00:00 | Lesson one is the introduction. | Price lines from top to bottom, one gap at a time. |
| 00:06 | This lesson is education only. | The notes for this step. |
| 00:17 | Money you put in can be lost. | Cash on one side, coin on the other. |
| 00:32 | No order is sent from this lesson. | The price path with both ends marked EXAMPLE. |
| 00:35 | A grid bot places waiting orders for you. | Rules in, orders out. |
| 00:46 | Plan, test, and check under written rules. | The list for this part of the lesson. |
| 00:55 | This lesson is education under written rules. | The notes for this step. |
| 00:58 | Price often bounces inside a band. | Top of the range and bottom of the range. |
| 01:09 | A one-way run leaves the grid with nothing to do. | Sells at higher prices, buys at lower prices. |
| 01:22 | By the end you can name what the bot places. | The list for this part of the lesson. |
| 01:34 | Figures marked EXAMPLE are for teaching only. | The notes for this step. |
| 01:41 | Crypto is a digital asset. | The two sides of the pair. |
| 01:48 | An exchange swaps dollars and crypto. | The two sides of the pair. |
| 01:58 | Cash is currency you can use. | Cash on one side, coin on the other. |
| 02:11 | Coin is the crypto itself. | The two sides of the pair. |
| 02:14 | An order is an instruction to buy or sell. | Sells at higher prices, buys at lower prices. |
| 02:26 | A spot account means the coin is yours. | The notes for this step. |
| 02:33 | A bot places and refills the orders. | Rules in, orders out. |
| 02:42 | Buys wait below the price. Sells wait above it. | Sells at higher prices, buys at lower prices. |
| 02:55 | The sells need coin already in the account. | Cash on one side, coin on the other. |
| 03:04 | A limit order waits at a price you choose. | Price lines from top to bottom, one gap at a time. |
| 03:15 | A fill is the trade at the line. | Sells at higher prices, buys at lower prices. |
| 03:22 | The ladder is the picture of waiting. | Price lines from top to bottom, one gap at a time. |
| 03:38 | Name three parts: range, levels, and stop. | The list for this part of the lesson. |
| 03:46 | The range is the top line and the bottom line. | The price path with both ends marked EXAMPLE. |
| 03:54 | The path is bitcoin's public daily closes. | The price path with both ends marked EXAMPLE. |
| 04:06 | Six gaps sit between seven lines. | Six gaps of about 900. |
| 04:24 | The levels are the prices where orders wait. | Price lines from top to bottom, one gap at a time. |
| 04:28 | Buys sit under the price you see now. | Sells at higher prices, buys at lower prices. |
| 04:40 | You choose the range, the gaps, and the money. | Rules in, orders out. |
| 04:45 | After a fill, the bot places the opposite order. | Price lines from top to bottom, one gap at a time. |
| 04:55 | You write the stop. The program does not pick it. | Top of the range and bottom of the range. |
| 05:06 | A market stall buys a little cheaper and sells a little dearer. | A stall: buys a little cheaper, sells a little dearer. |
| 05:26 | One buy and the later sell of that coin is one pair. | Sells at higher prices, buys at lower prices. |
| 05:46 | A fee is what the exchange charges on a fill. | The fee lines for this moment. |
| 05:55 | Both orders have to fill. | Sells at higher prices, buys at lower prices. |
| 06:02 | The daily close is the last price of the day. | UTC 00:00 beside the Sydney clock. |
| 06:37 | 11:00 in Sydney is the end of the UTC day in daylight saving. | A candle labelled High, Low and Close, dated 19 July 2023. |
| 06:41 | The example is a public bitcoin path. | A candle labelled High, Low and Close, dated 19 July 2023. |
| 06:54 | The close crossed the seven lines many times. | The public closes, with the range marked EXAMPLE. |
| 07:07 | Worked check: the window, the low, and the high. | The price path with both ends marked EXAMPLE. |
| 07:20 | A crossing is not a finished pair. | The public closes, with the range marked EXAMPLE. |
| 07:31 | A pair needs the buy and the later sell. | Sells at higher prices, buys at lower prices. |
| 07:43 | You can buy a fraction of a coin. | The worked gap: 0.01 coin, 900 times 0.01, then the two fees. |
| 07:49 | The gap times the coin size is the gross difference. | The worked gap: 0.01 coin, 900 times 0.01, then the two fees. |
| 07:55 | The example buy and the later sell are on neighbouring lines. | The worked gap: 0.01 coin, 900 times 0.01, then the two fees. |
| 08:12 | Each fee is a tenth of one percent of the whole trade. | The worked gap: 0.01 coin, 900 times 0.01, then the two fees. |
| 08:27 | About 8.46 is left on this worked pair. | The worked gap: 0.01 coin, 900 times 0.01, then the two fees. |
| 08:35 | If price leaves through the bottom, the pair never finishes. | The worked gap: 0.01 coin, 900 times 0.01, then the two fees. |
| 08:40 | Past prices on this page are not a forecast. | The notes for this step. |
| 08:46 | Watch what you hold when price leaves and stays out. | Cash on one side, coin on the other. |
| 09:00 | The way down matters most. | Sells at higher prices, buys at lower prices. |
| 09:07 | The stop is two daily closes outside the range. | Top of the range and bottom of the range. |
| 09:27 | This course uses two daily closes. | Top of the range and bottom of the range. |
| 09:38 | This is a teaching rule, not a recommendation. | The notes for this step. |
| 09:44 | On this path the close finished above the top. | The public closes, with the range marked EXAMPLE. |
| 09:52 | Through the top you hold cash. | Cash on one side, coin on the other. |
| 10:02 | The loss can keep growing until the stop acts. | Top of the range and bottom of the range. |
| 10:12 | A made-up path: three buys fill on the way down. | Three EXAMPLE buys: 276.30, 267.30 and 258.30 dollars. |
| 10:24 | The middle buy is one hundredth of the coin. | Three EXAMPLE buys: 276.30, 267.30 and 258.30 dollars. |
| 10:31 | The third buy is one hundredth of the coin. | Three EXAMPLE buys: 276.30, 267.30 and 258.30 dollars. |
| 10:37 | Three buys together are the cash used for the coin. | Three EXAMPLE buys: 276.30, 267.30 and 258.30 dollars. |
| 10:53 | The gap between cash out and coin value can keep growing. | EXAMPLE: 801.90 out, coin worth 720, down 81.90 before fees. |
| 10:59 | The bot does not predict the price. | EXAMPLE: 801.90 out, coin worth 720, down 81.90 before fees. |
| 11:09 | This lesson does not forecast a result. | The notes for this step. |
| 11:16 | A practice screen uses pretend money. | The list for this part of the lesson. |
| 11:27 | The course is a sequence of steps. | The next steps in the course. |
| 11:44 | Later steps are a paper test, checks, and written rules. | The next steps in the course. |
| 11:59 | Next you write a checklist on paper. | The list for this part of the lesson. |
| 12:03 | Keep one sentence: a grid waits inside a bounce. | Price lines from top to bottom, one gap at a time. |
| 12:17 | Check: why does a grid start with some coin? | Cash on one side, coin on the other. |
| 12:25 | Check: why is the net less than the gross? | The fee lines for this moment. |
| 12:34 | Check: the close is outside, and the next close is still outside. | Top of the range and bottom of the range. |
| 12:48 | Your turn, on paper. | The notes for this step. |
| 13:00 | Pause and write the answer before you go on. | The notes for this step. |
| 13:07 | Real money waits for a written test on paper. | The list for this part of the lesson. |
| 13:25 | Bring a notebook, and leave every secret off it. | The secrets that stay off the notes. |
| 13:36 | An API secret key can place trades. | The secrets that stay off the notes. |
| 13:48 | Nobody from this course will ask for a secret. | A rush, or a request for a secret. |
| 13:51 | The next lesson names the pair. | The two sides of the pair. |
| 13:57 | Recap: waiting buys under the price, waiting sells over it. | Sells at higher prices, buys at lower prices. |
| 14:10 | The example net is a teaching figure. | The fee lines for this moment. |
| 14:15 | Exit through the top and you hold mostly cash. | Cash on one side, coin on the other. |
| 14:22 | Two closes outside the range end the idea. | Top of the range and bottom of the range. |
| 14:31 | Next: what you are going to need. | The list for this part of the lesson. |

## BP-02

| Time | On-screen line | What the picture shows |
|---|---|---|
| 00:00 | Lesson two is what you are going to need. | The list for this part of the lesson. |
| 00:07 | This lesson is education only. | The notes for this step. |
| 00:17 | Money you put in can be lost. | Cash on one side, coin on the other. |
| 00:26 | A daily close is the last price of that day. | The public closes, with the range marked EXAMPLE. |
| 00:34 | No order is sent from this lesson. | The notes for this step. |
| 00:37 | Crypto is a digital coin, such as bitcoin. | Top of the range and bottom of the range. |
| 00:48 | A stop is the rule if price leaves the range. | The list for this part of the lesson. |
| 00:57 | By the end you fill in seven items on paper. | The list for this part of the lesson. |
| 01:10 | Seven items, each with a reason. | The list for this part of the lesson. |
| 01:23 | The notebook is the plan you can check later. | The list for this part of the lesson. |
| 01:29 | The pair says which coin is bought, and which currency pays. | The two sides of the pair. |
| 01:38 | The stop sentence says what you will do. | The notes for this step. |
| 01:43 | The pair in this course is bitcoin in US dollars. | The two sides of the pair. |
| 01:49 | That public series is not your account. | The public closes, with the range marked EXAMPLE. |
| 01:56 | Three words, before any number. | Top of the range and bottom of the range. |
| 02:02 | An order can wait for a price. | Price lines from top to bottom, one gap at a time. |
| 02:13 | A stop is two daily closes outside the range. | Top of the range and bottom of the range. |
| 02:22 | The figures from the first lesson are marked example. | The price path with both ends marked EXAMPLE. |
| 02:31 | A wallet is where the crypto is held. | The secrets that stay off the notes. |
| 02:37 | A private key can move your crypto. | The secrets that stay off the notes. |
| 02:49 | Never type a secret onto this page. | The secrets that stay off the notes. |
| 03:00 | A form that asks for a secret is not this lesson. | The secrets that stay off the notes. |
| 03:05 | Copy the range, not every day's price. | The price path with both ends marked EXAMPLE. |
| 03:09 | Six gaps of about the same width. | Six gaps of about 900. |
| 03:14 | Every close in the window stayed inside the range. | Six gaps of about 900. |
| 03:20 | Worked check: pair, range, gaps, stop, and example. | The list for this part of the lesson. |
| 03:28 | The stop has to be a sentence. | Top of the range and bottom of the range. |
| 03:38 | A notebook is what you can hold. | The notes for this step. |
| 03:47 | Open the notebook before any screen. | The notes for this step. |
| 03:55 | Write today's date, then the word example. | The notes for this step. |
| 04:07 | Write the pair first. | Base is bitcoin. Quote is US dollars. |
| 04:12 | This course uses the public bitcoin closes. | Base is bitcoin. Quote is US dollars. |
| 04:33 | Keep US dollars and Australian dollars in different columns. | US dollars and Australian dollars in two columns. |
| 04:47 | Do not mix a dollar price and an Australian fee on one row. | US dollars and Australian dollars in two columns. |
| 04:52 | Range is the top line and the bottom line. | US dollars and Australian dollars in two columns. |
| 05:06 | Levels are the lines between the upper edge and the lower edge. | Six gaps of about 900. |
| 05:13 | Name the range before you copy either line onto the page. | Top of the range and bottom of the range. |
| 05:24 | The stop sentence has to say what you will do. | The notes for this step. |
| 05:28 | The program puts waiting orders on, and takes them off. | Rules in, orders out. |
| 05:32 | Two daily closes outside the range end the example. | Rules in, orders out. |
| 05:40 | Then you stop the bot and cancel the waiting orders. | Rules in, orders out. |
| 05:48 | A deposit is money sent into the account. | Money sent into the account. |
| 05:58 | The exchange runs the identity check. | The venue asks who you are. |
| 06:10 | This course names no exchange and shows no balance. | The venue asks who you are. |
| 06:14 | AUSTRAC keeps a public register. | Search the public register before you sign up. |
| 06:30 | Listed means the business is on the register. | Search the public register before you sign up. |
| 06:38 | ASIC is the financial services regulator. | The regulator, and checking the current position. |
| 06:54 | Check ASIC for the current position. | The regulator, and checking the current position. |
| 07:01 | A second code sits beside the password. | The venue asks who you are. |
| 07:08 | Then look for a practice screen. | The list for this part of the lesson. |
| 07:16 | A fill is the waiting order actually trading. | The fee lines for this moment. |
| 07:27 | A grid uses orders that wait, so look at the maker charge first. | Fee arithmetic on 100 Australian dollars, then the 3.3 percent gap. |
| 07:34 | Worked example, both fees a tenth of one percent. | Fee arithmetic on 100 Australian dollars, then the 3.3 percent gap. |
| 07:53 | Add the two sides. | Fee arithmetic on 100 Australian dollars, then the 3.3 percent gap. |
| 07:58 | This fee row is Australian dollars. | Fee arithmetic on 100 Australian dollars, then the 3.3 percent gap. |
| 08:07 | If the gap is smaller than the fee, the pair costs more than it returns. | Fee arithmetic on 100 Australian dollars, then the 3.3 percent gap. |
| 08:20 | Divide the gap by the price. | Fee arithmetic on 100 Australian dollars, then the 3.3 percent gap. |
| 08:30 | A later lesson tests a gap against this fee. | Fee arithmetic on 100 Australian dollars, then the 3.3 percent gap. |
| 08:36 | A stablecoin is built to stay near one US dollar. | Cash on one side, coin on the other. |
| 08:51 | A journal is a dated record of every trade. | A journal row: Date, Amount, AUD value, Fee, filling as the words arrive. |
| 09:01 | The review note is a record of what happened. | A journal row: Date, Amount, AUD value, Fee, filling as the words arrive. |
| 09:05 | A swap can be treated like a sale. | A journal row: Date, Amount, AUD value, Fee, filling as the words arrive. |
| 09:15 | For every transaction, write the date, the amount, and the fee. | A journal row: Date, Amount, AUD value, Fee, filling as the words arrive. |
| 09:32 | The columns are the plan, then what happened. | A journal row: Date, Amount, AUD value, Fee, filling as the words arrive. |
| 09:48 | The Australian dollar column is for tax records. | A journal row: Date, Amount, AUD value, Fee, filling as the words arrive. |
| 10:04 | Leave two columns blank for now. | A journal row: Date, Amount, AUD value, Fee, filling as the words arrive. |
| 10:14 | This course never asks you for a secret. | A rush, or a request for a secret. |
| 10:28 | Moneysmart is the public guide for scam warnings. | A rush, or a request for a secret. |
| 10:36 | Read the notes out loud before you finish. | The list for this part of the lesson. |
| 10:46 | If a word has no definition, define it before you go on. | The secrets that stay off the notes. |
| 10:58 | Write example on the notebook. | The notes for this step. |
| 11:05 | Recap: seven items, each with a written fact. | The list for this part of the lesson. |
| 11:13 | Next: how a grid bot works, order by order. | The next steps in the course. |

## BP-03

| Time | On-screen line | What the picture shows |
|---|---|---|
| 00:00 | Lesson three walks one grid, order by order. | Price lines from top to bottom, one gap at a time. |
| 00:08 | This lesson is education only. | The notes for this step. |
| 00:18 | Money you put in can be lost. | Cash on one side, coin on the other. |
| 00:26 | The prices are public daily closes, marked example. | The public closes, with the range marked EXAMPLE. |
| 00:40 | A grid bot places orders that wait. | Top of the range and bottom of the range. |
| 00:49 | A limit order waits at a price you choose. | A limit order waits. A market order does not. |
| 01:00 | This lesson shows where the waiting orders sit. | Sells at higher prices, buys at lower prices. |
| 01:06 | By the end you walk one grid, order by order. | Price lines from top to bottom, one gap at a time. |
| 01:19 | Every figure in this lesson is marked example. | The notes for this step. |
| 01:24 | Range means only the top line and the bottom line. | Top of the range and bottom of the range. |
| 01:36 | A rung is one price line. | Price lines from top to bottom, one gap at a time. |
| 01:46 | On the shared example, both ends are marked. | The price path with both ends marked EXAMPLE. |
| 01:58 | A daily close is the last price of the day. | The public closes, with the range marked EXAMPLE. |
| 02:11 | A touch uses that close, not a midnight price. | The public closes, with the range marked EXAMPLE. |
| 02:16 | The gap arithmetic is marked example. | Six gaps of about 900. |
| 02:37 | Count the gaps, not the lines. | Six gaps of about 900. |
| 02:42 | The middle level is marked example. | Sells at higher prices, buys at lower prices. |
| 02:51 | One gap below the middle is a buy level. | Price lines from top to bottom, one gap at a time. |
| 03:07 | One gap above the middle is a sell level. | Price lines from top to bottom, one gap at a time. |
| 03:20 | Two gaps above the middle is the next sell. | Price lines from top to bottom, one gap at a time. |
| 03:36 | Lesson one followed the current price. | Sells at higher prices, buys at lower prices. |
| 03:51 | The two rules are not the same on every day. | The public closes, with the range marked EXAMPLE. |
| 04:08 | The middle split still calls that level a buy. | Sells at higher prices, buys at lower prices. |
| 04:16 | This example page uses the middle split. | Sells at higher prices, buys at lower prices. |
| 04:34 | A cross is the price touching a rung. | The public closes, with the range marked EXAMPLE. |
| 04:47 | The close crossed the middle ten times. | The public closes, with the range marked EXAMPLE. |
| 04:59 | Ten crosses are a count of touches. | The public closes, with the range marked EXAMPLE. |
| 05:03 | One day the example close sat below the middle. | The public closes, with the range marked EXAMPLE. |
| 05:14 | Buy levels wait below the middle. | Sells at higher prices, buys at lower prices. |
| 05:22 | That public path remained inside the two lines. | The price path with both ends marked EXAMPLE. |
| 05:43 | The path is marked example. | The price path with both ends marked EXAMPLE. |
| 05:49 | One step, with the arithmetic in the open. | Cash on one side, coin on the other. |
| 05:57 | This example uses one hundredth of a coin. | The fee lines for this moment. |
| 06:12 | Fees are not in that gross difference. | The fee lines for this moment. |
| 06:19 | Now write that same step as prices. | The fee lines for this moment. |
| 06:38 | The higher level, times the coin size, is the cash for that sell. | The fee lines for this moment. |
| 07:08 | The example fee is a tenth of one percent of each side. | The fee lines for this moment. |
| 07:22 | About 8.46 is left after the example fees. | The fee lines for this moment. |
| 07:27 | Mark every one of those prices example. | The notes for this step. |
| 07:42 | The drawing does not say the sell will arrive. | Sells at higher prices, buys at lower prices. |
| 07:46 | A swap can belong in the journal. | Journal columns for one trade. |
| 07:54 | Inventory is coin held against cash. | Cash on one side, coin on the other. |
| 08:03 | A sell can be written one rung higher. | Sells at higher prices, buys at lower prices. |
| 08:10 | One buy and the later sell of that coin is one pair. | Sells at higher prices, buys at lower prices. |
| 08:20 | A fill only swaps cash and coin. | Cash on one side, coin on the other. |
| 08:29 | The later sell, the fee, and the next price decide the outcome. | Sells at higher prices, buys at lower prices. |
| 08:34 | A bounce is not a result by itself. | The notes for this step. |
| 08:43 | A program asks for the top, the bottom, and how many gaps. | The list for this part of the lesson. |
| 08:52 | The program places what you wrote. | Rules in, orders out. |
| 09:00 | An API secret key can place trades. | The secrets that stay off the notes. |
| 09:18 | A stop is two daily closes outside the range. | Top of the range and bottom of the range. |
| 09:26 | This example ended past the upper line. | The public closes, with the range marked EXAMPLE. |
| 09:52 | On the way up, the sells can leave the page in cash. | Cash on one side, coin on the other. |
| 10:01 | Write the stop before you start. | The notes for this step. |
| 10:07 | One more example, still on paper. | Price lines from top to bottom, one gap at a time. |
| 10:16 | The first buy, times the coin size, is the cash swapped. | The fee lines for this moment. |
| 10:24 | The second buy is the next level down. | The sentence for this moment, with its own diagram. |
| 10:33 | Add the two buys. | The fee lines for this moment. |
| 10:44 | You now hold more coin and less cash. | Sells at higher prices, buys at lower prices. |
| 10:53 | The lower buy has a sell waiting one gap above. | Sells at higher prices, buys at lower prices. |
| 11:00 | The higher buy has a sell waiting one gap above. | Sells at higher prices, buys at lower prices. |
| 11:08 | If price rises only as far as the lower sell, the upper sell is still waiting. | Sells at higher prices, buys at lower prices. |
| 11:16 | Gap times coin size is the gross on that one pair. | The fee lines for this moment. |
| 11:36 | Do not treat the gross as a score. | The notes for this step. |
| 11:42 | Here is the cycle, one step at a time. | Sells at higher prices, buys at lower prices. |
| 11:49 | After that sell, a new buy can sit one rung lower. | Price lines from top to bottom, one gap at a time. |
| 11:58 | That is one completed pair only if both orders traded. | Sells at higher prices, buys at lower prices. |
| 12:11 | The three finished pairs sit on neighbouring levels. | Price lines from top to bottom, one gap at a time. |
| 12:35 | Under that split, no buy is still waiting when the window ends. | The public closes, with the range marked EXAMPLE. |
| 12:45 | Three is a count of this window only. | The notes for this step. |
| 12:49 | Buys above the middle are a different setup. | Sells at higher prices, buys at lower prices. |
| 12:54 | Check: a limit order waits at a price you choose. | A limit order waits. A market order does not. |
| 13:08 | Check: six gaps sit between seven levels. | Six gaps of about 900. |
| 13:22 | On paper, draw the top and the bottom. | The list for this part of the lesson. |
| 13:41 | Do not send an order from this lesson. | The notes for this step. |
| 13:51 | Recap: limit orders waiting inside the range. | Sells at higher prices, buys at lower prices. |
| 14:04 | Lesson one used the current price. | Sells at higher prices, buys at lower prices. |
| 14:10 | A cross is a touch. A fill is a trade. | The public closes, with the range marked EXAMPLE. |
| 14:19 | Next: market regimes. | The next steps in the course. |

