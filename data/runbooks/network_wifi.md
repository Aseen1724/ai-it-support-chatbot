# Corporate Network & Wi-Fi Troubleshooting Runbook

## Overview
Office locations broadcast `Corp-Secure` (802.1X EAP-TLS certificate-based Wi-Fi) and `Corp-Guest` (isolated visitor network).

## Connecting to Corp-Secure Wi-Fi
1. Select the `Corp-Secure` SSID (never use `Corp-Guest` on corporate-managed laptops).
2. Authenticate with your corporate username and device certificate (auto-deployed via MDM).
3. If prompted to trust a certificate, verify the issuer is `corp-internal-ca` before accepting.

## Slow Speeds, Packet Loss, or Frequent Drops
1. Forget and re-join `Corp-Secure` to renew your DHCP lease.
2. Disable random/private MAC address rotation for `Corp-Secure` so NAC policy stays consistent.
3. Run a quick diagnostic: `ping 8.8.8.8` and `nslookup intranet.corp.internal`.
4. If on a docking station, test unplugging Ethernet to isolate whether the dock NIC or Wi-Fi adapter is at fault.

## Conference Room AV & Wired Ethernet
- Wired wall jacks in conference rooms require 802.1X port authentication; allow 15 seconds after plugging in.

## Escalation Criteria
Escalate to **Workplace Network Engineering** if:
- Multiple users on the same floor experience Wi-Fi drops or DHCP exhaustion (`169.254.x.x` APIPA address).
- Device certificate is missing or expired in MDM.
