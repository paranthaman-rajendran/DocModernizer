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
title: API Reference
version: '1.0'
---

## General Conventions
All OMS REST API endpoints conform to the following conventions. Deviations are documented inline within the relevant endpoint section.

| Convention | Value |
| --- | --- |
| Base URL (production) | https://api.oms.example.com/v4 |
| Base URL (staging) | https://api-staging.oms.example.com/v4 |
| Protocol | HTTPS only (TLS 1.2 minimum, TLS 1.3 preferred) |
| Authentication | Bearer token (OAuth 2.0) in Authorization header |
| Content-Type | application/json for all request and response bodies |
| Date format | ISO 8601 with UTC timezone (e.g. 2026-03-29T14:30:00Z) |
| Pagination | Cursor-based; parameters: cursor, limit (max 200, default 20) |
| Versioning | URI path versioning (/v4/). Deprecation notice: 6 months minimum |
| Rate limiting | 1,000 req/min per client_id; headers: X-RateLimit-Remaining |
| Idempotency | POST / PATCH accept Idempotency-Key header (UUID v4) |
| Error format | RFC 7807 Problem Details (application/problem+json) |
| Compression | gzip accepted and returned when Accept-Encoding: gzip is sent |


## Authentication
### Obtaining a Token
Tokens are issued by the Keycloak identity provider. Machine-to-machine clients use the client_credentials grant. User-context calls (e.g. from the customer portal) use the authorization_code flow with PKCE.
POST https://auth.example.com/realms/commerce/protocol/openid-connect/token
Content-Type: application/x-www-form-urlencoded

grant_type=client_credentials&client_id=<ID>&client_secret=<SECRET>

| Response Field | Type | Description |
| --- | --- | --- |
| access_token | string | JWT Bearer token — include in Authorization header |
| expires_in | integer | Token lifetime in seconds (typically 3600) |
| token_type | string | Always 'Bearer' |
| scope | string | Space-delimited list of granted OAuth scopes |


## Orders

| Method | Path | Description |
| --- | --- | --- |
| POST | /orders | Create a new order |
| GET | /orders | List orders (paginated, filterable) |
| GET | /orders/{id} | Retrieve a single order by ID |
| GET | /orders/number/{number} | Retrieve a single order by order number |
| PATCH | /orders/{id} | Update mutable order fields |
| POST | /orders/{id}/confirm | Confirm a created order |
| POST | /orders/{id}/cancel | Cancel an order |
| GET | /orders/{id}/events | Get full event history for an order |
| GET | /orders/{id}/lines | List all line items |
| POST | /orders/{id}/lines | Add a line item (pre-confirmation only) |
| DELETE | /orders/{id}/lines/{lid} | Remove a line item (pre-confirmation only) |
| GET | /orders/{id}/payments | List payment attempts |
| GET | /orders/{id}/shipments | List shipments for an order |
| GET | /orders/{id}/invoices | List invoices for an order |
| GET | /orders/{id}/returns | List returns for an order |
| POST | /orders/{id}/tags | Add or update operational tags |
| DELETE | /orders/{id}/tags/{key} | Remove a tag |


### POST /orders — Create Order
Creates a new order in created status. Returns the full order object.

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| customer_id | UUID | Yes | The customer placing the order |
| channel | string | Yes | Sales channel: web | mobile | pos | api | marketplace |
| currency | string | Yes | ISO 4217 code (e.g. USD, GBP, EUR) |
| shipping_address | Address | Yes | See Address object schema |
| billing_address | Address | No | Defaults to shipping_address if omitted |
| lines | Line[] | Yes | Minimum one line item required |
| locale | string | No | BCP 47 locale. Default: en-US |
| notes | string | No | Internal notes (not visible to customer) |
| metadata | object | No | Arbitrary key-value pairs (string values only) |
| idempotency_key | UUID | Recommended | Prevents duplicate order creation on retries |



| HTTP Status | Meaning |
| --- | --- |
| 201 Created | Order successfully created. Body contains full Order object. |
| 400 Bad Request | Validation failure. Body contains problem details with field-level errors. |
| 401 Unauthorized | Missing or invalid Bearer token. |
| 409 Conflict | Idempotency key already used for a different request payload. |
| 422 Unprocessable Entity | Business rule violation (e.g. product not purchasable in requested currency). |
| 429 Too Many Requests | Rate limit exceeded. Retry after X-RateLimit-Reset timestamp. |
| 500 Internal Server Error | Unexpected server error. Retry with exponential backoff. |


### GET /orders — List Orders
Returns a paginated list of orders matching the supplied filters.

| Query Parameter | Type | Description |
| --- | --- | --- |
| cursor | string | Opaque pagination cursor from previous response |
| limit | integer | Page size 1–200 (default: 20) |
| customer_id | UUID | Filter by customer |
| status | string | Filter by order status (comma-separated for multiple) |
| channel | string | Filter by sales channel |
| currency | string | Filter by currency code |
| created_from | datetime | ISO 8601 lower bound for created_at |
| created_to | datetime | ISO 8601 upper bound for created_at |
| order_number | string | Prefix or exact match search on order_number |
| sort | string | Sort field: created_at (default), updated_at, grand_total |
| order | string | Sort direction: desc (default) | asc |
| tag | string | Filter by tag key=value (e.g. tag=region:EMEA) |


## Returns

| Method | Path | Description |
| --- | --- | --- |
| POST | /returns | Initiate a return (RMA) request |
| GET | /returns | List returns (paginated, filterable) |
| GET | /returns/{id} | Retrieve a single return |
| POST | /returns/{id}/approve | Approve a pending return |
| POST | /returns/{id}/reject | Reject a pending return |
| POST | /returns/{id}/receive | Mark returned items as received |
| POST | /returns/{id}/refund | Issue refund against received return |
| GET | /returns/{id}/lines | List line items in a return |


## Webhooks
The OMS supports outbound webhooks for real-time event notification to registered external systems. Webhooks are delivered via HTTPS POST with HMAC-SHA256 signatures in the X-OMS-Signature header.

| Event | Trigger | Payload |
| --- | --- | --- |
| order.created | New order is placed | Full Order object |
| order.confirmed | Order confirmed | Order id, status, timestamp |
| order.paid | Payment captured | Order id, payment_attempt_id, amount |
| order.cancelled | Order cancelled | Order id, reason, cancelled_at |
| order.completed | Order lifecycle closed | Order id, completed_at |
| shipment.dispatched | Shipment leaves warehouse | Shipment id, carrier, tracking_number |
| shipment.delivered | Carrier confirms delivery | Shipment id, delivered_at |
| return.requested | Customer requests return | Return id, order_id, lines[] |
| return.received | Warehouse receives returned goods | Return id, received_at |
| refund.issued | Refund processed | Refund id, amount, method |
| invoice.generated | Invoice PDF ready | Invoice id, pdf_url, order_id |
