---
app: payment-service-sample
domain: platform
last_reviewed: '2026-03-30'
owners:
- platform-team
status: draft
tags:
- platform
- payment-service-sample
title: API Reference
version: '1.0'
---

All endpoints require Bearer token authentication.
## POST /transactions
Creates a new payment transaction.
**Request Body Fields:**
- amount (required) — decimal charge amount
- currency (required) — ISO 4217 code
- customer_id (required) — UUID of the customer
## GET /transactions/{id}
Returns the full transaction record for the given ID.
