---
app: oms-legacy-config
domain: platform
last_reviewed: '2026-03-30'
owners:
- platform-team
source: oms-legacy-config.xlsx
status: draft
tags:
- platform
- oms-legacy-config
title: Change Log
version: '1.0'
---

# Change Log

Records all significant changes to the OMS specification and configuration. Breaking changes are marked in the Type column. Authors use their team alias.


## Version History


| Version | Date | Author | Type | Sheet Affected | Summary |
| --- | --- | --- | --- | --- | --- |
| 4.2.1 | 2026-03-30 | platform-team | Fix | Configuration | Corrected DB_POOL_SIZE default from 10 to 20 |
| 4.2.0 | 2026-03-28 | backend-team | Feature | API Endpoints | Added /fulfilments/{id}/retry endpoint (BR-pending) |
| 4.1.3 | 2026-03-20 | product-team | Rule | Business Rules | Added BR-022: loyalty discount stacking policy |
| 4.1.2 | 2026-03-15 | backend-team | Fix | Error Codes | Added ORD-504 GATEWAY_TIMEOUT for async flows |
| 4.1.1 | 2026-03-10 | devops-team | Config | Configuration | Added OTEL_EXPORTER_ENDPOINT for tracing |
| 4.1.0 | 2026-02-28 | platform-team | Feature | All | Introduced feature flags (FF_*) section |
| 4.0.0 | 2026-02-01 | platform-team | BREAKING | API Endpoints | Migrated all endpoints from /v0/ to /v1/ prefix |
| 3.9.2 | 2026-01-18 | data-team | Schema | Data Dictionary | Added metadata JSONB field to Order entity |
| 3.9.1 | 2026-01-10 | compliance-team | Rule | Business Rules | BR-004: customer must be ACTIVE (regulatory req) |
| 3.9.0 | 2025-12-05 | product-team | Feature | Business Rules | BR-021: free shipping threshold set to £50 |
| 3.8.0 | 2025-11-20 | backend-team | Feature | API Endpoints | Added webhook event catalogue |
| 3.7.0 | 2025-10-15 | platform-team | Feature | Overview | Initial workbook creation; baseline OMS v3.7 |


## Pending Changes


| Ticket | Requested By | Priority | Sheet Affected | Description | Target Version |
| --- | --- | --- | --- | --- | --- |
| OMS-1842 | product-team | High | Business Rules | Define BR for partial fulfilment splits | 4.3.0 |
| OMS-1891 | compliance-team | High | Data Dictionary | Add GDPR retention_policy field to Order | 4.3.0 |
| OMS-1905 | backend-team | Medium | API Endpoints | Bulk order creation endpoint POST /orders/batch | 4.4.0 |
| OMS-1923 | data-team | Low | Data Dictionary | Document soft-delete fields (deleted_at) | 4.3.0 |
