# Access Requests & Permissions Runbook

## Overview
Role-based access control (RBAC) governs all internal repositories, cloud environments (AWS/GCP), SaaS tools, and shared drives.

## Standard Access Request Workflow
1. Open the IT Service Portal (`https://portal.corp.internal/access`).
2. Select **Request Application or Group Access**.
3. Choose the target system (e.g., GitHub Org, AWS Sandbox, Jira Project, Snowflake Read-Only, or Shared Drive).
4. Provide business justification and select your direct manager as the approver.
5. Standard SaaS and shared-drive permissions are auto-provisioned within 15 minutes after manager approval.

## Privileged / Production Access
- Production AWS/GCP roles, database write access, and admin groups require dual approval:
  1. Direct Manager approval.
  2. Security / System Owner approval.
- Elevated production sessions are time-bound (4-hour JIT elevation via Okta Privileged Access).

## Common Errors
- **403 Forbidden after approval**: Sign out and sign back in to refresh your SAML/OIDC group claims.
- **Missing GitHub SAML SSO**: Authorize your SSH key or PAT under GitHub SSO settings.

## Escalation Criteria
Escalate to **Security & IAM Operations** if:
- Access is needed for an urgent production incident (P1) requiring emergency break-glass approval.
- Provisioning has been stuck in "Pending Sync" for more than 2 hours after approval.
