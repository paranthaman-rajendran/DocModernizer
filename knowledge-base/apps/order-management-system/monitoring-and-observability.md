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
title: Monitoring and Observability
version: '1.0'
---

## Key Metrics

| Metric | Type | Alert Threshold | Dashboard |
| --- | --- | --- | --- |
| order_created_total | Counter | — | Orders Overview |
| order_create_duration_seconds | Histogram | P99 > 2 s | Orders Overview |
| order_status_transitions_total | Counter | — | Order Lifecycle |
| payment_attempt_total | Counter | — | Payments Dashboard |
| payment_success_rate | Gauge | < 97% | Payments Dashboard |
| kafka_consumer_lag | Gauge | > 10,000 | Kafka Health |
| db_connection_pool_active | Gauge | > 45 (of 50) | Infrastructure |
| db_query_duration_seconds | Histogram | P99 > 500 ms | Infrastructure |
| http_server_requests_seconds | Histogram | P99 > 1 s | Service Health |
| http_error_rate | Gauge | > 1% | Service Health |
| jvm_memory_used_bytes | Gauge | > 90% heap | JVM Health |
| circuit_breaker_state | Gauge | OPEN state | Dependencies |


## Log Standards
All services emit structured JSON logs. Every log line includes the following fields:

| Field | Type | Description |
| --- | --- | --- |
| timestamp | ISO 8601 string | UTC log time |
| level | string | DEBUG | INFO | WARN | ERROR |
| service | string | Service name (e.g. order-service) |
| version | string | Deployed image tag |
| trace_id | string | OpenTelemetry trace ID (W3C format) |
| span_id | string | OpenTelemetry span ID |
| order_id | UUID | null | Order context if applicable (never log PAN or secrets) |
| customer_id | UUID | null | Customer context if applicable |
| message | string | Human-readable log message |
| error.type | string | null | Exception class name |
| error.message | string | null | Exception message |
| error.stack | string | null | Stack trace (ERROR level only) |
| duration_ms | integer | null | Operation duration where applicable |


## Alerting Runbook Summary

| Alert Name | Severity | First Response Action |
| --- | --- | --- |
| OMS_ErrorRateHigh | Critical | Check recent deployments. Rollback if correlated with deploy. |
| OMS_P99LatencyHigh | High | Check DB slow query log and Kafka consumer lag. |
| OMS_KafkaConsumerLagHigh | High | Scale consumer deployment or check for poison messages in DLQ. |
| OMS_DBConnectionPoolExhausted | Critical | Check for connection leaks; restart pods if needed; page DBA. |
| OMS_PaymentSuccessRateLow | Critical | Check payment-adapter logs; verify gateway status page. |
| OMS_CircuitBreakerOpen | High | Identify failing downstream; check its health dashboards. |
| OMS_PodCrashLooping | Critical | kubectl logs <pod>; check OOMKilled flag; review heap settings. |
| OMS_DiskUsageHigh | Medium | Check slow WAL archiving; trigger manual vacuum if needed. |
