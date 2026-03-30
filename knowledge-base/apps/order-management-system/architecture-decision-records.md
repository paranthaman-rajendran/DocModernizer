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
title: Architecture Decision Records
version: '1.0'
---

This section documents significant architectural decisions made during the design and evolution of the OMS. Each record captures the context, the decision taken, and the consequences — both positive and negative.
## ADR-001: PostgreSQL as the Primary Data Store

| Field | Value |
| --- | --- |
| Status | Accepted |


### Context
The OMS requires ACID transactions for order state transitions, support for JSONB metadata, and strong tooling for operational queries and auditing.
### Decision
PostgreSQL 16 with Multi-AZ RDS shall be the primary data store for all OMS entities.
### Consequences
**Positive:**
- ACID guarantees ensure order state consistency.
- JSONB provides flexibility for metadata without schema migrations.
- Mature operational tooling (pgAdmin, pg_stat_statements).
**Negative:**
- Horizontal write scaling requires careful sharding strategy at high volumes.
- RDS Multi-AZ adds cost vs single-AZ.

## ADR-002: Kafka for Domain Event Publishing

| Field | Value |
| --- | --- |
| Status | Accepted |


### Context
Multiple downstream services need to react to order state changes. Point-to-point REST callbacks would create tight coupling and complicate failure handling.
### Decision
Apache Kafka shall be the message bus for all OMS domain events. Events are at-least-once; consumers must implement idempotent handlers.
### Consequences
**Positive:**
- Decouples producers from consumers.
- Kafka's durable log enables event replay for new consumers.
- Supports high throughput (>1M events/day).
**Negative:**
- Consumers must handle duplicates.
- Kafka cluster adds operational overhead.

## ADR-003: Cursor-Based Pagination for List Endpoints

| Field | Value |
| --- | --- |
| Status | Accepted |


### Context
Offset-based pagination degrades at large offsets and produces inconsistent results when new records are inserted between pages.
### Decision
All list endpoints use opaque cursor-based pagination. Offset pagination is not supported.
### Consequences
**Positive:**
- Consistent results regardless of concurrent writes.
- O(1) query cost regardless of page depth.
**Negative:**
- Clients cannot jump to an arbitrary page number.
- Cursor is opaque — no human-readable page index.

## ADR-004: No Direct Database Access by External Services

| Field | Value |
| --- | --- |
| Status | Accepted |


### Context
Allowing multiple services to write directly to the orders database creates an implicit shared database anti-pattern, making schema changes impossible to coordinate safely.
### Decision
The order-service is the sole writer to the OMS database. All other services interact via the REST/gRPC API or via Kafka events.
### Consequences
**Positive:**
- Clear ownership of the Order aggregate.
- Schema changes can be made without coordinating all consumers.
- Audit trail is centralised.
**Negative:**
- Adds API round-trip latency vs direct DB access.
- order-service becomes a potential bottleneck.
