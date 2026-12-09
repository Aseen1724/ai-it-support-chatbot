# Software Provisioning & Licensing Runbook

## Overview
Approved enterprise software is distributed via Company Portal (Windows) and Self Service / Jamf (macOS).

## Installing Approved Software
1. Open **Company Portal** (Windows) or **Self Service** (macOS).
2. Search for the required application (e.g., VS Code, Docker Desktop, Slack, Zoom, Postman, Office 365).
3. Click **Install** — no local admin password is required for catalog applications.
4. Restart the application or terminal if PATH environment variables were updated.

## Paid License Requests (JetBrains, Figma, Adobe CC, Copilot)
1. Submit a **Software License Request** in the Service Portal (`https://portal.corp.internal/software`).
2. Select the license tier and enter your department cost center.
3. Manager approval triggers automated license assignment via Okta SCIM.

## Unapproved / Third-Party Software
- Installing unverified binaries or browser extensions is blocked by endpoint protection (CrowdStrike/EDR).
- Submit a **Software Security Review** request if you need a new tool evaluated.

## Escalation Criteria
Escalate to **Endpoint Engineering** if:
- Company Portal / Jamf installation fails with hash mismatch or disk space error.
- License seat pool is exhausted and procurement approval is required.
