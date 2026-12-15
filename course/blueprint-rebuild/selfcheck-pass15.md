# Pass 15 self-check

H12 is `h12()` from holds12.py / holds12x.py on the 1080p masters. Luma, area-scaled to 480×270, region y 112–691. Nothing is masked. The same function is used at 2 fps, at 2 fps shifted by 0.25 s, and at 4 fps (the 20 s repeat window scales with the frame rate).

## Raw counts

```
bp-01  2fps        frames 1777  events 248  gaps >= 8.0s  0  gaps >= 6.5s  0  longest 5.50s at 14:38.50
bp-01  2fps+0.25   frames 1777  events 246  gaps >= 8.0s  0  gaps >= 6.5s  0  longest 6.00s at 14:38.75
bp-01  4fps        frames 3554  events 252  gaps >= 8.0s  0  gaps >= 6.5s  0  longest 6.00s at 14:38.25

bp-02  2fps        frames 1381  events 194  gaps >= 8.0s  0  gaps >= 6.5s  0  longest 5.50s at 11:20.50
bp-02  2fps+0.25   frames 1381  events 192  gaps >= 8.0s  0  gaps >= 6.5s  1  longest 6.50s at 04:07.25
bp-02  4fps        frames 2762  events 194  gaps >= 8.0s  0  gaps >= 6.5s  0  longest 6.00s at 11:20.25

bp-03  2fps        frames 1752  events 235  gaps >= 8.0s  0  gaps >= 6.5s  0  longest 6.00s at 14:26.00
bp-03  2fps+0.25   frames 1752  events 234  gaps >= 8.0s  0  gaps >= 6.5s  0  longest 6.25s at 00:00.00
bp-03  4fps        frames 3503  events 240  gaps >= 8.0s  0  gaps >= 6.5s  0  longest 6.00s at 14:25.75
```

No gap is 8.0 s or longer. No gap is exactly 8.000 s. The longest measured gap is 6.50 s, on BP-02 at the 0.25 s shift.

## Ten longest gaps

2 fps:

| BP-01 | BP-02 | BP-03 |
|---|---|---|
| 5.50s 14:38.50 | 5.50s 11:20.50 | 6.00s 14:26.00 |
| 5.50s 14:22.00 | 5.50s 11:13.00 | 5.50s 14:19.00 |
| 5.50s 14:15.00 | 5.50s 11:05.00 | 5.50s 14:10.00 |
| 5.50s 14:09.50 | 5.50s 10:58.00 | 5.50s 14:04.00 |
| 5.50s 13:51.00 | 5.50s 09:53.50 | 5.50s 13:56.50 |
| 5.50s 13:00.00 | 5.50s 08:41.50 | 5.50s 13:51.00 |
| 5.50s 12:53.50 | 5.50s 06:04.00 | 5.50s 12:21.00 |
| 5.50s 12:48.00 | 5.50s 05:58.50 | 5.50s 11:49.00 |
| 5.50s 12:17.00 | 5.50s 04:58.00 | 5.50s 11:08.00 |
| 5.50s 12:03.00 | 5.50s 03:20.00 | 5.50s 10:53.00 |

2 fps shifted by 0.25 s:

| BP-01 | BP-02 | BP-03 |
|---|---|---|
| 6.00s 14:38.75 | 6.50s 04:07.25 | 6.25s 00:00.00 |
| 5.75s 00:00.00 | 6.25s 00:00.00 | 6.00s 14:26.25 |
| 5.50s 14:22.75 | 6.00s 11:20.75 | 6.00s 06:33.25 |
| 5.50s 14:15.75 | 6.00s 05:58.75 | 5.50s 14:19.75 |
| 5.50s 14:10.25 | 5.50s 11:13.75 | 5.50s 14:10.75 |
| 5.50s 13:51.75 | 5.50s 11:05.75 | 5.50s 14:04.75 |
| 5.50s 13:00.75 | 5.50s 10:58.75 | 5.50s 13:57.25 |
| 5.50s 12:54.25 | 5.50s 09:54.25 | 5.50s 13:51.75 |
| 5.50s 12:48.75 | 5.50s 09:48.75 | 5.50s 12:21.75 |
| 5.50s 12:17.75 | 5.50s 09:27.75 | 5.50s 12:16.25 |

4 fps:

| BP-01 | BP-02 | BP-03 |
|---|---|---|
| 6.00s 14:38.25 | 6.00s 11:20.25 | 6.00s 14:25.75 |
| 5.75s 14:15.00 | 5.75s 06:04.00 | 5.75s 14:04.00 |
| 5.75s 08:40.00 | 5.75s 05:58.25 | 5.75s 06:48.75 |
| 5.50s 14:22.00 | 5.50s 11:13.00 | 5.50s 14:19.00 |
| 5.50s 13:51.00 | 5.50s 11:05.00 | 5.50s 14:10.00 |
| 5.50s 13:00.00 | 5.50s 10:58.00 | 5.50s 13:56.50 |
| 5.50s 12:53.50 | 5.50s 09:48.25 | 5.50s 13:51.00 |
| 5.50s 12:48.00 | 5.50s 08:41.50 | 5.50s 11:49.00 |
| 5.50s 12:17.00 | 5.50s 04:58.00 | 5.50s 11:08.00 |
| 5.50s 12:03.00 | 5.50s 03:20.00 | 5.50s 10:53.00 |

## OCR gates

One frame a second, tesseract `--psm 6`, `OMP_THREAD_LIMIT=1`. Text-only uses textonly12.py (a roundel or a disc counts as text). Narration is the caption method in sync3.py, with any line whose words are at least 80% the ±3 s caption taken out of the card first.

| Gate | Bar | BP-01 | BP-02 | BP-03 |
|---|---|---|---|---|
| Text-only share | under 35% | 11.5% | 12.3% | 3.3% |
| Text-only run | none over 15 s | longest 14 s at 00:32 | longest 15 s at 02:22 | longest 10 s at 14:26 |
| Narration match, echoes removed | ≥85% | 89.6% | 93.3% | 85.6% |
| Figure teaches the line, 12 even samples | ≥70% | 11/12 | 12/12 | 12/12 |

The one BP-01 miss in the hand sample is 04:33. The caption is on sells waiting above the price, and the card is showing the cash side of the pair.

echo.py still flags short lines in the figure whose words are also in the caption. They are the figure's own labels (for example "Bottom of the range", "Keep withdrawal permissions off.", "Search it before you sign up."), not a second copy of the caption under the card. The content gate reported 0 caption echoes on all three films. There is no underlined caption strip at y≈640.

## Loudness and audio

WROTE line: BP-01 −14.3 LUFS / −1.1 dBTP, BP-02 −14.4 / −1.0, BP-03 −14.4 / −1.0. The audio bitstream MD5 matches Pass 14 on all three films (`ba1db8d1…`, `be6f45a2…`, `633a0cc1…`).

## Honest gaps

The 6.50 s gap on BP-02 at 04:07 is one sample phase. At 2 fps the same stretch is 5.50 s, and at 4 fps it is under 6.00 s. The openings on the shifted sample (BP-01 5.75 s, BP-02 6.25 s, BP-03 6.25 s) are the time from the first frame to the first qualifying change.
