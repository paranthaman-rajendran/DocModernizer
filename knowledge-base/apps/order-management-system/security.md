---
app: order-management-system
domain: commerce
last_reviewed: '2026-03-29'
owners:
- oms-platform-team
status: draft
tags:
- commerce
- order-management-system
title: Security
version: '1.0'
---

## Security Posture Overview
Security is enforced at multiple layers. All inter-service communication is encrypted using mTLS. External API access requires OAuth 2.0 Bearer tokens issued by the centralised identity provider (Keycloak). Role-Based Access Control (RBAC) governs what actions each principal may perform. Sensitive fields such as payment card data are encrypted at rest using AES-256 and never stored in plain text. All audit events are streamed to an immutable append-only log retained for a minimum of seven years to satisfy PCI-DSS and SOX compliance requirements.
## Authentication and Authorisation
### OAuth 2.0 Scopes

| Scope | Description | Typical Grantee |
| --- | --- | --- |
| oms:orders:read | Read any order | Reporting tools, support agents |
| oms:orders:write | Create and update orders | Checkout service, POS app |
| oms:orders:cancel | Cancel orders | CS portal, automated cancellation service |
| oms:payments:read | View payment attempts | Finance team, reconciliation service |
| oms:returns:write | Create and manage returns | CS portal, returns portal |
| oms:invoices:read | Download invoices | Finance, customer portal |
| oms:admin | Full access including config changes | Platform engineers only |
| oms:webhooks:manage | Register and manage webhook endpoints | Integration partners |


## Threat Model Summary

| Threat | Category | Mitigation |
| --- | --- | --- |
| SQL injection | Injection | Parameterised queries via JPA/Hibernate; no dynamic SQL |
| Broken auth | Authentication | OAuth 2.0 with short-lived tokens; no API keys in URLs |
| Excessive data exposure | Authorisation | Field-level filtering in API layer; PII masked in logs |
| Mass assignment | Input validation | Explicit allowlist DTOs; no entity binding from request |
| SSRF via webhooks | Server-side request | Egress firewall; domain allowlist for webhook targets |
| Event replay attack | Integrity | Event IDs are monotonic UUIDs; duplicates detected and rejected |
| Insider threat | Access control | Break-glass procedure; all admin actions in audit log |
| DDoS | Availability | AWS Shield Advanced; WAF rules; rate limiting at API Gateway |
| Data exfiltration | Confidentiality | VPC-isolated RDS; no public DB endpoints; S3 bucket policies |
| Secrets exposure | Credential management | HashiCorp Vault; no secrets in env vars or config files |


## Data Classification

| Classification | Examples in OMS | Handling Requirements |
| --- | --- | --- |
| Public | Order statuses, tracking numbers (anonymous) | No restrictions |
| Internal | Order IDs, SKUs, fulfilment timestamps | Internal network only |
| Confidential | Customer name, email, shipping address | Encrypted in transit and at rest; access logged |
| Restricted | Payment card details, bank account numbers | Never stored in OMS; tokenised reference only |
| Regulated (PII) | Name, email, address, IP address | GDPR / CCPA subject rights; deletion on request |
