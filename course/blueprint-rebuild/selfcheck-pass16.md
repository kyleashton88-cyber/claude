# Pass 16 self-check

The right-edge keyword widget is gone, and so are the labelled rules that were stamped on a 5-second beat. Holds are filled by the figure the sentence is teaching: a rung, a dot, a sum, a column, or a highlight, drawn when that word is spoken.

H12 is `h12()` from the Pass 12 `holds12.py`, on the 1080p masters, luma scaled to 480×270, region y 112–691. Nothing is masked. The same function is used at 2 fps, at 2 fps shifted by 0.25 s, and at 4 fps.

Widget scan (the Pass 15 detector: a short bright rule at master x 1688–1872, dark on both sides): 0 frames on all three films.

## Raw counts

```
bp-01  2fps        frames 1777  events 234  gaps >= 8.0s  0  gaps 7.5–8.0s  0  longest 7.00s at 11:48.00
bp-01  2fps+0.25   frames 1777  events 235  gaps >= 8.0s  0  gaps 7.5–8.0s  0  longest 7.00s at 11:48.50
bp-01  4fps        frames 3553  events 236  gaps >= 8.0s  0  gaps 7.5–8.0s  0  longest 7.00s at 11:48.00

bp-02  2fps        frames 1381  events 197  gaps >= 8.0s  0  gaps 7.5–8.0s  0  longest 7.00s at 01:49.00
bp-02  2fps+0.25   frames 1381  events 200  gaps >= 8.0s  0  gaps 7.5–8.0s  0  longest 7.00s at 01:49.50
bp-02  4fps        frames 2761  events 198  gaps >= 8.0s  0  gaps 7.5–8.0s  0  longest 7.00s at 01:49.00

bp-03  2fps        frames 1752  events 233  gaps >= 8.0s  0  gaps 7.5–8.0s  0  longest 7.00s at 12:49.00
bp-03  2fps+0.25   frames 1752  events 239  gaps >= 8.0s  0  gaps 7.5–8.0s  0  longest 7.00s at 12:49.50
bp-03  4fps        frames 3503  events 241  gaps >= 8.0s  0  gaps 7.5–8.0s  0  longest 7.00s at 12:49.00
```

No gap is longer than 7.0 s. No gap is exactly 8.000 s. Nothing sits in the 7.5–8.0 s band. The longest run of exactly 5.000 s (150 frames) is 2.

## Ten longest gaps

2 fps:

| BP-01 | BP-02 | BP-03 |
|---|---|---|
| 7.00s 11:48.00 | 7.00s 01:49.00 | 7.00s 12:49.00 |
| 7.00s 11:09.00 | 7.00s 01:16.00 | 7.00s 10:37.00 |
| 7.00s 07:06.00 | 6.50s 06:36.00 | 7.00s 06:09.50 |
| 7.00s 05:32.00 | 6.50s 06:13.50 | 7.00s 01:39.00 |
| 7.00s 02:44.00 | 6.50s 01:56.00 | 7.00s 01:12.00 |
| 7.00s 01:34.00 | 6.00s 11:20.50 | 6.50s 11:44.00 |
| 6.50s 13:10.50 | 6.00s 11:03.00 | 6.50s 11:37.50 |
| 6.50s 11:41.50 | 6.00s 10:57.00 | 6.50s 11:09.00 |
| 6.50s 09:51.50 | 6.00s 08:12.00 | 6.50s 08:03.00 |
| 6.50s 09:45.00 | 6.00s 05:18.00 | 6.50s 03:17.50 |

2 fps shifted by 0.25 s:

| BP-01 | BP-02 | BP-03 |
|---|---|---|
| 7.00s 11:48.50 | 7.00s 01:49.50 | 7.00s 12:49.50 |
| 7.00s 11:09.50 | 7.00s 01:16.50 | 7.00s 10:37.50 |
| 7.00s 07:06.50 | 6.50s 06:36.50 | 7.00s 06:10.00 |
| 7.00s 04:48.50 | 6.50s 06:14.00 | 7.00s 01:39.50 |
| 7.00s 02:44.50 | 6.50s 01:56.50 | 7.00s 01:12.50 |
| 7.00s 01:34.50 | 6.00s 11:03.50 | 6.50s 11:44.50 |
| 6.50s 11:42.00 | 6.00s 10:57.50 | 6.50s 11:38.00 |
| 6.50s 09:52.00 | 6.00s 08:12.50 | 6.50s 11:09.50 |
| 6.50s 09:45.50 | 6.00s 05:18.50 | 6.50s 03:18.00 |
| 6.50s 09:20.50 | 6.00s 04:38.50 | 6.50s 01:52.50 |

4 fps:

| BP-01 | BP-02 | BP-03 |
|---|---|---|
| 7.00s 11:48.00 | 7.00s 01:49.00 | 7.00s 12:49.00 |
| 7.00s 11:09.00 | 6.75s 01:16.25 | 7.00s 06:09.50 |
| 7.00s 07:06.00 | 6.50s 06:36.00 | 7.00s 01:12.00 |
| 7.00s 05:32.00 | 6.50s 06:13.50 | 6.75s 10:37.25 |
| 7.00s 02:44.25 | 6.50s 05:06.50 | 6.75s 01:39.25 |
| 7.00s 01:34.00 | 6.50s 01:56.00 | 6.50s 11:44.00 |
| 6.50s 11:41.50 | 6.25s 01:10.00 | 6.50s 11:37.50 |
| 6.50s 09:51.50 | 6.00s 11:20.50 | 6.50s 11:09.00 |
| 6.50s 09:45.00 | 6.00s 11:03.00 | 6.50s 08:03.00 |
| 6.50s 09:20.00 | 6.00s 10:57.00 | 6.50s 03:17.50 |

## Gap-length histogram

The most common length at 2 fps is 12.8% of BP-01's gaps, 14.2% of BP-02's, and 11.6% of BP-03's. No length is above 15%. At 4 fps those shares fall to 8.5% / 9.6% / 7.9%. Exactly 5.0 s still occurs, and the longest run of it is 2.

## OCR gates

One frame a second. The figure crop is y 80–720, so the headline is in the crop and the burned caption is not. A line whose whole text is inside the nearby caption is dropped, the way Creative Studio drops an echo. A second counts when the caption has at least two content words and the figure shares a 5-character prefix with one of them. A content word is four letters or more, outside the stop list, or a number of three digits or more.

| Gate | Bar | BP-01 | BP-02 | BP-03 |
|---|---|---|---|---|
| Narration match, caption method | ≥85% | 85.5% (759/888) | 85.5% (588/688) | 85.8% (751/875) |

Rules sit under the label, clear of the glyphs. Spoken amounts use the caption's words, so "267 dollars and 30 cents" is the label when that is what is said. The longest remaining misses are BP-01 14:39 (9 s) and 03:53 (8 s), BP-02 11:19 (9 s) and 04:58 (8 s), BP-03 01:36 (7 s) and 02:00 (7 s).

## Loudness and audio

Audio bitstream MD5 matches the Pass 15 masters on all three films (`ba1db8d1…`, `be6f45a2…`, `633a0cc1…`). Integrated loudness is therefore unchanged: BP-01 −14.3 LUFS / −1.1 dBTP, BP-02 −14.4 / −1.0, BP-03 −14.4 / −1.0. 1920×1080 at 30 fps.

## What fills each Pass 15 hold

The step is the thing the caption is naming. Times are film time.

BP-01. 00:17 coin falling, then "all the money", then public prices. 00:58 the band, the bounce, three limit-order rungs, then "Stop, outside the band" under the bottom line. 01:58 dollars, then the stablecoin at one dollar, then the drop. 02:42 buy chips under the price, sell chips above it, then the range. 03:53 the two lines and the path between them. 04:55 the notebook rule, then the crossed "the bot does not decide". 05:17 the bounce, then the buy dot. 05:26–05:47 the buy dot, the sell dot one rung up, the join, and the label "one pair". 06:01 the UTC clock, then 11:00 Sydney. 06:18 the wick and the body. 06:28 high, low, close, and 19 July 2023. 07:34 buy and later sell between the rungs, then 0.01, then the bottom exit. 07:55 the 17 August buy and the 29 August sell, then the gap and the two fees. 08:31 the unfinished pair and the coin still held. 09:27 the two closes, with "Stop" 40 px under the arrow. 10:08–10:38 the three buy dots and the lines 276.30, 267.30, 258.30, then 801.90. 12:25 the 9.00 against about 8.46. 12:34 Close 1 and Close 2 above the top. 13:57 buys below, sells above, then the fee.

BP-02. 00:06 the two panels, general information and not personal advice, on screen before 00:15. 00:17 the coin and the fall. 00:26 the daily close. 02:03 the ladder and the gap. 02:22 the example page, the wallet with coins at 02:31, the private key at 02:36.9. 02:37 the key, then the API secret, then the arrow out. 02:49 the blank page. 03:28 the two closes. 03:47 the notebook. 03:55 the date and the word example. 04:24 base and quote. 04:44 the two currency columns. 05:40 the stop sentence. 05:48 the deposit arrow, which stops before the Account border. 06:46 ASIC. 06:58 the second code, then paper, then maker and taker, then 0.1 percent and 20 cents. 08:48 the journal columns filling one row at a time. 10:14 the read-back list. 10:57 the seven items.

BP-03. 00:40 waiting orders between the two lines. 01:24 the top and the bottom, then a fill. 02:42 the middle at 27,630, buys below, sells above, the 900 gap. 03:35 the middle split. 03:56 the 26,050 close under the middle. 04:08 26,730 kept as a buy. 04:47 ten crosses. 05:13 buys below and sells above. 05:22 the path inside 24,930 and 30,331, then the ten crosses still inside. 06:02 `900 × 0.01 = 9`, then "9 is the gross difference". 08:10 the joined pair. 08:20 cash swapped for coin. 09:35 the 33,086 close, then `33,086 − 30,331 = 2,755`, then Close 2. 10:16 the 267.30 line, then 258.30, then `267.30 + 258.30 = 525.60`. 11:00 the higher buy and the sell one gap up. 11:16 the 9 dollars gross again. 11:58 the three finished pairs. 12:11 the three pairs, the outline, and the grey side. 13:08 seven levels, then the label "Six gaps", then "Ten touches". 13:28 the top, the bottom, the middle, three buys and three sells.

Stretches that only became still once the 5-second stamps were removed get the same treatment: the buy and the sell as a swap, the bot not chasing, the dated window, the two closes, the October close, the second code, the maker and taker fees, the market order, the opening orders, and the limit-order check.

## Honest gaps

Narration clears 85% with a small margin: 85.5 / 85.5 / 85.8. A few stretches still miss, where the figure's words do not share a stem with that sentence, or the only clean line is the caption itself and is dropped as an echo.

The longest hold on every film, at every sampling, is 7.0 s. That is the ceiling asked for. Several gaps land on exactly 7.0 s. They are not a 7.5–8.0 s cluster, and they are not three identical lengths in a row.

On BP-01 the pair join runs from the top of the buy dot up to the sell dot. It does not cross the buy rung. The buy dot itself still sits on that rung.
