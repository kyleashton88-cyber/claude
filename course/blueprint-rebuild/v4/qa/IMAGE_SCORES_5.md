# The five previously unscored images, BP-04 to BP-11

Scored 10 Dec 2026 (AEDT) against the existing rubric (`blueprint-image-qa/REPORT.md`, `skills/image-quality-standard`):
clarity / composition / craft / brand / legibility / character / label accuracy, 1 to 5. Pass = every category 4 or
more and no hard fail. "-" means the category does not apply.

## Shared across all eight lessons

| Image | Scores | Result | Notes |
|---|---|---|---|
| Title art, full cover (retired, file deleted) | 4 / 4 / 4 / 3 / 2 / 4 / 1 | **FAIL** (hard fail) | Printed "Consistent returns" and "Proven strategy", coin logos and an author name. The file is deleted. Code refuses that filename and any 1024x1536 poster. |
| Title art, GRID BOT BUILDER wordmark crop only (`course/images/style-ref/gridbot-builder-wordmark.png`) | 5 / 5 / 4 / 5 / 4 / - / 5 | PASS | The only logo file left. 500x124 crop. The letter-spaced "BUILDER" is logo art, not text; it reads at 150 px on the title card and is a logo mark in the 58 px header. |
| Mascot (`course/images/mascot/blueprint-mascot.png`) | 5 / 5 / 5 / 5 / - / 5 / - | PASS | Dark background keyed out; never cropped. |

## Per lesson (code-drawn by the v4 renderer)

| Lesson | Title card | End card | Thumbnail (1280x720) |
|---|---|---|---|
| BP-04 | 5/4/4/5/5/5/5 PASS | 5/4/4/5/5/5/5 PASS | 5/4/4/5/5/5/5 PASS |
| BP-05 | 5/4/4/5/5/5/5 PASS | 5/4/4/5/5/5/5 PASS | 5/4/4/5/5/5/5 PASS |
| BP-06 | 5/4/4/5/5/5/5 PASS | 5/4/4/5/5/5/5 PASS | 5/4/4/5/5/5/5 PASS |
| BP-07 | 5/4/4/5/5/5/5 PASS | 5/4/4/5/5/5/5 PASS | 5/4/4/5/5/5/5 PASS |
| BP-08 | 5/4/4/5/5/5/5 PASS | 5/4/4/5/5/5/5 PASS | 5/4/4/5/5/5/5 PASS |
| BP-09 | 5/4/4/5/5/5/5 PASS | 5/4/4/5/5/5/5 PASS | 5/4/4/5/5/5/5 PASS |
| BP-10 | 5/4/4/5/5/5/5 PASS | 5/4/4/5/5/5/5 PASS | 5/4/4/5/5/5/5 PASS |
| BP-11 | 5/4/4/5/5/5/5 PASS | 5/4/4/5/5/5/5 PASS | 5/4/4/5/5/5/5 PASS |

Composition is 4 rather than 5 on every card: the title card leaves the lower third empty, and the end card's lower
half is empty now that it shows only the spoken words (the next-lesson line and the caption). Every line on these cards
is 28 px or larger at 1080p. The title appears once, on the title card. The end card names the next lesson exactly as
spoken; BP-11's reads "End of the Blueprint. The spot page stands."

## Illustration beats (the 357 in visuals-25nov)

See `illustrations_pass.json` and `prompts/BP-NN.json`. BP-04: 17 pass and are used.
BP-05 to BP-11: the 316 empty placeholders were replaced with illustration-engine plates on 13 Dec 2026.
All 316 passed OCR at 2x and a visual review of the plate types, and the lessons use the ones that overlap a free beat.
