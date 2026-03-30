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
title: Business Rules
version: '1.0'
---

# Business Rules

These rules govern order lifecycle transitions and fulfilment behaviour. Rules are enforced at the service layer. Violations return HTTP 422.


## Order Validation Rules


| Rule ID | Rule Name | Condition | Action | Priority | Owner |
| --- | --- | --- | --- | --- | --- |
| BR-001 | Minimum order value | order.total_amount >= 0.01 | Reject order | High | Product |
| BR-002 | Currency whitelist | order.currency IN ('GBP','USD','EUR','AUD') | Reject order | High | Finance |
| BR-003 | Max items per order | COUNT(order.items) <= 250 | Reject order | Medium | Product |
| BR-004 | Customer must be active | customer.status = 'ACTIVE' | Reject order | High | Compliance |
| BR-005 | No duplicate SKUs per order | COUNT(DISTINCT sku) = COUNT(sku) per order | Merge quantities instead | Low | Product |


## Status Transition Rules


| Rule ID | Rule Name | Condition | Action | Priority | Owner |
| --- | --- | --- | --- | --- | --- |
| BR-010 | PENDING → CONFIRMED | Payment gateway returns success | Emit order.confirmed event | High | Payments |
| BR-011 | CONFIRMED → SHIPPED | Fulfilment.status = SHIPPED | Emit order.shipped event | High | Logistics |
| BR-012 | Any state → CANCELLED | Cancellation before warehouse picks | Refund if already charged | High | Compliance |
| BR-013 | No reversal of SHIPPED | order.status = SHIPPED is terminal | Return 422 | High | Logistics |


## Pricing Rules


| Rule ID | Rule Name | Condition | Action | Priority | Owner |
| --- | --- | --- | --- | --- | --- |
| BR-020 | Discount cap | discount_pct <= 70 per line item | Reject; require approval | High | Finance |
| BR-021 | Free shipping threshold | order.total_amount >= 50.00 (GBP) | Set shipping_cost = 0 | Medium | Product |
| BR-022 | Loyalty discount stacking | Only one loyalty discount per order | Apply higher, discard rest | Low | Product |
