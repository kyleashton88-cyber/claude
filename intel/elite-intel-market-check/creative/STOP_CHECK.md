# Big-four stop check (permanent from the 8 Dec 2026 am slot; approved by Stewart 3:38pm 7 Dec 2026)

**Renderer** (`render_market_check.py`, no flags needed): for each big-four coin it takes the last *completed* UTC daily close
(Pionex public 1D klines, newest candle dated before today UTC) and the brief's Now price. If **either** is below the slot's
example stop, the row is drawn `Example range: NOT ACTIVE`: no range/entry/exit boxes, no green bands, Now row and the dashed
example-stop line kept. Everything else (EXAMPLE labels, exchange-neutral footer, as-of line, 1080x1350, palette) is unchanged.
It writes `<slot>/stop-check.json` (per-coin close, close date, stop, Now, flags) next to the images.
`--brief PATH` (tests) reads a brief other than `research/{date}-{slot}.md`.

**QA gate** (`qa_stop_check.py <slot-folder>`): exits 1 if a coin below its stop is still drawn active, if the sidecar disagrees
with the brief or an independent Pionex re-fetch, or the card is not 1080x1350. Prints a close/stop/Now table. Exit 2 = missing file.

**Tests**: `_test-stopcheck/run_tests.sh` (writes only under `_test-stopcheck/run-all/`).

## Presentability fixes (14 Dec 2026, Stewart: "make all fixes to intel for future posting")
Renderer (`render_market_check.py`; originals backed up as `*.bak-20261214`):
- **Footer**: built only by `footer_lines()`/`footer_p()`; line 1 = "Example levels only. Education only. Not financial advice.", line 2 = "Data: ..., as of {h:mm}{am|pm} {D Mon YYYY} Sydney time". `validate_asof()` raises (nothing is rendered) if the brief's `asof` lacks the time or date.
- **Wordmark**: "GridBot Builder" in every card header (`brand()`); `finalize()` refuses a card without it.
- **Banned wording** (`BANNED`, linted on every string drawn, render time): market-regime gate, example-stop rule, "conditions don't suit a grid", exchange names. Use "example invalidation rule".
- **On-chain DROP**: a big-four coin marked DROP (brief yaml `onchain_flag: DROP` on the coin, or "BTC marked DROP" on the brief's "On-Chain Analyst" line) is drawn "Example range: NOT ACTIVE / On-chain flag on: no active example range shown". Sidecar `reason` = onchain.
- **watched.png (empty)**: box fits its text, no colour legend; reason + "Closest, not picks:" come only from the brief (yaml `watched: {reason, closest}` or the "**No rotation picks.**" line); otherwise a neutral line.
- **Mini charts**: ~5 grid lines, wider/taller axes, small "now" dot parked right of the latest candle (never over candles or price labels).
- **big-four.png** is saved as a quantised palette PNG (flat fills, ~100 KB) so Whop keeps it as PNG. **market.png**: bars have a minimum visible width; labels sit beyond the bar end and inside the panel.
- Optional brief key `test_label:` stamps a diagonal "TEST ... NOT A REAL SLOT" watermark (dry runs only).
QA (`qa_stop_check.py <slot> --brief <brief>`) now also fails on: any image not 1080x1350; footer line 1/2 wrong or lacking date (sidecar + OCR of the pixels); missing wordmark; banned wording (sidecar text + OCR); DROP-flagged coin drawn active; big-four not a palette PNG or > 250 KB.
Dry-run evidence: `_test-renderer-fixes-20261214/` (synthetic test data, not real slots).
