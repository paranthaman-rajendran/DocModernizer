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
title: Performance and Scalability
version: '1.0'
---

## SLOs

| Endpoint / Operation | P50 | P95 | P99 | Availability |
| --- | --- | --- | --- | --- |
| POST /orders | 45 ms | 120 ms | 180 ms | 99.95% |
| GET /orders/{id} | 8 ms | 25 ms | 60 ms | 99.99% |
| GET /orders (list) | 15 ms | 55 ms | 140 ms | 99.99% |
| POST /orders/{id}/confirm | 80 ms | 220 ms | 400 ms | 99.95% |
| POST /orders/{id}/cancel | 30 ms | 90 ms | 160 ms | 99.95% |
| Kafka event publish (order.*) | < 5 ms | < 12 ms | < 30 ms | 99.99% |
| Kafka event consume (payment.*) | < 50 ms E2E | < 120 ms | < 300 ms | 99.95% |


## Scaling Strategy

| Dimension | Strategy | Trigger |
| --- | --- | --- |
| Horizontal Pod Autoscaler | Scale order-service pods 3 → 12 | CPU > 60% or RPS > 300/pod |
| Kafka partitions | 32 partitions on high-volume topics | Allows up to 32 parallel consumers |
| DB read replicas | 3 read replicas per region | Route 80% of GET traffic to replicas |
| Redis cluster | 6-node cluster (3 primary + 3 replica) | Shard by key prefix |
| Connection pool | 50 connections per pod (configurable) | Limit via DB_POOL_MAX |
| Circuit breaker | Open at 50% error rate in 10 s window | Istio + Resilience4j |
