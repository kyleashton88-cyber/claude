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

## Pooled (Braiins, ViaBTC, F2Pool, AntPool, Luxor, OCEAN, Binance): NOT RESEARCHED
Per-pool fields to fill: endpoints, ports, TLS, fee, scheme (PPS/FPPS/PPLNS/TIDES), min payout, Lightning, regions, worker naming. Mining username != payout wallet on account-based pools.
Scheme primer: PPS = fixed per share, pool bears variance; FPPS = PPS incl. fee share; PPS+ = PPS on subsidy + PPLNS on fees; PPLNS = share of blocks found, variance on you; TIDES (OCEAN) = window-based, non-custodial payouts via coinbase.
