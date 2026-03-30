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
title: Kafka Event Architecture
version: '1.0'
---

All state-change notifications within the OMS platform are propagated via Apache Kafka domain events. The OMS publishes to twelve topics covering the full order lifecycle. Consumers subscribe to only the topics relevant to their bounded context. The diagram below illustrates the fan-out pattern for the order.paid event, which triggers fulfilment, invoicing, and customer notification.


![diagram](./images/img-004.png)

*Figure 4 – Kafka event fan-out: order.paid topic consumer topology*


## Schema Registry
All Kafka topics use Avro schemas registered in the Confluent Schema Registry. Schema compatibility is set to BACKWARD for most topics, ensuring new producers can add optional fields without breaking existing consumers.
## Consumer Groups
- Each consuming service uses a dedicated consumer group ID.
- Consumer group IDs follow the pattern: <service-name>-<topic-name>-consumer.
- Partition assignment uses the cooperative sticky assignor for stable distribution.
- Dead Letter Queue (DLQ) topics capture unprocessable messages for investigation.
## Event Ordering Guarantee
Events for the same order_id are always published to the same Kafka partition (order_id is the partition key). This guarantees that consumers process events for a given order in the order they were published, even at high throughput.
