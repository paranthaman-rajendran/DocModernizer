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
title: Error Codes
version: '1.0'
---

# Error Codes


## Error Code Catalogue

All API errors follow RFC 7807 Problem Details format. The 'code' field is stable and may be used for programmatic handling by API consumers.


## 4xx Client Errors


| Error Code | HTTP Status | Machine Code | Description | Resolution |
| --- | --- | --- | --- | --- |
| ORD-400 | 400 | INVALID_REQUEST | Request body failed schema validation | Fix the request payload per the API schema |
| ORD-401 | 401 | UNAUTHORIZED | Missing or invalid Bearer token | Re-authenticate and retry |
| ORD-403 | 403 | FORBIDDEN | Token valid but insufficient permissions | Request elevated role from admin |
| ORD-404 | 404 | ORDER_NOT_FOUND | Order ID does not exist | Verify the order ID |
| ORD-409 | 409 | STATUS_CONFLICT | Illegal status transition attempted | Check allowed transitions in BR-010–BR-013 |
| ORD-422 | 422 | BUSINESS_RULE_VIOLATION | A business rule rejected the request | See rule_id in response body |
| ORD-429 | 429 | RATE_LIMIT_EXCEEDED | Client exceeded 1000 req/min | Implement exponential back-off |


## 5xx Server Errors


| Error Code | HTTP Status | Machine Code | Description | Resolution |
| --- | --- | --- | --- | --- |
| ORD-500 | 500 | INTERNAL_ERROR | Unexpected server-side failure | Retry once; escalate if persistent |
| ORD-502 | 502 | UPSTREAM_FAILURE | Downstream service (payment/warehouse) unavailable | Check dependency health dashboards |
| ORD-503 | 503 | SERVICE_UNAVAILABLE | OMS is in maintenance mode | Retry after Retry-After header interval |
| ORD-504 | 504 | GATEWAY_TIMEOUT | Upstream did not respond in time | Retry with idempotency key |
