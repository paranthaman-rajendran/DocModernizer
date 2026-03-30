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
title: Error Codes Reference
version: '1.0'
---

## Standard Error Response Format
All error responses conform to RFC 7807 Problem Details. The response body always contains at minimum: type, title, status, detail, and instance.
{
  "type": "https://errors.oms.example.com/validation-error",
  "title": "Validation Error",
  "status": 400,
  "detail": "The currency field must be a valid ISO 4217 code.",
  "instance": "/v4/orders",
  "errors": [
    { "field": "currency", "code": "INVALID_CURRENCY", "message": "'XYZ' is not a supported currency." }
  ]
}
## Business Error Codes

| Code | HTTP Status | Description | Resolution |
| --- | --- | --- | --- |
| ORDER_NOT_FOUND | 404 | No order with the supplied ID exists | Verify ID from order creation response |
| ORDER_IMMUTABLE | 409 | Order is in a terminal state and cannot be modified | No action — order is complete/cancelled |
| INVALID_STATUS_TRANSITION | 422 | Requested state change is not permitted | Check allowed transitions in Data Model section |
| INVALID_CURRENCY | 400 | Currency code not supported | Use a supported ISO 4217 code |
| CUSTOMER_NOT_FOUND | 422 | Supplied customer_id does not exist in the identity provider | Verify customer_id before creating order |
| LINE_MINIMUM | 400 | Order must contain at least one line item | Add at least one product line |
| LINE_LIMIT_EXCEEDED | 422 | Order exceeds MAX_LINES_PER_ORDER configuration limit | Split into multiple orders |
| PRODUCT_NOT_PURCHASABLE | 422 | Product is inactive, discontinued, or restricted in the order currency/region | Check product catalogue status |
| PRICE_CHANGED | 409 | Product price changed since order was created; re-price required | Recalculate the order pricing |
| INSUFFICIENT_STOCK | 422 | Inventory reservation failed — insufficient stock | Reduce quantity or select alternative SKU |
| PAYMENT_DECLINED | 402 | Payment gateway declined the transaction | See failure_code in payment_attempts |
| PAYMENT_DUPLICATE | 409 | Idempotency key matches existing payment attempt | Retrieve existing attempt — do not retry |
| RETURN_WINDOW_EXPIRED | 422 | Return requested outside the permitted return window | Escalate to CS for manual override |
| RETURN_NOT_ELIGIBLE | 422 | Line item is not eligible for return (e.g. digital goods) | Check product return policy |
| REFUND_EXCEEDS_PAID | 422 | Requested refund amount exceeds total paid amount | Reduce refund amount |
| WEBHOOK_URL_NOT_ALLOWED | 422 | Webhook target URL not in permitted domain allowlist | Register domain with OMS platform team |
| RATE_LIMIT_EXCEEDED | 429 | Client has exceeded rate limit quota | Back off and retry after X-RateLimit-Reset |
| IDEMPOTENCY_MISMATCH | 409 | Idempotency key reused with different request body | Generate a new idempotency key |
| FEATURE_DISABLED | 403 | Requested feature is not enabled for this tenant | Contact platform team to enable the feature flag |
| INTERNAL_ERROR | 500 | Unexpected internal service error | Retry with backoff; raise support ticket if persistent |
