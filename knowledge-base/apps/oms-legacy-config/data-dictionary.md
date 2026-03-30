---
app: oms-legacy-config
domain: platform
last_reviewed: '2026-03-30'
owners:
- platform-team
source: oms-legacy-config.xlsx
status: draft
tags:
- platform
- oms-legacy-config
title: Data Dictionary
version: '1.0'
---

# Data Dictionary

Canonical field definitions for all OMS domain objects. Types follow PostgreSQL conventions. All timestamps are UTC.


## Order


| Field | Type | Key | Nullable | Description | Notes |
| --- | --- | --- | --- | --- | --- |
| id | UUID | PK | NOT NULL | Primary key | Generated server-side |
| customer_id | UUID | FK | NOT NULL | References customers.id |  |
| status | VARCHAR(20) |  | NOT NULL | PENDING|CONFIRMED|SHIPPED|CANCELLED | State machine enforced |
| total_amount | DECIMAL(12,2) |  | NOT NULL | Order total inclusive of tax |  |
| currency | CHAR(3) |  | NOT NULL | ISO 4217 code | Default: GBP |
| created_at | TIMESTAMPTZ |  | NOT NULL | Creation timestamp |  |
| updated_at | TIMESTAMPTZ |  | NOT NULL | Last modification timestamp | Auto-updated by trigger |
| metadata | JSONB |  | NULL | Arbitrary key-value store |  |


## Order Item


| Field | Type | Key | Nullable | Description | Notes |
| --- | --- | --- | --- | --- | --- |
| id | UUID | PK | NOT NULL | Primary key |  |
| order_id | UUID | FK | NOT NULL | References orders.id | Cascade delete |
| sku | VARCHAR(50) |  | NOT NULL | Product SKU |  |
| quantity | INTEGER |  | NOT NULL | Units ordered | Must be > 0 |
| unit_price | DECIMAL(10,2) |  | NOT NULL | Price per unit at time of order | Snapshot — not live price |
| discount_pct | DECIMAL(5,2) |  | NULL | Line-item discount percentage | 0.00–100.00 |


## Fulfilment


| Field | Type | Key | Nullable | Description | Notes |
| --- | --- | --- | --- | --- | --- |
| id | UUID | PK | NOT NULL | Primary key |  |
| order_id | UUID | FK | NOT NULL | References orders.id |  |
| warehouse_id | VARCHAR(10) |  | NOT NULL | Warehouse location code | e.g. UK-LON-01 |
| status | VARCHAR(20) |  | NOT NULL | PENDING|PICKING|SHIPPED|FAILED |  |
| shipped_at | TIMESTAMPTZ |  | NULL | Despatch confirmation timestamp |  |
| tracking_ref | VARCHAR(100) |  | NULL | Carrier tracking reference |  |
