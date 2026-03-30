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
title: API Endpoints
version: '1.0'
---

# API Endpoints


## REST API Endpoints

All endpoints are prefixed with /api/v1. Authentication via Bearer token (OAuth 2.0). Rate limit: 1000 req/min per client. Responses are JSON.


## Order Endpoints


| Method | Path | Description | Auth Required | Request Body | Response | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| POST | /orders | Create a new order | Yes | OrderRequest | 201 OrderResponse | Triggers order.created event |
| GET | /orders/{id} | Fetch order by ID | Yes | — | 200 OrderResponse |  |
| GET | /orders | List orders with filters | Yes | — | 200 OrderPage | Supports ?status, ?from, ?to |
| PATCH | /orders/{id}/status | Update order status | Yes | StatusRequest | 200 OrderResponse | Allowed transitions only |
| DELETE | /orders/{id} | Cancel an order | Yes | — | 204 No Content | Soft-delete; sets status=CANCELLED |


## Fulfilment Endpoints


| Method | Path | Description | Auth Required | Request Body | Response | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| POST | /fulfilments | Trigger fulfilment for an order | Yes | FulfilRequest | 202 Accepted | Async; webhook on completion |
| GET | /fulfilments/{id} | Get fulfilment status | Yes | — | 200 FulfilResponse |  |
| POST | /fulfilments/{id}/retry | Retry failed fulfilment | Yes | — | 202 Accepted | Max 3 retries |


## Webhook Events


| Event Name | Trigger | Payload Schema | Retry Policy |  |  |  |
| --- | --- | --- | --- | --- | --- | --- |
| order.created | New order accepted | OrderEvent v2 | 3 retries, exponential backoff |  |  |  |
| order.status_changed | Status transition occurred | StatusEvent v1 | 3 retries, exponential backoff |  |  |  |
| fulfilment.completed | Warehouse confirms despatch | FulfilEvent v1 | 5 retries, 30 s interval |  |  |  |
| fulfilment.failed | Warehouse reports failure | FulfilFailEvent v1 | 3 retries, then dead-letter |  |  |  |
