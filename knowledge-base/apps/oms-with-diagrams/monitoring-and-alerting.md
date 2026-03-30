---
app: oms-with-diagrams
domain: platform
last_reviewed: '2026-03-30'
owners:
- platform-team
status: draft
tags:
- platform
- oms-with-diagrams
title: Monitoring and Alerting
version: '1.0'
---

All OMS services emit metrics in Prometheus format via the /actuator/prometheus endpoint. Datadog agents scrape these endpoints every 15 seconds. Distributed traces are exported via OpenTelemetry OTLP to the Datadog APM backend. Logs are structured JSON streamed to Datadog Logs.
## Dashboard Overview
The OMS Datadog workspace contains five primary dashboards, each scoped to a specific operational concern:
- Orders Overview — creation rate, status distribution, grand total histogram
- Payment Health — authorisation success rate, gateway latency, decline codes
- Service Health — P50/P95/P99 latency, error rate, saturation per service
- Kafka Health — consumer lag per group, broker throughput, partition distribution
- Infrastructure — pod count, CPU/memory per namespace, DB connection pool usage
## SLO Burn Rate Alerts
Alerting is structured around SLO burn rate — rather than raw thresholds. A fast-burn alert fires when the error budget is consumed at 14x the normal rate over the past hour. A slow-burn alert fires at 3x over the past 6 hours. Both must be acknowledged within 15 minutes of firing.
