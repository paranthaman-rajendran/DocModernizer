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
title: Appendix C — Change Log
version: '1.0'
---

| Version | Date | Author | Summary of Changes |
| --- | --- | --- | --- |
| 4.2 | 2026-03-29 | Platform Team | Added multi-currency support; updated Kafka schema versions; new ADR-004 |
| 4.1 | 2025-12-15 | Platform Team | Split shipment support (feature flag); APAC region deployment; ADR-003 update |
| 4.0 | 2025-09-01 | Platform Team | Major rewrite: Spring Boot 3.2; Java 21; PostgreSQL 16; cursor pagination |
| 3.5 | 2025-05-20 | Commerce Team | Returns and refunds API; credit note support |
| 3.4 | 2025-02-10 | Commerce Team | Webhook management API; HMAC signature validation |
| 3.3 | 2024-11-01 | Commerce Team | Elasticsearch order search; reporting service integration |
| 3.2 | 2024-08-15 | Commerce Team | Tax service integration; tax_snapshots table |
| 3.1 | 2024-05-30 | Commerce Team | Payment retry logic; payment_attempts history |
| 3.0 | 2024-02-01 | Platform Team | Microservices split from monolith; Kafka event bus introduced |
| 2.x | 2022–2023 | Legacy Team | Monolithic Rails application (archived) |
