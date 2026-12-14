# Pass 8 self-check

Measured with the Pass 7 QA detectors (`analyse.py` logic on 1 fps OCR, `whisper.py` word times, `audio_cmp.py` active RMS and outside-window SNR) and the studio loudness gate. Bar for each row: the acceptance test in the Pass 8 brief. Narration wording was not changed except the four approved lines, spliced into the Pass 6 stream.

| Test | BP-01 | BP-02 | BP-03 |
|---|---|---|---|
| Overlay off the words | PASS | PASS | PASS |
| Generic + template | PASS 0.1% (longest 1 s) | PASS 0.3% (longest 1 s) | PASS 0.0% |
| Text-only frames | PASS 1.2% (longest 10 s) | PASS 1.6% (longest 10 s) | PASS 1.4% (longest 10 s) |
| EXAMPLE figure in headline segments | PASS 85/85 | PASS 73/73 | PASS 79/79 |
| Content holds over 8 s | PASS 0 runs | PASS 0 runs | PASS 0 runs |
| Narration matches the picture | PASS 848/860 = 98.6% | PASS 668/686 = 97.4% | PASS 772/798 = 96.7% |
| Audio outside the four windows | PASS SNR 74.7 dB | PASS SNR 73.6 dB | PASS SNR 74.9 dB |
| Patch gain vs the replaced line | PASS −0.25 dB | PASS −0.50 dB | PASS −0.03 dB and −0.01 dB |
| Loudness and true peak | PASS −14.3 LUFS, −1.1 dBTP | PASS −14.4 LUFS, −1.0 dBTP | PASS −14.4 LUFS, −2.6 dBTP |

Overlay: the cyan button and the ring cursor are not drawn. The layout gate found no cyan bar on a line of text. OCR of the card rows is the source line, not a line cut by a cursor.

Generic is stock phrases plus the empty sentence panel, the same detector as `analyse.py`. The longest run is 1 second. Text-only stays under 35%, and the longest run is 10 seconds at the end card, under the 15 second cap. Every headline segment has an EXAMPLE-labelled figure (the acceptance bar is 60%).

Content holds are card text with similarity at least 0.9. There is no run over 8 seconds. A moving block does not count; the words in the figure band change.

Sync uses whisper word times within ±3 seconds and a shared stem with the card, captions excluded. All three films are above 85%. The remaining misses are short and sit on the end card: BP-02 4 seconds at 11:23, BP-03 5 seconds at 11:03.

Audio starts from the Pass 6 AAC. Only the four windows were replaced. Outside those windows (±1 second) the decoded difference is 74.7 / 73.6 / 74.9 dB below the signal, above the 60 dB bar. Active RMS of each new line versus the line it replaces: BP-01 −0.25 dB, BP-02 −0.50 dB, BP-03 step −0.03 dB, BP-03 cycle −0.01 dB. BP-03 at 06:18 was about +12 Hz above the neighbouring voice; after the pitch correction it measures 195.9 Hz against a neighbour of 194.7 Hz.

The studio content gate still reports pronunciation misses on the frozen voice. Those misses are the locked narration, not a new recording. D2 (a still card over 8 seconds) is clear on all three films.

Masters:

- BP-01 `9bf42febeef17c0144c05c2b807714353d757958e6d6f194037c339c337b55cc`
- BP-02 `77ae10a8b578035bece22cdeb7a4d1038b21784a0c152d02685dc44c928ff2f2`
- BP-03 `a9ada4d7e3380c72b60c205bedc1496ed58d056c21f2148198807739bda15602`
