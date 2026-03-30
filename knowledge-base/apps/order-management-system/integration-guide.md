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
title: Integration Guide
version: '1.0'
---

## Overview
This section provides integration patterns, best practices, and worked examples for teams connecting external systems to the OMS. All integrations must be reviewed by the Platform Architecture team before going to production.
## Integration Patterns

| Pattern | When to Use | Latency | Consistency |
| --- | --- | --- | --- |
| Synchronous REST | Real-time reads, order creation | Low (< 500 ms) | Strong |
| Webhook subscription | React to order state changes | Near real-time | At-least-once |
| Kafka consumer | High-volume event stream processing | Near real-time | At-least-once |
| Bulk export (S3) | Large data backfills, reporting | Batch (hourly/daily) | Eventual |
| gRPC streaming | High-frequency internal service calls | Very low | Strong |


## Partner Connector Checklist
- Register a dedicated OAuth client in Keycloak with minimum required scopes
- Request a rate limit increase if expected volume exceeds 1,000 req/min
- Implement exponential backoff with jitter for all retry logic
- Store and send Idempotency-Key header on all POST/PATCH requests
- Subscribe to relevant webhook events via the /webhooks management API
- Verify HMAC-SHA256 signature on every inbound webhook delivery
- Implement idempotent webhook handler (webhooks may be delivered more than once)
- Configure a dead-letter queue or retry store for failed webhook processing
- Test in the staging environment with realistic order volumes before go-live
- Provide an on-call contact and escalation path to the OMS Platform team
## Error Handling Best Practices

| Scenario | Recommended Handling |
| --- | --- |
| HTTP 400 Bad Request | Log error details, alert engineering. Do not retry — fix the request. |
| HTTP 401 Unauthorized | Refresh the OAuth token and retry once. If it fails again, alert. |
| HTTP 409 Conflict (idempotency) | The original request succeeded. Use the original response. |
| HTTP 422 Unprocessable Entity | Business rule violation — do not retry. Surface to operator. |
| HTTP 429 Too Many Requests | Back off until X-RateLimit-Reset, then retry. |
| HTTP 500 / 503 | Retry with exponential backoff (max 3 attempts). Alert if persistent. |
| Webhook delivery failure | OMS retries up to 5 times with exponential backoff over 24 hours. |
| Kafka consumer lag | Scale consumer replicas; check for deserialization errors in DLQ. |
