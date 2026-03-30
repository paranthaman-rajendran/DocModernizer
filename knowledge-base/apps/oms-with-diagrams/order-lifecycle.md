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
title: Order Lifecycle
version: '1.0'
---

The Order Management System manages orders through a well-defined state machine. Each status transition is atomic, logged as an immutable event, and triggers downstream domain events on Kafka. The diagram below illustrates the full lifecycle including the cancellation branch.
State transitions are enforced in the order-service domain layer. No external system can skip states or move an order backwards through the lifecycle. Terminal states (Completed, Cancelled) are irreversible.


![diagram](./images/img-001.png)

*Figure 1 – Order status lifecycle with cancellation branch*


## Key Lifecycle Rules
- An order can only be cancelled before it reaches In Fulfilment status.
- The Paid status is set atomically with the payment.captured Kafka event.
- Delivered is set by the shipment-service when the carrier confirms delivery.
- Completed is a manual or automated terminal close — no further changes allowed.
## Status Transition Events
Every status transition publishes a Kafka domain event. Consumers should process events idempotently as at-least-once delivery is guaranteed.
