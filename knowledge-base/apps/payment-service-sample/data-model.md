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
title: Data Model
version: '1.0'
---

The core entity is the Transaction record, which captures every payment attempt.
## Transaction

| Field | Type | Description |
| --- | --- | --- |
| id | UUID | Primary key |
| amount | DECIMAL(12,2) | Transaction amount |
| currency | CHAR(3) | ISO 4217 currency code |
| status | ENUM | pending | completed | failed | refunded |
| created_at | TIMESTAMPTZ | UTC creation timestamp |
