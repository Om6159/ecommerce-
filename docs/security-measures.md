# 5. Security Measures

The target design uses a **defense-in-depth** strategy across the edge, application, data, and payment layers. The controls below are design requirements, not implemented features of the current scaffold. In particular, the local NGINX config does not validate JWTs or provide TLS, and the sample service handlers do not enforce authorization.

## 5.1 Authentication & Authorization
- **Asymmetric JWT (RS256)**: `user-service` signs short-lived access tokens (15 min) with a private key; a configured API Gateway and downstream services verify signatures using the public key. Validate issuer, audience, expiry, and key rotation as well as the signature.
- **Refresh Token Rotation**: Long-lived refresh tokens are stored as `HttpOnly`, `Secure`, `SameSite=Strict` cookies and rotated on every use to mitigate token theft.
- **Password Hashing**: Passwords are salted and hashed with **Argon2id** (or bcrypt) before storage—plaintext passwords are never logged or stored.
- **Role-Based Access Control (RBAC)**: Endpoints enforce role claims (`customer`, `seller`, `admin`) so only authorized roles can mutate product catalogs or view admin metrics.

## 5.2 Network & API Security
- **TLS 1.3 Everywhere**: All external traffic is encrypted in transit via HTTPS/TLS 1.3 at the Load Balancer/API Gateway. Internal service-to-service traffic in Kubernetes uses **mTLS** (via Istio/Linkerd service mesh).
- **Rate Limiting & DDoS Protection**: CDN/WAF blocks volumetric attacks and SQLi/XSS payloads at the edge; NGINX enforces per-IP rate limits (`50 req/s` with stricter `10 req/s` burst limits on `/api/v1/payments/` and `/api/v1/users/login`).
- **Strict Input Validation**: FastAPI + Pydantic v2 automatically validates types, lengths, email formats, and numeric bounds, rejecting malformed payloads with `422 Unprocessable Entity` before business logic runs.

## 5.3 Payment Security & PCI-DSS Compliance
- **Zero Cardholder Data Storage**: Raw credit/debit card numbers **never touch our servers**. The frontend uses Stripe Elements / Razorpay Checkout SDK to tokenize card details directly with the Payment Service Provider (PSP), sending only a single-use `payment_token` to `payment-service`.
- **Idempotency Keys**: Every `/charge` request requires an `Idempotency-Key` header to prevent duplicate charges during network retries.
- **Webhook Signature Verification**: Incoming PSP webhooks are verified using HMAC-SHA256 signatures before updating payment/order state.

## 5.4 Data & Infrastructure Security
- **Encryption at Rest**: PostgreSQL, MongoDB, and Redis volumes are encrypted at rest using AES-256 (cloud KMS-managed keys).
- **Secrets Management**: Database credentials, JWT private keys, and PSP API keys are injected at runtime from **HashiCorp Vault** or **AWS Secrets Manager**—never committed to Git.
- **Least-Privilege Isolation**: Each microservice runs as a non-root container user with network policies restricting database access strictly to its owning service. The current Dockerfiles and Compose network are development defaults and do not yet enforce these production controls.

## Security Acceptance Checks Before Production

- Authenticate and authorize every protected route; derive user identity from the verified token and reject cross-user access.
- Enforce server-side price, stock, amount, and currency validation; require idempotency for payment and order mutations.
- Store secrets outside source control, enable TLS at the edge and mTLS internally, and use non-default per-service database credentials.
- Verify PSP webhook signatures and timestamps; avoid logging access tokens, passwords, payment tokens, or sensitive personal data.
- Add dependency/image scanning, audit logging, backups and restore tests, and an incident-response process. PCI DSS scope must be confirmed with the payment provider and a qualified compliance assessor; tokenization alone is not a compliance certification.
