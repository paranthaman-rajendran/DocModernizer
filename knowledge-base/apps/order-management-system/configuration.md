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
title: Configuration
version: '1.0'
---

## Environment Variables
All service configuration is managed via environment variables injected at runtime by Kubernetes ConfigMaps (non-sensitive) and Vault Agent Injector (secrets). Never set secret values in ConfigMaps or Helm values files.

| Variable | Required | Default | Description |
| --- | --- | --- | --- |
| SERVER_PORT | No | 8080 | HTTP listener port |
| DB_HOST | Yes | — | PostgreSQL hostname |
| DB_PORT | No | 5432 | PostgreSQL port |
| DB_NAME | Yes | — | Database name |
| DB_USER | Yes | — | Database username |
| DB_PASSWORD | Yes (secret) | — | Database password (injected by Vault) |
| DB_POOL_MIN | No | 5 | Minimum connection pool size |
| DB_POOL_MAX | No | 50 | Maximum connection pool size |
| KAFKA_BROKERS | Yes | — | Comma-separated Kafka broker list |
| KAFKA_GROUP_ID | No | order-service | Consumer group identifier |
| KAFKA_AUTO_OFFSET_RESET | No | earliest | Offset reset policy: earliest | latest |
| REDIS_HOST | Yes | — | Redis primary hostname |
| REDIS_PORT | No | 6379 | Redis port |
| REDIS_PASSWORD | Yes (secret) | — | Redis auth password |
| VAULT_ADDR | Yes | — | HashiCorp Vault address |
| VAULT_ROLE | Yes | — | Kubernetes auth role |
| AUTH_JWKS_URI | Yes | — | JWKS endpoint of identity provider |
| AUTH_AUDIENCE | Yes | — | Expected JWT audience claim |
| PAYMENT_ADAPTER_URL | Yes | — | Internal URL of payment-adapter service |
| INVENTORY_CLIENT_URL | Yes | — | Internal URL of inventory-client service |
| FULFILMENT_SERVICE_URL | Yes | — | Internal URL of fulfilment-service |
| NOTIFICATION_SERVICE_URL | Yes | — | Internal URL of notification-service |
| LOG_LEVEL | No | INFO | Log level: DEBUG | INFO | WARN | ERROR |
| TRACING_ENABLED | No | true | Enable distributed tracing via OpenTelemetry |
| OTEL_EXPORTER_ENDPOINT | No | — | OTLP gRPC endpoint for trace export |
| METRICS_ENABLED | No | true | Enable Prometheus metrics endpoint at /actuator/prometheus |
| FEATURE_SPLIT_SHIPMENTS | No | false | Enable partial/split shipment support |
| FEATURE_MULTI_CURRENCY | No | true | Enable multi-currency order placement |
| MAX_LINES_PER_ORDER | No | 200 | Hard limit on line items per order |
| ORDER_NUMBER_PREFIX | No | ORD | Prefix for generated order numbers |
