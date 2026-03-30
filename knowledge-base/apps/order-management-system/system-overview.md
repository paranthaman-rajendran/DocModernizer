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
title: System Overview
version: '1.0'
---

## Purpose and Scope
The OMS is the system of record for all commercial transactions within the enterprise. It owns the Order aggregate and is the single authoritative source for order state. No other system may mutate order state directly; all state transitions are initiated through the OMS API or by consuming well-defined OMS-published domain events.
The system scope includes: order creation and validation, pricing and tax calculation, payment authorisation, fulfilment orchestration, shipment tracking, returns and refunds, invoicing, and customer communication triggers.
## Out of Scope
The following capabilities are explicitly outside OMS boundaries:
- Product catalogue management (owned by the Product Information Service)
- Inventory reservation and allocation (owned by the Inventory Service)
- Payment processing and settlement (owned by the Payment Gateway Adapter)
- Customer identity and authentication (owned by the Identity Provider)
- Warehouse pick, pack, and ship operations (owned by the WMS)
## Stakeholders

| Role | Team | Primary Interest |
| --- | --- | --- |
| Product Owner | Commerce Platform | Feature roadmap and business rules |
| Engineering Lead | OMS Squad | Technical design and delivery |
| Solution Architect | Enterprise Architecture | Integration standards and governance |
| Security Engineer | InfoSec | Compliance, threat modelling |
| SRE Lead | Platform Engineering | Reliability, SLOs, alerting |
| Data Engineer | Data Platform | Event schemas, analytics pipelines |
| Integration Lead | Partner Engineering | Third-party connector contracts |
| Finance Analyst | Finance Operations | Invoicing accuracy, reconciliation |


## Technology Stack

| Layer | Technology | Version | Justification |
| --- | --- | --- | --- |
| Primary Language | Java | 21 LTS | Strong ecosystem, performance, type safety |
| Secondary Language | Python | 3.12 | ETL scripts, ML pipelines, tooling |
| Web Framework | Spring Boot | 3.2 | Industry standard, mature observability |
| API Style | REST + gRPC | HTTP/2 | REST for external; gRPC for internal |
| Message Bus | Apache Kafka | 3.7 | Ordered, durable, high-throughput events |
| Primary DB | PostgreSQL | 16 | ACID, JSONB support, mature tooling |
| Cache | Redis | 7.2 | Session, rate-limit counters, ephemeral state |
| Search | Elasticsearch | 8.13 | Order search, analytics queries |
| Object Store | AWS S3 | — | Invoice PDFs, document archive |
| Container Runtime | Docker | 25 | Consistent build and deployment unit |
| Orchestration | Kubernetes (EKS) | 1.30 | Auto-scaling, self-healing, GitOps |
| Service Mesh | Istio | 1.21 | mTLS, traffic management, telemetry |
| CI/CD | GitHub Actions + ArgoCD | — | Git-triggered pipelines + GitOps deploy |
| Secrets | HashiCorp Vault | 1.16 | Dynamic secrets, PKI, audit trail |
| Observability | Datadog | — | Metrics, traces, logs, dashboards |
