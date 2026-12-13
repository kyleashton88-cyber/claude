# BP-01, BP-02, BP-03 — 13 Dec picture pass

Spoken scripts were not changed. BP-01 and BP-02 reuse the 1962861 soundtrack byte for byte (AAC packet MD5 matches). BP-03 is a new Kokoro af_heart 1.0 mix.

Masters are not in git. The artifact folder cannot store a file over about 100MB, so each master is split into 80MB parts under `/opt/cursor/artifacts/bp-01-03-final/`. Rejoin with `cat bp-0N.mp4.part-* > bp-0N.mp4`. The 540p watch copies are single files.

## Masters

| Film | Runtime | LUFS | dBTP | sha256 | AAC vs 1962861 |
|---|---|---|---|---|---|
| BP-01 | 885.1s | -14.3 | -3.7 | a360646e619f24c815bdb431129c4b1267811d6b8ecada0f1b94f3ca9da9514a | match |
| BP-02 | 687.2s | -14.4 | -3.5 | 811882e6ad43cd098e31d7d7dfb1b123e9507d15945409f644dad0b3afb48032 | match |
| BP-03 | 872.9s | -14.4 | -3.6 | ae7ea3250b3c76e8ceebda8634dc4581838c68444946d40eeca5e3d544b94d33 | new mix |

## Quality gate

All three FAIL. Loudness, true peak, resolution, captions, brands, margins, palette, and disclaimer pass. Holds do not.

BP-01 fails frozen (45s from 547s), masked holds (20s from 226s, 20s from 381s, 45s from 547s, 23s from 808s), and caption clearance (266s, 487s, 708s). Figures pass.

BP-02 fails frozen (26s from 531s), masked holds (26s from 531s, 23s from 591s), and caption clearance (206s, 378s, 550s). Figures and beginner terms pass.

BP-03 fails frozen (52s from 422s), masked holds (51s from 223s, 52s from 422s, 25s from 482s, 33s from 635s, 39s from 728s), figures (OCR read 03, 2211, and 224, which are not lesson figures), and caption clearance (262s, 480s, 698s).

The caption-gap pixels are the top edge of the burned caption box. A hold ends only when the card itself changes by enough pixels. Thin chart growth does not.

## Picture fixes that are in these films

Keyword chips are not drawn. BP-01 L-plates carries an EXAMPLE chip and the practice rungs. The stop-chart price names sit off the path. BP-02 shows `900 ÷ 27,630` and `27,630 = 24,930 + 900 × 3` when that comparison is spoken, highlights Maker on the later "maker", and keeps "Download at least every three months. Keep for at least five years." on the journal header. BP-03 still 003 uses the exact past-performance line. Still 012 puts EXAMPLE on 24,930 and 30,331.
