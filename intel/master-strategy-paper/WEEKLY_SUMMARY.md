# Master Strategy: weekly paper-trade check

**Paper only. General education, not financial advice.**

Three paper strategies, each tracked from its own start date with fixed settings. No exchange account, no orders, no money.

Generated 9:09am AEDT on Mon 14 Dec 2026. Data through Mon 14 Dec 2026 09:00 AEDT.

## This week at a glance

- **Arithmetic BTC 4h 5x**: 4 of 30 trades so far; net since start -1.63%; this week +0.04% (2 trades).
- **Geometric ETH 4h 2x**: 2 of 30 trades so far; net since start +0.21%; this week +0.04% (0 trades).
- **Arithmetic ZEC 1d 2x**: 4 of 30 trades so far; net since start +0.15%; this week -0.03% (1 trade).

| Strategy | Trades (of 30) | Net since start | This week | Max drawdown | Status |
|---|---|---|---|---|---|
| Arithmetic BTC 4h 5x | 4 of 30 | -1.63% | +0.04% (2 trades) | 1.69% | Too early to judge (4 of 30 trades); not yet meeting: net growth above 0, win rate above 75% |
| Geometric ETH 4h 2x | 2 of 30 | +0.21% | +0.04% (0 trades) | 0.21% | Too early to judge (2 of 30 trades); all other checks currently met |
| Arithmetic ZEC 1d 2x | 4 of 30 | +0.15% | -0.03% (1 trade) | 0.31% | Too early to judge (4 of 30 trades); all other checks currently met |

Figures are for a $10,000 paper account, after fees and funding. "This week" covers the last 7 days. Max drawdown is the largest fall from a previous high.

## Paper equity against buy-and-hold

### Arithmetic BTC 4h 5x

![Arithmetic BTC 4h 5x: paper equity against buy-and-hold (paper only)](WEEKLY_SUMMARY_equity_btc.png)

BTC buy-and-hold since start: -19.27%. A paper grid is open at the moment.

### Geometric ETH 4h 2x

![Geometric ETH 4h 2x: paper equity against buy-and-hold (paper only)](WEEKLY_SUMMARY_equity_eth.png)

ETH buy-and-hold since start: -5.95%. A paper grid is open at the moment.

### Arithmetic ZEC 1d 2x

![Arithmetic ZEC 1d 2x: paper equity against buy-and-hold (paper only)](WEEKLY_SUMMARY_equity_zec.png)

ZEC buy-and-hold since start: +0.76%. A paper grid is open at the moment.

Results stay provisional until 1 Jun 2027, when each strategy has had six months.

**Paper only. General education, not financial advice.**

## Appendix (data checks)

| Strategy | Started | Frozen config sha256 (prefix) | Win rate | Liquidations | Candle cross-check |
|---|---|---|---|---|---|
| Arithmetic BTC 4h 5x | 1 Dec 2026 | `833de93019494850…` | 75.0% (3 of 4 trades) | 0 | 0 mismatches in 293 4h bars |
| Geometric ETH 4h 2x | 3 Dec 2026 | `48ac5db98149f350…` | 100.0% (2 of 2 trades) | 0 | 0 mismatches in 146 4h bars |
| Arithmetic ZEC 1d 2x | 3 Dec 2026 | `cbad2856cc78794c…` | 100.0% (4 of 4 trades) | 0 | 0 mismatches in 23 1d bars |

$1,000,000 paper tier (same trades, larger size):

| Strategy | Trades | Net since start | Max drawdown | Liquidations |
|---|---|---|---|---|
| Arithmetic BTC 4h 5x | 4 | -1.63% | 1.70% | 0 |
| Geometric ETH 4h 2x | 2 | +0.21% | 0.21% | 0 |
| Arithmetic ZEC 1d 2x | 4 | +0.15% | 0.31% | 0 |

Checks against the pre-registered 6-month rule ($10,000 tier):

| Strategy | at least 30 trades | win rate above 75% | net growth above 0 | max drawdown at most 15% | no liquidation |
|---|---|---|---|---|---|
| Arithmetic BTC 4h 5x | not met | not met | not met | met | met |
| Geometric ETH 4h 2x | not met | met | met | met | met |
| Arithmetic ZEC 1d 2x | not met | met | met | met | met |

Individual reports: `weekly_report.md` (BTC, started 1 Dec 2026), `strategies/eth/weekly_report.md`, `strategies/zec/weekly_report.md`.
Generated 9:09am AEDT on Mon 14 Dec 2026.
