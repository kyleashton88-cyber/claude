# Security
- No internet-exposed dashboards or port-forwards; remote access via VPN only.
- Put miners on an IoT VLAN/guest network; DHCP reservation; change default creds if supported (auth model UNVERIFIED).
- Verify firmware source/checksum; no unofficial binaries on customer units.
- Use public receiving addresses only; never collect seeds/private keys. Prefer hardware-wallet addresses. Avoid exchange deposit addresses unless the exchange supports mining payouts.
- Double-check pasted payout address (typos = unrecoverable); send a test only where the pool pays small amounts.
- Redact credentials, addresses and IPs in support logs when sharing.
