# Diagnostics
Read-only first: dashboard, logs, pool-side stats. Use timestamps + subsequent accepted shares to decide whether a fault actually interrupted mining. Local UI errors (e.g. display lock) are not mining failures.

| Symptom | Check in order |
|---|---|
| Zero hashrate | network -> pool auth -> ASIC init/chip count -> power |
| IP 0.0.0.0 | Wi-Fi creds/band, DHCP, cable, router |
| Waiting for NTP | internet/DNS, UDP 123, time server reachable |
| Pool difficulty 0 | no pool connection / no work assigned |
| Occasional stale | latency, pool region |
| Rising HW errors | frequency/voltage too high, cooling, PSU |
| Missing chips | power rail, comms, hardware fault -> warranty |
| Repeated Wi-Fi drops with strong RSSI | router auth/roaming/channel, firmware; try Ethernet/static IP; RSSI alone is not diagnostic |
| Rising VRM temp | airflow, dust, power delivery |

## Reference: operator BC08 log (OBSERVED, one unit, fw 1.1.1)
8x BM1370 @750 MHz, 4650 mV, ~11.8 TH/s, ~164 W internal (not wall), 5,937 accepted / 1 rejected (0.017%), 0 HW errors, pool diff 10,800, board ~50°C, VRM ~60°C, RSSI −31 dBm. Logs also showed Wi-Fi drops, recovery AP, pool connect failures, HTTP and display-lock errors while shares kept accumulating -> network/UI instability, not an ASIC fault. Not manufacturer limits.
Derived: 164 W / 11.8 TH/s ≈ 13.9 J/TH (internal; wall will be higher, measure it).

## Suggested internal triggers (not vendor thresholds)
rejects >1% sustained; hashrate −10% vs baseline; HW errors rising; chip missing; repeated disconnects; no share in expected interval; temps near vendor limit (limit UNVERIFIED); fan anomaly; unexpected reboot; auth failures.
Expected share interval ≈ pool_diff × 2^32 / hashrate (BC08 example: 10,800×2^32/11.8e12 ≈ 3.9 s).
