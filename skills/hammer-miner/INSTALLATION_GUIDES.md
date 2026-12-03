# Installation Guide (generic skeleton; model-specific steps UNVERIFIED)
Model-specific guides cannot be written without genuine dashboards/manuals. Skeleton, learn-perform-verify:
1. Unbox/inspect; record serial, HW revision (label), firmware.
2. Verify PSU rating vs model (spec UNVERIFIED), AU plug/adapter compliance.
3. Place with free airflow, away from combustibles; never enclosed.
4. Power on; join Wi-Fi/Ethernet; note IP (DHCP reservation recommended). IP 0.0.0.0 = no network.
5. Open local dashboard (LAN only); confirm firmware.
6. Enter pool + worker. **Solo:** URL/port from BITCOIN_POOLS.md, user = your own receiving address (+ .WorkerName). **Pooled:** pool account sub-account name, payout wallet set in the pool account.
7. Save. VERIFY: all ASICs detected (BC04=4, BC08=8 chips, observed/estimated) -> pool authorised -> accepted shares rising -> hashrate within ~10% of expected -> pool-side worker visible -> temps stable 30+ min.
8. Alerts per DIAGNOSTICS/FLEET. Back up settings.
Customer never gives us a seed phrase or private key.
