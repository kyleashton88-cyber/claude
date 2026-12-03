# Product Catalogue (working, not a certified inventory)
Access date for all web evidence: 2026-12-03 (search snippets only; no page fetched directly). Class for all rows below is ESTIMATED (third-party corroboration) unless stated.

## Bitcoin SHA-256
| Model | Operator-supplied prelim | Web evidence | Class / status |
|---|---|---|---|
| Hammer Pocket | 1.2 TH/s | searched twice; nothing found. Possibly same class as Bitaxe Gamma 601 - do not assume | UNVERIFIED |
| BC01 | 1.5 TH/s | d-central.tech covers BC01/BC04/Thor X1 (ESP32, BM1370/BM1373) | ESTIMATED |
| Bitaxe Gamma 601 | ~1.2 TH/s | Retail listings (Newegg/eBay): BM1370, ~1.0-1.2 TH/s, ~17-18 W (~15 J/TH), open-source, $89-160. One listing's 11.2 TH/s / 1,820 W is an obvious typo. Open-hardware Bitaxe design - Hammer link/branding must be confirmed with the vendor | ESTIMATED (reseller) |
| Thor X1 | 3.2 TH/s | asicminervalue.com listing exists; figures not extracted | ESTIMATED |
| BC04 | 6 TH/s | ~6 TH/s, ~96 W, 4x BM1370 (Hashrate Index; Million Miner review) | ESTIMATED (~16 J/TH implied) |
| Thor P2 | up to 10 TH/s | **CONFLICT**: asicminervalue: max 10 TH/s @ 155 W, 2x BM1373, released Jul 2026. Million Miner: 6.6 TH/s normal / 10 TH/s overclock, ~70 W normal | CONFLICTING |
| Glod P3 | ? | searched; nothing found | UNVERIFIED (name may be a typo; confirm) |
| BC08 | ~12 TH/s | 12 TH/s, 8x BM1370 (Million Miner). Operator log: BM1370 x8 confirmed on unit | ESTIMATED + OBSERVED |
| B30 | ? | none found | UNVERIFIED |

## Scrypt (Litecoin/Dogecoin)
| Model | Web evidence | Class |
|---|---|---|
| DC02 | 120 MH/s @ 30 W (Hashrate Index comparison) | ESTIMATED |
| DC04 | 230 MH/s @ 60 W (Million Miner) | ESTIMATED |
| DC06 | **CONFLICT**: 315 MH/s (product page) vs ~330 MH/s @ ~105 W (review) | CONFLICTING |
| DC08 | **CONFLICT**: 440 MH/s @ 150 W (product page) vs 480 MH/s (review, "directional") | CONFLICTING |
Note: "PlebSource Hammer Miner Scrypt" (105 MH/s, 25 W) is a different/earlier product, not the DC line. Do not mix.
Efficiency check (ESTIMATED): DC04 ≈ 0.26 J/MH; DC08 ≈ 0.34 J/MH on the 440 figure.

## Attributes still missing for EVERY model
Official name, ASIC chip count (except BC04/BC08), measured hashrate/power, PSU spec, voltage, cooling, temp limits, noise, dimensions, weight, controller, warranty, replaceable parts, AU compliance. See KNOWLEDGE_GAPS.md.
