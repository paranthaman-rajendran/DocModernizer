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
title: Operational Runbooks
version: '1.0'
---

## High Error Rate on POST /orders
- Check Datadog dashboard: OMS > Service Health > Error Rate.
- Identify error type distribution: 4xx vs 5xx.
- If predominantly 5xx: check recent deployments in ArgoCD. Rollback if correlated.
- Check order-service pod logs: kubectl logs -l app=order-service -n oms --tail=500
- Look for database connection errors, Kafka producer failures, or downstream timeouts.
- If DB connection pool exhausted: restart pods to release connections, page DBA.
- If Kafka producer failing: check broker health in MSK console.
- Page the on-call engineer if error rate exceeds 2% for more than 5 minutes.

## Kafka Consumer Lag Growing
- Identify the affected consumer group: check Datadog kafka_consumer_lag metric.
- Determine the topic and partition with the highest lag.
- Check for poison messages in the consumer logs (deserialization errors).
- If poison messages found: move them to the DLQ topic manually using kafka-consumer-groups.sh.
- Scale consumer pods if processing is healthy but throughput is insufficient.
- kubectl scale deployment fulfilment-service --replicas=6 -n oms
- Monitor lag reduction over the next 10 minutes.
- If lag does not reduce, escalate to the owning service team.

## Database Failover Recovery
- AWS RDS Multi-AZ failover is automatic. DNS propagation typically takes 60–90 seconds.
- Monitor order-service readiness probe — it will fail during failover and recover automatically.
- Check active DB connections after recovery: SELECT count(*) FROM pg_stat_activity;
- If connection pool is not recovering: rolling restart of order-service pods.
- kubectl rollout restart deployment/order-service -n oms
- Verify post-failover: run the synthetic order placement test.
- Notify the data platform team — they will need to re-point read replicas.
