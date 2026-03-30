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
title: Deployment Topology
version: '1.0'
---

All OMS services are deployed to Amazon EKS (Elastic Kubernetes Service). The cluster is divided into namespaces by concern. The oms namespace hosts all domain services. The platform namespace hosts shared infrastructure components including the API Gateway, Redis cluster, monitoring stack, and Vault agent injector.


![diagram](./images/img-005.png)

*Figure 5 – Kubernetes pod topology for production US-East region*


## Horizontal Pod Autoscaling
The order-service, payment-adapter, and fulfilment-service are configured with Horizontal Pod Autoscalers (HPA). Scaling is triggered when average CPU utilisation across the pod group exceeds 60% over a 90-second window. Minimum replicas are set to 3 to ensure availability during single-node failures.
## Resource Limits
All pods have explicit resource requests and limits defined in their Helm charts. Memory limits prevent OOMKill cascades. CPU limits are intentionally not set on the order-service to allow burst capacity during peak traffic.
## Multi-Region Deployment
The same Helm charts are deployed to four regions: US-East, EU-West, AP-Southeast, and CA-Central. Region-specific values (endpoint URLs, database hostnames, secret paths) are stored in region-scoped Vault paths and injected at pod startup by the Vault Agent Injector sidecar.
