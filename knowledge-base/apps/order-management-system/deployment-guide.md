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
title: Deployment Guide
version: '1.0'
---

## Prerequisites
- kubectl configured with cluster credentials (run: aws eks update-kubeconfig --name oms-prod)
- Helm 3.14+ installed
- ArgoCD CLI installed and authenticated
- AWS CLI configured with deployment IAM role
- Access to GitHub repository: example-org/oms-platform
- Vault CLI installed and authenticated for secret verification
## Deployment Pipeline

| Stage | Trigger | Actions | Gate |
| --- | --- | --- | --- |
| Build | Push to feature branch | Compile, unit tests, SAST scan, Docker build | All tests green |
| Integration | Pull request opened | Integration tests, API contract tests, DAST scan | 100% pass rate |
| Staging deploy | Merge to main | ArgoCD sync to staging cluster | Automated smoke tests |
| Performance test | Post staging deploy | k6 load test (10 min, 500 VUs) | P99 < 200 ms, error < 0.1% |
| Production deploy | Manual approval in ArgoCD | Rolling update with health checks | All replicas healthy |
| Post-deploy verify | Automatic | Synthetic transactions, dashboard check | Error rate baseline |


## Rollback Procedure
In the event of a failed production deployment, follow these steps in order:
- Identify the issue — check Datadog dashboards, error rate alerts, and pod logs.
- If error rate exceeds 1% or P99 latency exceeds 500 ms, initiate rollback immediately.
- Execute: argocd app rollback oms-order-service --revision <previous-revision>
- Confirm rollback: kubectl rollout status deployment/order-service -n oms
- Verify synthetic transactions are passing in the post-deploy monitor.
- File a post-incident report within 24 hours using the PIR template.
## Health Check Endpoints

| Endpoint | Purpose | Expected Response |
| --- | --- | --- |
| /actuator/health/liveness | Kubernetes liveness probe | 200 OK {"status":"UP"} |
| /actuator/health/readiness | Kubernetes readiness probe | 200 OK {"status":"UP"} (includes DB + Kafka checks) |
| /actuator/info | Build and version info | 200 OK with version, git SHA, build time |
| /actuator/prometheus | Prometheus metrics scrape | 200 OK with metric exposition |
