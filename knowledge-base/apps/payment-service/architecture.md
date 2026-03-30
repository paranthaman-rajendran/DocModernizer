---
app: payment-service
domain: billing
last_reviewed: '2026-03-29'
owners:
- payments-team
status: draft
tags:
- billing
- payment-service
title: Architecture
version: '1.0'
---

The service is built on Python/FastAPI and communicates via REST and Kafka events.
## Key Components
API Gateway — receives and validates incoming payment requests.
Transaction Engine — processes charges and updates ledger.
Event Publisher — emits payment.completed and payment.failed Kafka events.
## Tech Stack

| Layer | Technology | Version |
| --- | --- | --- |
| Language | Python | 3.12 |
| Framework | FastAPI | 0.115 |
| Database | PostgreSQL | 16 |
| Message Bus | Kafka | 3.7 |
