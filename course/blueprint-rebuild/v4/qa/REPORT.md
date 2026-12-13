# BP-04 to BP-11 v4 render report

Renderer: `course/blueprint-rebuild/v4` (voice_lessons.py, render.py, gates.py). Voice: Kokoro af_heart, speed 1.0. Media lives outside git (`/home/claude/out/bp-NN/`).

| Lesson | Length | Overall | Format | Loudness | Holds | Text | Layout | Script | Compliance | Silence |
|---|---|---|---|---|---|---|---|---|---|---|
| BP-04 | 11:43 | 8.62 | pass | pass (-14.0 LUFS, -1.2 dBTP) | pass (max 7.371 s) | pass (min 32 px) | pass | pass (1891 words) | pass | pass |
| BP-05 | 11:16 | 8.62 | pass | pass (-14.0 LUFS, -1.4 dBTP) | pass (max 7.394 s) | pass (min 30 px) | pass | pass (1682 words) | pass | pass |
| BP-06 | 11:48 | 8.62 | pass | pass (-14.0 LUFS, -1.4 dBTP) | pass (max 7.348 s) | pass (min 32 px) | pass | pass (1817 words) | pass | pass |
| BP-07 | 10:40 | 8.62 | pass | pass (-14.0 LUFS, -1.4 dBTP) | pass (max 7.39 s) | pass (min 30 px) | pass | pass (1739 words) | pass | pass |
| BP-08 | 12:48 | 8.62 | pass | pass (-14.0 LUFS, -1.4 dBTP) | pass (max 7.365 s) | pass (min 32 px) | pass | pass (1954 words) | pass | pass |
| BP-09 | 11:24 | 8.62 | pass | pass (-14.0 LUFS, -1.4 dBTP) | pass (max 7.395 s) | pass (min 30 px) | pass | pass (1738 words) | pass | pass |
| BP-10 | 12:17 | 8.62 | pass | pass (-14.0 LUFS, -1.4 dBTP) | pass (max 7.291 s) | pass (min 32 px) | pass | pass (1756 words) | pass | pass |
| BP-11 | 14:24 | 8.62 | pass | pass (-14.0 LUFS, -1.4 dBTP) | pass (max 7.307 s) | pass (min 30 px) | pass | pass (2036 words) | pass | pass |

## Area scores (BP-01 review rubric)

| Lesson | Layout | Typography | Pacing | Frozen | Clutter | Overflow | Audio | Music | Picture share |
|---|---|---|---|---|---|---|---|---|---|
| BP-04 | 9 | 9 | 8 | 9 | 8 | 9 | 9 | 8 | 0.68 |
| BP-05 | 9 | 9 | 8 | 9 | 8 | 9 | 9 | 8 | 0.71 |
| BP-06 | 9 | 9 | 8 | 9 | 8 | 9 | 9 | 8 | 0.82 |
| BP-07 | 9 | 9 | 8 | 9 | 8 | 9 | 9 | 8 | 0.85 |
| BP-08 | 9 | 9 | 8 | 9 | 8 | 9 | 9 | 8 | 0.82 |
| BP-09 | 9 | 9 | 8 | 9 | 8 | 9 | 9 | 8 | 0.83 |
| BP-10 | 9 | 9 | 8 | 9 | 8 | 9 | 9 | 8 | 0.77 |
| BP-11 | 9 | 9 | 8 | 9 | 8 | 9 | 9 | 8 | 0.75 |

Picture share counts hero cards, charts and illustrations fully and a generic diagram card as half. Pacing 9 needs 0.85, 8 needs 0.60, 7 needs 0.45.

## What changed to pass each gate

- **format**: Encoder set to 1920x1080, 30 fps, H.264 High (CRF 18), AAC 320 kbps 48 kHz stereo.
- **loudness**: Two-pass loudnorm to -14 LUFS with a -1.5 dBTP ceiling, then a limiter (was -16 LUFS on BP-01 to BP-03).
- **silence**: Original pad bed about 17 dB under the voice fills every pause; no bare silence.
- **holds**: Beats packed from the real voice timings to 7.4 s or less; a long sentence is split across pictures; disclaimer beats mark the line being read so freezedetect sees each change.
- **text**: Every line goes through one text function that refuses anything under 28 px; illustrations are used only if they passed OCR (2x) and a visual review.
- **layout**: Every line is measured into its box and the frame margins; the old open that printed the title twice is gone (title card only); the disclaimer card does not repeat the footer; no card overflows.
- **script**: Narration is the signed BP-NN-APPROVED.md spoken script, checked word for word after voicing.
- **compliance**: Screen text checked for names, Market Pros, and profit, income or guarantee claims.

## Beat mix

- BP-04: {'title': 1, 'disclaimer': 6, 'keyline': 77, 'hero': 27, 'illustration': 8, 'chart': 25, 'end': 2, 'lockup': 1}
- BP-05: {'title': 1, 'disclaimer': 6, 'illustration': 20, 'keyline': 61, 'chart': 24, 'hero': 21, 'end': 2, 'lockup': 1}
- BP-06: {'title': 1, 'disclaimer': 6, 'illustration': 44, 'hero': 13, 'keyline': 38, 'chart': 36, 'end': 2, 'lockup': 1}
- BP-07: {'title': 1, 'disclaimer': 6, 'illustration': 45, 'keyline': 32, 'chart': 22, 'hero': 14, 'end': 3, 'lockup': 1}
- BP-08: {'title': 1, 'disclaimer': 6, 'illustration': 42, 'keyline': 42, 'hero': 17, 'chart': 42, 'end': 2, 'lockup': 1}
- BP-09: {'title': 1, 'disclaimer': 6, 'hero': 18, 'illustration': 38, 'keyline': 37, 'chart': 29, 'end': 3, 'lockup': 1}
- BP-10: {'title': 1, 'disclaimer': 6, 'illustration': 32, 'keyline': 60, 'hero': 14, 'chart': 27, 'end': 2, 'lockup': 1}
- BP-11: {'title': 1, 'hero': 14, 'disclaimer': 7, 'illustration': 35, 'keyline': 73, 'chart': 40, 'end': 2, 'lockup': 1}

## Visual fix pass

End card: a large GridBot Builder lockup plus the disclaimer footer follows the next-lesson card for 3.5 seconds.
Stop, daily-close, and gap plates pin labels to the rails, the path, and the space between rungs. A unit test checks those coordinates.
Fee pies no longer appear on dollar or journal lines. Fourth-row and blank-size lines have their own plates.
BP-08's fourth-row card and the three monitoring questions are filled in. BP-04's three off-style frames are house cards, and the word signal is gone.
Footer ink sits 46px above the bottom edge at 40px, so a descender clears the 45px floor. Text-to-text and plate-to-text cuts dip to the background for 0.2s.
BP-10 at 0:41 says "bigger feeling" in the signed script, so the caption was left as spoken.

## Pass 3 frame fixes

Spoken audio is the existing master, reused byte for byte. BP-06 was not rendered again.
BP-04 6:30 uses the daily closing-price calendar. BP-04 3:49 keeps the break line inside its plate. BP-04 7:30 and 7:36 are house cards with 96px side margins.
BP-08 4:30 puts Path on the price path and Rail on the top rail. A unit test checks that placement when the label list is shuffled.
BP-08 12:30 reads Look, Name, Next. BP-07 2:30 and 8:07 are filled teaching diagrams. Headlines on BP-05, BP-09, BP-10, and BP-11 match the checked frames.
