# Scrypt Pools (LTC + DOGE)
| Pool | Endpoint | Evidence | Class |
|---|---|---|---|
| ViaBTC | `stratum+tcp://ltc.viabtc.io:3333` (also :443); worker `userID.workerID`, any password | ViaBTC support page (via search snippet) | ESTIMATED -> upgradeable to VERIFIED-PRIMARY once page fetched |
| F2Pool | operator: `ltc.f2pool.com:8888` | port/fee not found in results | UNVERIFIED |

Merged-mining coins reported (changes over time, lists inconsistent): ViaBTC - DOGE, BELLS, LKY, PEP, JKC, DINGO ("7-in-1" notice 2025); merged rewards allocated PPLNS-style; PPS+ and PPLNS eligible. F2Pool - DOGE, BELLS, LKY, PEP, JKC, DINGO, SHIC, TRMP, CRC; **rewards accrue only once each coin's wallet address is bound in the account** (Nov 2025 TRMP notice) -> for F2Pool customers, add DOGE (and any other) addresses BEFORE mining. ViaBTC address requirement: UNVERIFIED. ViaBTC LTC fee: 2021 notice said 2% PPLNS, not confirmed current.
Still to confirm: fees, min payouts, AU latency, DC-series stratum compatibility per firmware.
Merged mining (AuxPoW): one Scrypt hash can satisfy both chains; hashrate is not split. Payout attribution is pool-specific.
Calculate LTC and DOGE rewards separately (PROFITABILITY.md).
Hard rule: never point DC-series at a SHA-256 pool.
