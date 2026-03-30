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
title: Appendix B — Kafka Topic Schema Registry
version: '1.0'
---

All OMS Kafka topics use Avro schemas registered in the Confluent Schema Registry at https://schema-registry.internal.example.com. Consumers must use the Schema Registry deserializer — raw JSON consumers will fail.

| Topic | Schema Name | Version | Compatibility |
| --- | --- | --- | --- |
| order.created | OrderCreatedEvent | 7 | BACKWARD |
| order.confirmed | OrderConfirmedEvent | 4 | BACKWARD |
| order.paid | OrderPaidEvent | 5 | BACKWARD |
| order.completed | OrderCompletedEvent | 3 | FULL |
| order.cancelled | OrderCancelledEvent | 4 | BACKWARD |
| payment.captured | PaymentCapturedEvent | 6 | BACKWARD |
| payment.failed | PaymentFailedEvent | 4 | BACKWARD |
| fulfilment.dispatched | FulfilmentDispatchedEvent | 3 | BACKWARD |
| shipment.delivered | ShipmentDeliveredEvent | 2 | BACKWARD |
