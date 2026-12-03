# Bitcoin Pools
## Solo
| Pool | Endpoint | Fee | Class |
|---|---|---|---|
| AtlasPool Solo | solo.atlaspool.io:3333 (plain), :4333 (TLS), :4334 (high-diff/rental, start diff 1,000,000). Username = BTC address, password not required | 1.5% of found block. **Conflict**: one comparison says subsidy only; ToS reportedly says miner gets 98.5% of all fees too (i.e. 1.5% on everything) | ESTIMATED (from atlaspool.io pages via search; not fetched) |
| Solo CKPool | solo.ckpool.org:3333 (US), eusolo.ckpool.org:3333, ausolo.ckpool.org:3333; :4334 high-diff. No TLS, SV1 only per 3rd-party | 2% | ESTIMATED; ausolo not confirmed by official source |
| Public Pool, Braiins Solo, ViaBTC Solo | not researched | | UNVERIFIED |

Operator config "password x": AtlasPool says no password needed; "x" is harmless but unconfirmed. Worker suffix `ADDRESS.Name` is standard for CKPool-style pools; AtlasPool support UNVERIFIED.
Do not assume hostnames geo-route or fail over. For AU customers, ausolo.ckpool.org is lowest-latency candidate (measure, don't assume).

## Solo principles
Each hash independent; hashrates add across machines; same address adds nothing extra; accepted shares and best-diff never accumulate toward a block; reward = subsidy (3.125 BTC for heights 840,000-1,049,999, i.e. until the ~2028 halving; verify against current height) + fees − pool fee.

## Pooled - fee/payout snapshot (ESTIMATED/CONFLICTING; third-party aggregators, search snippets, accessed 2026-12-03; **no stratum URLs found - endpoints UNVERIFIED for all**)
| Pool | Scheme / fee (as reported) | Min payout / notes | Class |
|---|---|---|---|
| Braiins | 2% FPPS (nadcab) vs 2.5% FPPS or 0% PPLNS (d-central, Mar 2026) vs 0% PPLNS (MillionMiner) | 0.0001 BTC; Lightning payouts reported fee-free; production Stratum V2 reported | CONFLICTING |
| OCEAN | TIDES, 0% in some listings; non-custodial, payouts in coinbase | 0.00001 BTC Lightning (reported 2% Lightning fee) / 0.001 BTC on-chain | CONFLICTING |
| AntPool | 2.5% FPPS or 1% PPLNS (d-central) vs 0% PPLNS, 0.01 BTC min (Koinly) | | CONFLICTING |
| F2Pool | ~2.5% PPS+ | 0.001 BTC; no Stratum V2 as of early 2026 | ESTIMATED |
| ViaBTC | 4% PPS(+) / 2% PPLNS | 0.001 BTC | CONFLICTING (PPS vs PPS+) |
| Luxor, Binance Pool | not researched | | UNVERIFIED |
Network share (d-central, one source): AntPool ~19%, ViaBTC ~14%, F2Pool ~10%, Braiins ~3%, OCEAN ~2%.
Advice: fees across sources are inconsistent and fee-schedule dependent - verify on each pool's own page before quoting to customers. Rank pools by net return after fee, payout accessibility (Lightning/min payout), reliability and miner compatibility, not headline rates. Small home fleets (30 TH/s) are far below PPS-style variance concerns only if PPS/FPPS; PPLNS/TIDES adds variance.
Mining username != payout wallet on account-based pools (set the payout address in the pool account).
Scheme primer: PPS = fixed per share, pool bears variance; FPPS = PPS incl. fee share; PPS+ = PPS on subsidy + PPLNS on fees; PPLNS = share of blocks found, variance on you; TIDES (OCEAN) = window-based, non-custodial payouts via coinbase.
