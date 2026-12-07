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
