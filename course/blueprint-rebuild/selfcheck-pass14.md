# Pass 14 self-check

The caption-echo sublines are deleted. `marks.paint` is no longer called, so nothing copies the caption onto the card.

H12 below is `h12()` from holds12.py on the 1080p masters, 2 fps, luma, 480×270, region y 112–691. Echo lines are not in the picture, so there is nothing to mask.

## Raw result, 2 fps

```
bp-01  events 164  gaps >= 8.0s  22  longest 18.0s at 06:28
bp-02  events 135  gaps >= 8.0s  18  longest 14.0s at 10:14 and 04:19
bp-03  events 157  gaps >= 8.0s  28  longest 16.0s at 05:22
```

Ten longest gaps:

| BP-01 | BP-02 | BP-03 |
|---|---|---|
| 18.0s 06:28 | 14.0s 10:14 | 16.0s 05:22 |
| 17.0s 09:27 | 14.0s 04:19 | 15.5s 03:35 |
| 15.0s 00:17 | 11.5s 02:49 | 15.0s 09:46 |
| 14.0s 12:34 | 11.5s 02:37 | 14.0s 13:08 |
| 13.5s 08:26 | 11.5s 00:05 | 13.0s 10:16 |
| 13.5s 06:01 | 11.0s 03:55 | 12.5s 11:58 |
| 12.5s 13:57 | 10.5s 05:48 | 12.0s 12:37 |
| 12.5s 07:55 | 10.0s 10:36 | 11.0s 04:47 |
| 12.5s 02:42 | 10.0s 03:28 | 11.0s 03:56 |
| 12.0s 11:51 | 10.0s 02:03 | 11.0s 03:24 |

No gap in this list is exactly 8.000 s. The hold gate is still not met.

2 fps shifted by 0.25 s, and 4 fps, were not run on these masters.

Loudness on the WROTE line: −14.3 / −1.1, −14.4 / −1.0, −14.4 / −1.0. The audio stream matches Pass 13.

## What the masters show

- The underlined caption copies at y≈640 are gone.
- BP-01 01:15: the top path is labelled "Buys are idle." A second path leaves through the bottom, labelled "Coin held, worth less." "Bottom of the range" stays on the bottom line.
- BP-01 07:37: "Later sell" and "Buy" sit in the gap between the rungs.
- BP-02 09:59: the big box reads "Years / Five years."
- BP-03 13:12 was re-rendered so the check draws seven level lines and the six gaps between them.
- BP-03 09:49 draws a second close above the top line, clear of the 33,086 label.

## Real gaps

Figure coverage, text-only share, and narration match were not re-scored with the OCR timeline. The H12 counts above are the gap. Several cards still sit still for 10–18 seconds because the figure for that sentence does not gain a new line, rung, or label during the sentence. Those stretches are listed above. They are not filled with a copied caption.
