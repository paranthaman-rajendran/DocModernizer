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
title: Overview
version: '1.0'
---

# Overview


## Order Management System — Legacy Configuration Workbook

This workbook contains the legacy functional specification and configuration for the Order Management System (OMS). Each sheet covers a distinct domain. Use xlsx_to_kb.py to convert all sheets into Markdown files for the knowledge base.


## Sheet Directory


| Sheet | Domain | Owner | Status | Last Updated | Notes |
| --- | --- | --- | --- | --- | --- |
| Overview | General | Platform Team | Current | 2026-03-30 | This sheet |
| API Endpoints | Integration | Backend Team | Current | 2026-03-28 | REST endpoints |
| Data Dictionary | Data | Data Team | Current | 2026-03-25 | Field definitions |
| Business Rules | Logic | Product Team | Review | 2026-03-20 | Needs sign-off |
| Configuration | Infra | DevOps Team | Current | 2026-03-29 | Env vars & flags |
| Error Codes | Support | Backend Team | Current | 2026-03-15 | Error catalogue |
| Change Log | Governance | Platform Team | Current | 2026-03-30 | Version history |


## System Summary


| Property | Value |  |  |  |  |
| --- | --- | --- | --- | --- | --- |
| System Name | Order Management System (OMS) |  |  |  |  |
| Version | 4.2.1 |  |  |  |  |
| Primary Language | Java 21 / Spring Boot 3 |  |  |  |  |
| Database | PostgreSQL 16 |  |  |  |  |
| Message Broker | Apache Kafka 3.7 |  |  |  |  |
| Deployment Target | Kubernetes (AWS EKS) |  |  |  |  |
| SLA | 99.9% uptime, p99 latency < 200 ms |  |  |  |  |
