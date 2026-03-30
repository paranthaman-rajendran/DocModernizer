---
app: oms-with-diagrams
domain: platform
last_reviewed: '2026-03-30'
owners:
- platform-team
status: draft
tags:
- platform
- oms-with-diagrams
title: System Architecture
version: '1.0'
---

The OMS follows a microservices architecture with strict bounded context isolation. All external traffic enters via the API Gateway, which handles authentication, rate limiting, and request routing. Internal service communication uses REST for synchronous operations and Kafka for asynchronous event propagation.


![diagram](./images/img-002.png)

*Figure 2 – OMS high-level architecture: clients, gateway, services, data layer*


## Architectural Decisions
- No shared database — each service owns its data store exclusively.
- API Gateway enforces OAuth 2.0 authentication for all external calls.
- Istio service mesh provides mTLS between all internal services.
- Stateless services — session state held in Redis, not in-process.
## Service Boundaries
Each box in the architecture diagram represents an independently deployable service with its own repository, CI/CD pipeline, and Kubernetes Deployment. Services do not share code libraries except for the shared-contracts module which contains Avro schema definitions.
