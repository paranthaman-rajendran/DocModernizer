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
title: Payment Processing Flow
version: '1.0'
---

Payment processing is handled by the payment-adapter service, which abstracts multiple payment gateway providers behind a unified interface. The flow below covers the full authorisation path including 3D Secure (3DS) challenge handling and the success/failure branching logic.


![diagram](./images/img-003.png)

*Figure 3 – Payment processing decision flow with 3DS branch*


## 3D Secure Handling
3DS is triggered based on the card's issuing bank requirement and the risk score returned by the gateway. When 3DS is required, the customer is redirected to their bank's authentication page. The result is passed back to the payment-adapter before the authorisation attempt proceeds.
## Retry Policy
- Payment authorisation is attempted once only (no automatic retry).
- Retries are manual — initiated by the customer re-entering payment details.
- All attempts (success and failure) are recorded in payment_attempts table.
- Idempotency keys prevent duplicate charges on network-level retries.
## Supported Gateways
The payment-adapter currently supports: Stripe (primary), Adyen (EU/APAC), PayPal (wallet), and Braintree (legacy). Gateway selection is configurable per region and per payment method type.
