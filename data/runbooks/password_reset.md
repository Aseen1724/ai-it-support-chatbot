# Password Reset & Account Unlock Runbook

## Overview
Corporate Single Sign-On (SSO) and Active Directory passwords expire every 90 days and require 14+ characters with complexity rules.

## Self-Service Password Reset (SSPR)
1. Navigate to the Identity Portal (`https://id.corp.internal/reset`).
2. Enter your corporate email address (`first.last@corp.internal`).
3. Complete multi-factor verification via Okta Verify, SMS, or hardware security key (YubiKey).
4. Set a new password that does not reuse any of your last 10 passwords.
5. Wait 2 minutes for Active Directory and SaaS sync to propagate.

## Account Lockout Recovery
- Accounts lock automatically after 5 consecutive failed sign-in attempts.
- Automatic unlock occurs after 15 minutes.
- On macOS or Windows laptops, if you recently changed your password while off-VPN, connect to VPN first or lock/unlock your OS session with the new password so cached credentials update.

## Post-Reset Checklist
- Update saved credentials in Outlook, Teams, and mobile Mail apps to prevent repeated background lockouts.
- Clear stale entries in Windows Credential Manager or macOS Keychain.

## Escalation Criteria
Escalate to **Identity & Access Management (IAM)** with a P2 ticket if:
- You lost your MFA device and cannot complete SSPR.
- Account remains locked after 15 minutes or shows "Account Disabled by Administrator".
