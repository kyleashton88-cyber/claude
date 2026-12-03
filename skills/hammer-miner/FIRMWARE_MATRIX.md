# Firmware Matrix
| Model | Operator-identified version | Verified latest? |
|---|---|---|
| BC01 | V2.0.3 | UNVERIFIED |
| Thor X1 | V1.0.5 | UNVERIFIED |
| BC04 | V3.0.5 | UNVERIFIED |
| Thor P2 | V1.0.2 / V1.1.0 beta | UNVERIFIED |
| BC08 | V1.1.1 (build 20261111 on operator unit) | OBSERVED on one unit only |
| B30 | V1.0.3 | UNVERIFIED |
| DC02-DC08 | not identified | UNVERIFIED |

## What search evidence says (third-party, d-central.tech)
- github.com/HammerMiner org reportedly exists (~14 repos). Accounts **conflict**: one says release binaries (e.g. a BC04-APP file, Aug 2026) are attached; another says repos are README/version stubs. Both say no published source or open-source licence. -> CONFLICTING; must inspect the org directly.
- Open alternatives referenced (e.g. DCENT_axe, ESP-Miner/AxeOS family) are **not** vendor-approved for Hammer hardware; warranty impact UNVERIFIED. Do not recommend to customers.

## Procedure rules (policy, not firmware facts)
1. Record model, serial, HW revision, current version, build date.
2. Export settings (pool, worker, frequency, voltage, Wi-Fi) before any update.
3. Match binary to exact model AND hardware revision; check checksum if published.
4. Update one machine first; observe 24 h (accepted shares, HW errors, temps) before the rest.
5. Keep previous binary for rollback. Rollback/recovery/Secure Boot/OTA behaviour: UNVERIFIED, test on a spare unit.
