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
title: Configuration
version: '1.0'
---

# Configuration


## System Configuration

Environment variables and feature flags. Values shown are production defaults. Secrets (marked *) must be injected via Vault — never commit plaintext values.


## Database


| Key | Default Value | Type | Environment | Secret | Description |
| --- | --- | --- | --- | --- | --- |
| DB_HOST | oms-db.prod.internal | string | All | No | PostgreSQL primary host |
| DB_PORT | 5432 | integer | All | No |  |
| DB_NAME | oms_production | string | All | No |  |
| DB_USER | oms_app | string | All | No |  |
| DB_PASSWORD | *** | string | All | Yes* | Injected by Vault |
| DB_POOL_SIZE | 20 | integer | All | No | Per pod connection pool |
| DB_IDLE_TIMEOUT_SEC | 300 | integer | All | No |  |


## Kafka


| Key | Default Value | Type | Environment | Secret | Description |
| --- | --- | --- | --- | --- | --- |
| KAFKA_BROKERS | kafka-1:9092,kafka-2:9092 | string | All | No | Comma-separated broker list |
| KAFKA_GROUP_ID | oms-consumer-group | string | All | No |  |
| KAFKA_TOPIC_ORDERS | oms.orders.v2 | string | All | No |  |
| KAFKA_TOPIC_EVENTS | oms.events.v1 | string | All | No |  |
| KAFKA_RETRY_ATTEMPTS | 3 | integer | All | No |  |


## Feature Flags


| Key | Default Value | Type | Environment | Secret | Description |
| --- | --- | --- | --- | --- | --- |
| FF_LOYALTY_DISCOUNTS | true | boolean | Prod | No | Enable loyalty pricing engine |
| FF_NEW_CHECKOUT_FLOW | false | boolean | Dev | No | Canary: new UI checkout |
| FF_ASYNC_FULFILMENT | true | boolean | All | No | Use async fulfilment pipeline |
| FF_RATE_LIMITING | true | boolean | Prod | No | Enable API rate limiting |
| FF_AUDIT_LOGGING | true | boolean | All | No | Write audit log to S3 |


## Observability


| Key | Default Value | Type | Environment | Secret | Description |
| --- | --- | --- | --- | --- | --- |
| LOG_LEVEL | INFO | enum | All | No | DEBUG|INFO|WARN|ERROR |
| OTEL_EXPORTER_ENDPOINT | http://otel:4317 | string | All | No | OpenTelemetry collector |
| METRICS_PORT | 9090 | integer | All | No | Prometheus scrape port |
| SENTRY_DSN | *** | string | Prod | Yes* | Error tracking DSN |
