# Week 2: Detailed Implementation Project Plan

This project plan outlines the execution roadmap, task breakdown, resource allocation, timeline, and risk management strategy for implementing the **Scalable E-Commerce Microservices Platform** (Python/FastAPI) designed in Week 1.

![Implementation Roadmap & Milestones](diagrams/project_timeline_gantt.png)

---

## 1. Project Overview
- **Goal**: Build, test, and deploy a production-ready, high-traffic e-commerce backend using **6 Python/FastAPI microservices**, **NGINX API Gateway**, **PostgreSQL**, **MongoDB**, **Redis**, **Apache Kafka**, and **Kubernetes**.
- **Methodology**: Agile Scrum with **6 two-week sprints (12 weeks total)**.
- **In-Scope (Phase 1)**:
  - User registration, login, RS256 JWT auth, and RBAC (`user-service`)
  - Product catalog, search/filtering, and Redis Cache-Aside (`product-service`)
  - High-concurrency Redis shopping cart (`cart-service`)
  - Checkout Saga orchestration (`order-service`)
  - Tokenized payment processing with Stripe/Razorpay & idempotency (`payment-service`)
  - Async email/SMS notifications via Kafka (`notification-service`)
  - CI/CD pipelines, Kubernetes HPA, Prometheus/Grafana monitoring, and security hardening.
- **Out-of-Scope (Deferred to Phase 2)**: AI product recommendations, multi-currency tax engine, loyalty/rewards wallet, and seller analytics portal.

---

## 2. Detailed Task Breakdown (Work Breakdown Structure)

### Phase 1: Foundation & Infrastructure (Weeks 1–2 / Sprint 1)
- **T1.1**: Initialize monorepo, branching strategy (`main`, `develop`, feature branches), pre-commit hooks (`ruff`, `black`, `mypy`).
- **T1.2**: Configure GitHub Actions CI/CD (lint, unit tests, Docker image build & push, staging deploy).
- **T1.3**: Provision Kubernetes cluster (EKS/GKE), namespaces, Ingress, and NGINX API Gateway with rate limiting.
- **T1.4**: Provision managed PostgreSQL (3 logical DBs), MongoDB, Redis cluster, and Apache Kafka with topics (`user.registered`, `order.created`, `order.confirmed`, `payment.succeeded`, `payment.failed`).

### Phase 2: Core Microservices (Weeks 3–5 / Sprints 2–3)
- **T2.1 (`user-service`)**: Implement `/register`, `/login`, `/profile`, Argon2id password hashing, RS256 JWT + JWKS endpoint, and refresh token rotation.
- **T2.2 (`product-service`)**: Implement MongoDB schemas, paginated `/products` & `/{id}` endpoints, Redis Cache-Aside (300s TTL), and cache invalidation.
- **T2.3 (`cart-service`)**: Implement Redis Hash cart storage (`cart:{user_id}`), 7-day sliding TTL, and guest-to-user cart merge on login.

### Phase 3: Transactional & Event-Driven Services (Weeks 5–8 / Sprints 3–4)
- **T3.1 (`order-service`)**: Implement Checkout Saga (`PENDING` → `CONFIRMED`/`CANCELLED`), line-item price snapshots, and Kafka producers/consumers.
- **T3.2 (`payment-service`)**: Integrate Stripe/Razorpay tokenized `/charge`, enforce `Idempotency-Key`, verify HMAC-SHA256 webhooks, and record immutable PostgreSQL ledger.
- **T3.3 (`notification-service`)**: Build async Kafka consumer with Dead-Letter Queue (DLQ) and SendGrid/AWS SES templates.

### Phase 4: Testing, Security & Hardening (Weeks 9–10 / Sprint 5)
- **T4.1**: Integration & contract testing across services (pytest + Testcontainers + Pact).
- **T4.2**: Load & stress testing with Locust/k6 targeting **5,000+ RPS** catalog reads and **500+ RPS** checkout.
- **T4.3**: Security audit: OWASP API Top 10 scan, TLS 1.3 / mTLS verification, Vault secrets rotation, and PCI-DSS scope review.

### Phase 5: Production Rollout & Monitoring (Weeks 11–12 / Sprint 6)
- **T5.1**: Deploy Prometheus, Grafana dashboards (RED metrics, Kafka consumer lag), and OpenTelemetry distributed tracing.
- **T5.2**: Blue/green or canary production rollout (10% → 50% → 100% traffic) with automated rollback alerts.
- **T5.3**: Runbook finalization, on-call handover, and post-launch hypercare.

---

## 3. Resource Allocation Plan (6-Person Cross-Functional Team)

| Role | Count | Allocation | Key Responsibilities |
| :--- | :---: | :---: | :--- |
| **Tech Lead / Architect** | 1 | 100% | Architecture governance, Saga design, code reviews, security sign-off |
| **Backend Engineers (Python/FastAPI)** | 2 | 100% | Implement all 6 FastAPI microservices, Kafka consumers, unit/integration tests |
| **DevOps / SRE Engineer** | 1 | 100% | Kubernetes, Terraform, NGINX Gateway, CI/CD, Prometheus/Grafana, Vault |
| **QA & Security Engineer** | 1 | 100% | Test automation, k6/Locust load tests, OWASP/API security testing |
| **Product / Project Manager** | 1 | 50% | Sprint planning, backlog prioritization, stakeholder updates, risk tracking |

---

## 4. Project Timeline & Milestones (12 Weeks)

| Milestone | Target Week | Exit Criteria |
| :--- | :---: | :--- |
| **M1: Infrastructure & Gateway Ready** | Week 2 | CI/CD pipeline green; K8s staging cluster, DBs, Redis, Kafka, and NGINX Gateway operational |
| **M2: Core Services Complete** | Week 5 | `user-service`, `product-service`, and `cart-service` passing unit + integration tests in staging |
| **M3: End-to-End Checkout Complete** | Week 8 | Full Saga working from cart → order → Stripe/Razorpay sandbox → Kafka → email notification |
| **M4: QA & Security Sign-Off** | Week 10 | >=85% test coverage, p95 latency < 150ms under 5,000 RPS load test, zero critical vulnerabilities |
| **M5: Production Go-Live** | Week 12 | 100% production traffic on canary-verified release; Grafana alerts & runbooks active |

---

## 5. Risk Management Plan

| Risk | Likelihood | Impact | Mitigation Strategy |
| :--- | :---: | :---: | :--- |
| **Duplicate payment charges on network retries** | Medium | Critical | Enforce mandatory `Idempotency-Key` headers in `payment-service` backed by PostgreSQL unique constraints. |
| **Kafka consumer lag during flash sales** | High | High | Partition hot topics (`order.confirmed`), enable Kubernetes HPA on consumer pods, and isolate DLQ for poison pills. |
| **Stale product/inventory cache in Redis** | Medium | High | Use short TTL (300s) + explicit cache invalidation on `product.updated` events and atomic stock checks at checkout. |
| **Distributed Saga partial failure** | Medium | High | Implement compensating transactions (e.g., `payment.failed` triggers `order.cancelled` and inventory release) with outbox pattern. |
| **Secrets or JWT key leakage** | Low | Critical | Store all secrets in HashiCorp Vault / AWS Secrets Manager, rotate RS256 keys quarterly, and scan commits with `gitleaks`. |
| **Timeline slippage on payment/PSP integration** | Medium | Medium | Start PSP sandbox integration early in Sprint 3 using mockable adapter interfaces so `order-service` is never blocked. |
