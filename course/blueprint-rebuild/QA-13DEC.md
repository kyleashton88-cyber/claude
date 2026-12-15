# BP-01, BP-02, BP-03 — picture gates, 13 Dec

Spoken scripts were not changed. Each master reuses its verified AAC bitstream. Packet MD5 matches the source mix.

The picture changes every six seconds. The last six seconds are the next-lesson card. The last five seconds are the GridBot Builder lockup plus the disclaimer footer. The burned caption box starts at y=774, under the measured gap.

## Quality gate

All three pass: length, loudness, true peak, frozen, masked holds, black, silence, resolution, fps, codec, captions, text recognition, brands, margins, palette, disclaimer, figures, and caption clearance. BP-02 also passes beginner terms.

| Film | Runtime | LUFS | dBTP | sha256 |
|---|---|---|---|---|
| BP-01 | 885.1s | −14.3 | −3.7 | `d39e4b332a12594d01975617962e38696601ea961b59f3017d0d9b9da38a4a27` |
| BP-02 | 687.2s | −14.4 | −3.5 | `64531c158c909a65bfab46d7efb77a8b1a1cec2ab51408d4a66d5c5ab0fc1ac2` |
| BP-03 | 872.9s | −14.4 | −3.6 | `2617ae848d13b87cf8b3876f396f0b121d99c196d8d435fdc8673758426629be` |

## Content gate

D2, D3, and D4 pass on all three: no static run over 8s, no text under 28px, no empty card, no caption echo.

D5 does not pass. It scores the soundtrack, which was kept byte for byte. BP-01 misses coin and API. BP-02 misses the same class of words. BP-03 misses coin, close, and API. Those misses are in the mix. They are not a picture defect.

## Masters

Rejoin the 80MB parts with `cat bp-01.mp4.part-* > bp-01.mp4` (same for 02 and 03). The parts match the masters by byte compare. Watch copies are `bp-01-watch-540p.mp4`, `bp-02-watch-540p.mp4`, and `bp-03-watch-540p.mp4`. Checksums are in `SHA256.txt` beside them.
