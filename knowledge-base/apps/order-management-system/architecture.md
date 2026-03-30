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
title: Architecture
version: '1.0'
---

## Architecture Principles
The architecture follows a microservices pattern, with each bounded context encapsulated in an independently deployable service. Services communicate asynchronously via Apache Kafka for event-driven workflows and synchronously via REST/gRPC for real-time queries. All services are containerised using Docker and orchestrated by Kubernetes running on AWS EKS. A dedicated API Gateway layer handles authentication, rate limiting, request routing, and observability across all public-facing endpoints.

| Principle | Description |
| --- | --- |
| Single Responsibility | Each service owns exactly one bounded context and its data store. |
| Event-Driven by Default | State changes are propagated via domain events; polling is prohibited. |
| API-First | All capabilities are exposed via versioned, documented APIs before implementation begins. |
| Fail Fast | Services validate inputs at the boundary and reject invalid requests immediately. |
| Design for Failure | Every downstream call has a timeout, retry policy, and circuit breaker. |
| Observability First | Every service emits structured logs, metrics, and distributed traces from day one. |
| Security by Default | Zero-trust networking; least-privilege IAM; secrets never in code or config files. |
| Immutable Infrastructure | Servers are never patched in place; new AMIs/images replace old ones. |


## High-Level System Diagram
[Insert architecture diagram here — recommended tool: draw.io or Miro export. The diagram should show: API Gateway, all 14 microservices, Kafka cluster, PostgreSQL instances, Redis clusters, Elasticsearch, S3, and external integrations.]
## Service Inventory

| Service | Language | Owns | Exposes | Consumes Events |
| --- | --- | --- | --- | --- |
| order-service | Java | Order aggregate | REST + gRPC | inventory.reserved, payment.captured |
| pricing-service | Java | Price rules, promotions | REST | catalogue.price_updated |
| tax-service | Java | Tax calculation | REST | — |
| payment-adapter | Java | Payment state | REST | order.confirmed |
| inventory-client | Java | Reservation state | gRPC | order.created |
| fulfilment-service | Java | Fulfilment workflow | REST + gRPC | order.paid |
| shipment-service | Java | Shipment tracking | REST | fulfilment.dispatched |
| notification-service | Python | Notification dispatch | REST | order.*, shipment.* |
| invoice-service | Java | Invoice generation | REST | order.completed |
| returns-service | Java | Returns/RMA workflow | REST | order.delivered |
| search-indexer | Python | Elasticsearch index | — | order.* |
| reporting-service | Python | Aggregated reports | REST | order.*, invoice.* |
| audit-service | Java | Immutable audit log | REST (read-only) | all topics |
| gateway-service | Java | Auth, routing, rate-limit | REST (public) | — |


## Communication Patterns
### Synchronous (REST / gRPC)
Synchronous calls are used exclusively for read queries and for operations where the caller requires an immediate response before proceeding (e.g., pricing calculation during checkout). All synchronous calls are governed by the following SLOs:

| Operation Type | Timeout | Retry Policy | Circuit Breaker Threshold |
| --- | --- | --- | --- |
| Read (query) | 500 ms | 3 attempts, exponential backoff | 50% errors in 10 s window |
| Write (command) | 2,000 ms | 1 attempt (idempotency key required) | 25% errors in 10 s window |
| Bulk / batch | 30,000 ms | 1 attempt | 10% errors in 60 s window |


### Asynchronous (Kafka)
All state-change notifications are published as domain events to Kafka. Consumers are responsible for idempotent processing. Every event envelope follows the CloudEvents 1.0 specification.

| Topic | Producer | Key Consumers | Retention | Partitions |
| --- | --- | --- | --- | --- |
| order.created | order-service | inventory-client, pricing-service, audit-service | 7 days | 32 |
| order.confirmed | order-service | payment-adapter, notification-service | 7 days | 32 |
| order.paid | order-service | fulfilment-service, invoice-service | 7 days | 32 |
| order.completed | order-service | invoice-service, reporting-service | 30 days | 16 |
| order.cancelled | order-service | inventory-client, notification-service, audit-service | 7 days | 16 |
| payment.captured | payment-adapter | order-service | 7 days | 32 |
| payment.failed | payment-adapter | order-service, notification-service | 7 days | 16 |
| inventory.reserved | inventory-client | order-service | 3 days | 32 |
| fulfilment.dispatched | fulfilment-service | shipment-service, notification-service | 7 days | 16 |
| shipment.delivered | shipment-service | order-service, returns-service, notification-service | 30 days | 16 |


## Deployment Topology
All services are deployed to Kubernetes. Each service has a dedicated Helm chart stored in the platform/helm-charts repository. ArgoCD monitors the main branch and synchronises cluster state automatically. The following environments are maintained:

| Environment | Purpose | AWS Region | Replicas (per service) | Auto-scaling |
| --- | --- | --- | --- | --- |
| development | Local developer testing | us-east-1 | 1 | No |
| integration | CI pipeline validation | us-east-1 | 1 | No |
| staging | Pre-production verification | us-east-1 | 2 | No |
| production-us | US customer traffic | us-east-1 | 3–12 | Yes (HPA) |
| production-eu | EU customer traffic | eu-west-1 | 3–12 | Yes (HPA) |
| production-ap | APAC customer traffic | ap-southeast-1 | 2–8 | Yes (HPA) |
| production-ca | Canada customer traffic | ca-central-1 | 2–6 | Yes (HPA) |
| dr-standby | Disaster recovery | us-west-2 | 1 | No |
