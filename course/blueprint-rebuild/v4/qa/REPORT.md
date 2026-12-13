# BP-04 to BP-11 v4 render report

Renderer: `course/blueprint-rebuild/v4` (voice_lessons.py, render.py, gates.py). Voice: Kokoro af_heart, speed 1.0. Media lives outside git (`/home/claude/out/bp-NN/`).

| Lesson | Length | Overall | Format | Loudness | Holds | Text | Layout | Script | Compliance | Silence |
|---|---|---|---|---|---|---|---|---|---|---|
| BP-04 | 11:40 | 8.62 | pass | pass (-14.0 LUFS, -1.2 dBTP) | pass (max 7.702 s) | pass (min 28 px) | pass | pass (1891 words) | pass | pass |
| BP-05 | 11:14 | 8.62 | pass | pass (-14.0 LUFS, -1.4 dBTP) | pass (max 7.394 s) | pass (min 28 px) | pass | pass (1682 words) | pass | pass |
| BP-06 | 11:45 | 8.62 | pass | pass (-14.0 LUFS, -1.4 dBTP) | pass (max 7.348 s) | pass (min 28 px) | pass | pass (1817 words) | pass | pass |
| BP-07 | 10:38 | 8.62 | pass | pass (-14.0 LUFS, -1.4 dBTP) | pass (max 7.39 s) | pass (min 28 px) | pass | pass (1739 words) | pass | pass |
| BP-08 | 12:46 | 8.62 | pass | pass (-14.0 LUFS, -1.4 dBTP) | pass (max 7.726 s) | pass (min 28 px) | pass | pass (1954 words) | pass | pass |
| BP-09 | 11:22 | 8.62 | pass | pass (-14.0 LUFS, -1.4 dBTP) | pass (max 7.73 s) | pass (min 28 px) | pass | pass (1738 words) | pass | pass |
| BP-10 | 12:15 | 8.62 | pass | pass (-14.0 LUFS, -1.4 dBTP) | pass (max 7.589 s) | pass (min 28 px) | pass | pass (1756 words) | pass | pass |
| BP-11 | 14:22 | 8.62 | pass | pass (-14.0 LUFS, -1.4 dBTP) | pass (max 7.307 s) | pass (min 28 px) | pass | pass (2036 words) | pass | pass |

## Area scores (BP-01 review rubric)

| Lesson | Layout | Typography | Pacing | Frozen | Clutter | Overflow | Audio | Music | Picture share |
|---|---|---|---|---|---|---|---|---|---|
| BP-04 | 9 | 9 | 8 | 9 | 8 | 9 | 9 | 8 | 0.7 |
| BP-05 | 9 | 9 | 8 | 9 | 8 | 9 | 9 | 8 | 0.72 |
| BP-06 | 9 | 9 | 8 | 9 | 8 | 9 | 9 | 8 | 0.81 |
| BP-07 | 9 | 9 | 8 | 9 | 8 | 9 | 9 | 8 | 0.85 |
| BP-08 | 9 | 9 | 8 | 9 | 8 | 9 | 9 | 8 | 0.82 |
| BP-09 | 9 | 9 | 8 | 9 | 8 | 9 | 9 | 8 | 0.83 |
| BP-10 | 9 | 9 | 8 | 9 | 8 | 9 | 9 | 8 | 0.75 |
| BP-11 | 9 | 9 | 8 | 9 | 8 | 9 | 9 | 8 | 0.74 |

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

- BP-04: {'title': 1, 'disclaimer': 6, 'keyline': 73, 'hero': 27, 'illustration': 12, 'chart': 25, 'end': 2}
- BP-05: {'title': 1, 'disclaimer': 6, 'illustration': 20, 'keyline': 61, 'chart': 24, 'hero': 21, 'end': 2}
- BP-06: {'title': 1, 'disclaimer': 6, 'illustration': 44, 'hero': 13, 'keyline': 38, 'chart': 36, 'end': 2}
- BP-07: {'title': 1, 'disclaimer': 6, 'illustration': 45, 'keyline': 32, 'chart': 22, 'hero': 14, 'end': 3}
- BP-08: {'title': 1, 'disclaimer': 6, 'illustration': 42, 'keyline': 42, 'hero': 17, 'chart': 42, 'end': 2}
- BP-09: {'title': 1, 'disclaimer': 6, 'hero': 18, 'illustration': 38, 'keyline': 37, 'chart': 29, 'end': 3}
- BP-10: {'title': 1, 'disclaimer': 6, 'illustration': 32, 'keyline': 60, 'hero': 14, 'chart': 27, 'end': 2}
- BP-11: {'title': 1, 'hero': 14, 'disclaimer': 7, 'illustration': 35, 'keyline': 73, 'chart': 40, 'end': 2}

## Illustrations

The 316 empty code placeholders in BP-05 to BP-11 were replaced with plates from the illustration engine. Every plate passed OCR at 2x (no small text, no extra numbers, no profit claim, ink above 8%) and a visual review of the plate types: one idea, an EXAMPLE stamp, labels clear of that stamp. Picture share is the pacing input. BP-11 moved from 0.60 to 0.74. BP-05 to BP-10 sit between 0.72 and 0.85. Pacing is 8 on every lesson.

## Title art

The full title poster is deleted. It printed "Consistent returns" and "Proven strategy". The only logo file is `course/images/style-ref/gridbot-builder-wordmark.png`, the 500x124 crop. Renderers refuse the old filename and any 1024x1536 poster.
