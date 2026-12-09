# VPN Connectivity Troubleshooting Runbook

## Overview
Enterprise remote access uses Cisco AnyConnect / GlobalProtect VPN with Okta MFA push verification.

## Common Symptoms & Resolutions

### VPN Stuck at "Connecting" or Timeout (Error 412 / Gateway Unreachable)
1. Verify your local internet connection is active by loading an external website.
2. Disconnect from any secondary VPN or proxy client.
3. Switch VPN gateway to the nearest regional node (`vpn-us-east.corp.internal` or `vpn-eu-west.corp.internal`).
4. Flush local DNS cache (`ipconfig /flushdns` on Windows or `sudo dscacheutil -flushcache` on macOS).
5. Restart the VPN client service and retry authentication.

### MFA Push Not Received or Authentication Failed
1. Confirm your Okta Verify app has push notifications enabled and your device clock is set to automatic.
2. If push fails twice, select "Enter a code" and use the 6-digit TOTP code from Okta Verify.
3. If your account is locked after 5 failed attempts, wait 15 minutes or trigger a self-service unlock.

### Split-Tunneling / Internal Resources Unreachable Over VPN
1. Confirm you are connected to the `Corp-Full-Tunnel` profile if accessing restricted production subnets.
2. Check that your IPv6 adapter is disabled if experiencing DNS leaks.

## Escalation Criteria
Escalate to **Network Operations (NetOps)** with a P2 ticket if:
- Gateway returns `Certificate Revoked` or `SAML Assertion Expired`.
- Multiple users in the same region report simultaneous VPN drops.
