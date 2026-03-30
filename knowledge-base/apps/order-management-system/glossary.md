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
title: Glossary
version: '1.0'
---

| Term | Definition |
| --- | --- |
| ADR | Architecture Decision Record — a short document capturing a significant architectural decision, its context, and consequences. |
| BCP 47 | IETF language tag standard used for locale codes (e.g. en-US, de-DE). |
| Bounded Context | A DDD pattern where a domain model and its language are valid within a specific boundary. |
| Circuit Breaker | A resilience pattern that stops calls to a failing downstream service to allow recovery. |
| CloudEvents | A CNCF specification for describing event data in a common format. |
| DDD | Domain-Driven Design — a software design approach that models software to match business domains. |
| DLQ | Dead Letter Queue — a Kafka topic to which messages that cannot be processed are moved. |
| DSAT | Dynamic Application Security Testing — automated security scanning of running applications. |
| EKS | Elastic Kubernetes Service — managed Kubernetes on AWS. |
| HMAC | Hash-Based Message Authentication Code — used to verify webhook payload integrity. |
| HPA | Horizontal Pod Autoscaler — Kubernetes controller that scales pods based on metrics. |
| Idempotency Key | A unique identifier sent with a request to allow safe retries without duplicate effects. |
| ISO 4217 | International standard for currency codes (e.g. USD, EUR, GBP). |
| mTLS | Mutual TLS — both client and server authenticate each other using certificates. |
| OMS | Order Management System — this system. |
| Optimistic Locking | A concurrency control pattern using a version field to detect conflicting updates. |
| PAN | Primary Account Number — the full payment card number. Never stored by OMS. |
| PCI-DSS | Payment Card Industry Data Security Standard — compliance framework for card data. |
| PIR | Post-Incident Report — a blameless document analysing the cause and remediation of an incident. |
| PKCE | Proof Key for Code Exchange — OAuth 2.0 extension preventing authorisation code interception. |
| RMA | Return Merchandise Authorisation — the process of approving and tracking a customer return. |
| SAST | Static Application Security Testing — analysis of source code for vulnerabilities. |
| SKU | Stock-Keeping Unit — a unique identifier for a product variant. |
| SLO | Service Level Objective — a measurable target for service reliability or performance. |
| SOX | Sarbanes-Oxley Act — US legislation requiring accurate financial records and audit trails. |
| TPS | Transactions Per Second — a measure of system throughput. |
| VPC | Virtual Private Cloud — an isolated network environment within AWS. |
| WAF | Web Application Firewall — a security layer that filters and monitors HTTP traffic. |
| WMS | Warehouse Management System — manages physical stock and fulfilment operations. |
