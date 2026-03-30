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
title: Data Model
version: '1.0'
---

## Overview
The OMS data model is owned exclusively by the order-service. No other service has direct database access. All reads by other services go through the OMS REST API or by consuming domain events from Kafka. The primary data store is PostgreSQL 16 with separate schemas per bounded context. JSONB columns are used for extensible metadata and for storing third-party payload snapshots.

| Entity / Table | Description |
| --- | --- |
| orders | Root aggregate representing a customer order |
| order_lines | Individual product line items within an order |
| order_events | Immutable event log for every state transition |
| addresses | Shipping and billing address snapshots |
| promotions_applied | Record of discount codes and promotions applied |
| payment_attempts | History of all payment authorisation attempts |
| fulfilment_requests | Outbound fulfilment instruction sent to WMS |
| shipments | Shipment records linked to fulfilment requests |
| shipment_tracking | Carrier tracking events per shipment |
| invoices | Invoice metadata and PDF storage reference |
| credit_notes | Credit notes issued against invoices |
| returns | Return merchandise authorisation (RMA) records |
| return_lines | Individual line items within a return |
| refunds | Refund records linked to returns or manual adjustments |
| tax_snapshots | Point-in-time tax calculation results |
| price_snapshots | Point-in-time pricing snapshots per order line |
| notifications_sent | Audit of customer communications dispatched |
| tags | Arbitrary key-value labels for operational tagging |


## orders
The central table. Each row represents one customer order at a point in time.

| Column | Type | Nullable | Default | Description |
| --- | --- | --- | --- | --- |
| id | UUID | No | gen_random_uuid() | Primary key |
| order_number | VARCHAR(30) | No | generated | Human-readable reference (e.g. ORD-20260329-00042) |
| customer_id | UUID | No | — | Foreign key to identity provider customer record |
| status | order_status | No | created | Current lifecycle state (see Status enum) |
| channel | VARCHAR(30) | No | — | Sales channel: web, mobile, pos, api, marketplace |
| currency | CHAR(3) | No | — | ISO 4217 currency code |
| subtotal | NUMERIC(14,4) | No | 0 | Sum of line item prices before discounts |
| discount_total | NUMERIC(14,4) | No | 0 | Total promotional discounts applied |
| tax_total | NUMERIC(14,4) | No | 0 | Total tax calculated at time of order |
| shipping_total | NUMERIC(14,4) | No | 0 | Shipping and handling charges |
| grand_total | NUMERIC(14,4) | No | 0 | Final payable amount |
| shipping_address_id | UUID | No | — | FK to addresses |
| billing_address_id | UUID | No | — | FK to addresses |
| locale | VARCHAR(10) | Yes | NULL | BCP 47 locale tag (e.g. en-US, de-DE) |
| notes | TEXT | Yes | NULL | Internal operator notes |
| metadata | JSONB | Yes | '{}' | Extensible key-value bag for channel-specific data |
| ip_address | INET | Yes | NULL | Client IP at time of order placement |
| user_agent | TEXT | Yes | NULL | Browser/app user-agent string |
| created_at | TIMESTAMPTZ | No | now() | UTC creation timestamp |
| updated_at | TIMESTAMPTZ | No | now() | Auto-updated on every write |
| completed_at | TIMESTAMPTZ | Yes | NULL | Timestamp when order reached completed status |
| cancelled_at | TIMESTAMPTZ | Yes | NULL | Timestamp when order was cancelled |
| version | INTEGER | No | 1 | Optimistic locking version counter |


### order_status Enum

| Status | Description | Allowed Transitions |
| --- | --- | --- |
| created | Order placed but not yet confirmed | confirmed, cancelled |
| confirmed | Order validated and accepted | pending_payment, cancelled |
| pending_payment | Awaiting payment authorisation | paid, payment_failed, cancelled |
| payment_failed | Payment declined or errored | pending_payment, cancelled |
| paid | Payment successfully captured | in_fulfilment, cancelled |
| in_fulfilment | Sent to warehouse for processing | partially_shipped, shipped, cancelled |
| partially_shipped | Some lines dispatched | shipped |
| shipped | All lines dispatched | delivered |
| delivered | Carrier confirmed delivery | completed, return_requested |
| return_requested | Customer initiated a return | return_in_progress |
| return_in_progress | Return authorised and in transit | returned |
| returned | Items received back at warehouse | refunded, completed |
| refunded | Refund issued to customer | completed |
| completed | Terminal state — order lifecycle closed | — (terminal) |
| cancelled | Order cancelled before fulfilment | — (terminal) |


## order_lines

| Column | Type | Nullable | Description |
| --- | --- | --- | --- |
| id | UUID | No | Primary key |
| order_id | UUID | No | FK to orders.id |
| product_id | UUID | No | Reference to Product catalogue (external) |
| sku | VARCHAR(80) | No | Stock-keeping unit at time of order |
| product_name | VARCHAR(255) | No | Snapshot of product name at order time |
| quantity | INTEGER | No | Ordered quantity (minimum 1) |
| unit_price | NUMERIC(14,4) | No | Price per unit at time of order (pre-discount) |
| discount_amount | NUMERIC(14,4) | No | Per-line discount amount |
| tax_amount | NUMERIC(14,4) | No | Per-line tax amount |
| line_total | NUMERIC(14,4) | No | Computed: (unit_price * quantity) - discount + tax |
| status | line_status | No | Line-level fulfilment status |
| weight_kg | NUMERIC(8,3) | Yes | Product weight snapshot for shipping calculation |
| metadata | JSONB | Yes | Custom attributes (e.g. gift wrapping, personalisation) |
| created_at | TIMESTAMPTZ | No | Row creation timestamp |


## payment_attempts

| Column | Type | Nullable | Description |
| --- | --- | --- | --- |
| id | UUID | No | Primary key |
| order_id | UUID | No | FK to orders.id |
| gateway | VARCHAR(60) | No | Payment gateway used (stripe, adyen, paypal, braintree) |
| gateway_reference | VARCHAR(120) | Yes | Gateway-assigned transaction ID |
| amount | NUMERIC(14,4) | No | Amount submitted for authorisation |
| currency | CHAR(3) | No | ISO 4217 currency |
| method | VARCHAR(40) | No | card, bank_transfer, wallet, bnpl, gift_card |
| card_last4 | CHAR(4) | Yes | Last 4 digits (never store full PAN) |
| card_brand | VARCHAR(20) | Yes | visa, mastercard, amex, discover |
| status | payment_status | No | pending, authorised, captured, declined, error, refunded |
| failure_code | VARCHAR(60) | Yes | Gateway-specific decline code |
| failure_message | TEXT | Yes | Human-readable decline message |
| three_ds_status | VARCHAR(20) | Yes | 3DS challenge result |
| initiated_at | TIMESTAMPTZ | No | When the attempt was initiated |
| resolved_at | TIMESTAMPTZ | Yes | When a terminal status was received |
| idempotency_key | VARCHAR(120) | No | Unique key for safe retries |
| raw_response | JSONB | Yes | Full gateway response (masked) |


## Database Indexes

| Table | Index Name | Columns | Type | Reason |
| --- | --- | --- | --- | --- |
| orders | idx_orders_customer | customer_id, created_at DESC | BTree | Customer order history queries |
| orders | idx_orders_status | status, created_at DESC | BTree | Status-based filtering |
| orders | idx_orders_number | order_number | BTree UNIQUE | Human-readable lookup |
| orders | idx_orders_created | created_at DESC | BTree | Chronological listing |
| orders | idx_orders_metadata | metadata | GIN | JSONB key-value search |
| order_lines | idx_lines_order | order_id | BTree | All lines for an order |
| order_lines | idx_lines_sku | sku, created_at DESC | BTree | SKU-based analytics |
| payment_attempts | idx_pay_order | order_id, initiated_at DESC | BTree | Payment history per order |
| payment_attempts | idx_pay_idempotency | idempotency_key | BTree UNIQUE | Duplicate prevention |
| order_events | idx_events_order | order_id, occurred_at ASC | BTree | Event timeline per order |
| shipments | idx_shipments_order | order_id | BTree | Shipments per order |
| shipment_tracking | idx_tracking_shipment | shipment_id, event_time DESC | BTree | Tracking timeline |
