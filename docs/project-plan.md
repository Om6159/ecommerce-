# Week 2 — E-Commerce Platform Project Plan

**Planning horizon:** 12 weeks (six two-week sprints)
**Planning team:** six people, with an estimated 5.5 FTE of delivery capacity
**Plan status:** initial estimate; reforecast at the end of Sprint 1

This plan turns the Week 1 e-commerce architecture into a staged implementation roadmap. It covers the six proposed Python/FastAPI services—user, product, cart, order, payment, and notification—plus their supporting data stores, API gateway, messaging, testing, and operational work.

> **Delivery boundary:** The repository currently contains demonstration scaffolds, not a production-ready commerce system. The 12-week goal is a tested MVP and a deployment-readiness decision, not an unconditional production launch. A production rollout requires separate approval of cloud environment, operating budget, security/compliance review, measured capacity, and operational ownership.

![12-week implementation roadmap](diagrams/project_timeline_gantt.png)

## 1. Project overview

### Objectives

- Implement and integrate the agreed MVP flows: account access, product browsing, cart management, order creation, sandbox payment, and customer notification.
- Establish repeatable local development, automated checks, and a shared test/staging path where infrastructure access and budget are approved.
- Verify critical business behavior—especially authorization, price snapshots, payment idempotency, and recovery from asynchronous failures—before considering production.
- Produce test evidence, deployment/runbook documentation, and a clear go/no-go recommendation by the end of Week 12.

### Scope

| Included in the 12-week MVP | Deferred or conditional |
|---|---|
| Six service APIs and their agreed core flows | AI recommendations, loyalty/rewards, seller analytics, and multi-currency tax |
| PostgreSQL, MongoDB, Redis, and Kafka integration needed by those flows | Production-scale managed infrastructure unless separately funded and approved |
| Payment-provider sandbox or mock adapter; tokenized provider integration where credentials are available | Handling or storing raw payment-card data |
| CI checks, automated tests, security baseline, and deployment/observability rehearsal | Public production traffic, formal PCI certification, and a guaranteed RPS/SLA |
| MVP documentation, support handover, and readiness assessment | Mobile/web storefront implementation |

### Planning assumptions and constraints

- The Week 1 architecture, service boundaries, and local Docker Compose scaffold are available as starting points; their presence does not imply that business behavior is implemented.
- The team below is a planning assumption, not a confirmed staffing commitment. Cloud account access, provider credentials, operating budget, and product acceptance criteria must be confirmed in Sprint 1.
- Prefer local/test environments first. Create shared or cloud staging resources only after access, cost ownership, and teardown responsibility are agreed.
- Confirm workload and latency targets with stakeholders and the available test environment before load testing. Report measured throughput, p95 latency, error rate, and environment configuration; do not treat an unverified target as an SLA.
- Sprint estimates include integration, code review, and testing. If capacity or dependencies slip, reduce optional scope before removing payment correctness, security, or end-to-end verification.

### Definition of done

A feature is done when its API and data/event contracts are documented; implementation and relevant automated tests are reviewed and passing in CI; expected failure behavior is covered; logs contain no secrets or sensitive payment data; and the change is demonstrated in the agreed test environment. Release readiness additionally requires critical-flow acceptance, security findings triaged, deployment and rollback steps documented, and named operational ownership.

## 2. Detailed task breakdown

Owners are accountable leads; implementation and review remain collaborative. Dependencies identify the minimum work that must be available before a task can complete.

| WBS | Task and key work | Target | Lead | Dependencies / exit evidence |
|---|---|---:|---|---|
| 1.1 | Confirm MVP stories, acceptance criteria, API boundaries, data ownership, event schemas, and environment/cost assumptions. | W1 | PM + Tech Lead | None. Signed-off backlog, contracts, assumptions, and initial risk register. |
| 1.2 | Establish branch/PR rules, formatting and lint checks, unit-test workflow, container build, and CI status reporting. | W1–2 | Tech Lead + SRE | 1.1. A clean change passes the same automated checks developers can run locally. |
| 1.3 | Stabilize local developer setup: Compose services, configuration templates, health checks, and safe sample credentials. | W1–2 | SRE | 1.1. New team member can start the agreed local dependencies using documented steps. |
| 1.4 | Add shared service conventions: API versioning, request validation, structured logs/correlation IDs, migrations/config handling, and health endpoints. | W2 | Tech Lead + Backend | 1.1–1.3. Service templates and conventions reviewed; no credentials committed. |
| 2.1 | Implement user registration/login/profile, password hashing, authorization, token lifecycle, and negative-path tests. | W3–4 | Backend 1 | 1.4. Auth flows and access-control tests pass; secrets/keys are externally configured. |
| 2.2 | Implement product listing/detail and agreed search/filter/pagination; add MongoDB persistence and Redis cache behavior if included in MVP. | W3–4 | Backend 2 | 1.4. API, persistence, cache expiry/invalidation, and failure behavior demonstrated. |
| 2.3 | Implement cart read/update/remove and guest-to-user merge only if confirmed in 1.1; define expiry and concurrency behavior. | W5 | Backend 1 | 2.1, 1.4. Cart tests cover ownership, expiry, and merge/concurrent-update cases in scope. |
| 2.4 | Implement order creation/status, immutable line-item price snapshots, and checkout orchestration with explicit retry/compensation states. | W5–6 | Backend 1 + Tech Lead | 2.1–2.3 and agreed event contracts. Integration tests exercise success and partial-failure paths. |
| 2.5 | Add payment-provider interface and sandbox/mock flow, idempotency persistence, webhook verification, and safe transaction records. | W7–8 | Backend 2 | 2.4 and provider access. Repeated request/webhook tests do not create duplicate charges or state changes. |
| 2.6 | Implement Kafka notification consumer, retry policy, dead-letter handling, and provider sandbox/mock delivery. | W7–8 | Backend 2 | 1.1, 1.4, 2.4. Duplicate and poison events are handled and observable; delivery result is testable. |
| 3.1 | Build service-level, contract, and end-to-end tests for agreed user-to-checkout flows; add representative failure/retry cases. | W3–9 | QA + Backend | Contracts available incrementally from 1.1. CI test report and reproducible critical-flow evidence. |
| 3.2 | Review authentication/authorization, input validation, dependency/container configuration, secret handling, webhook verification, and payment-data scope. | W7–10 | QA/Security + Tech Lead | 2.1, 2.5. Findings are recorded with severity, owner, remediation or documented acceptance. |
| 3.3 | Deploy to an approved shared test/staging environment; configure basic metrics, logs, alerts, and trace/correlation propagation. | W9–10 | SRE | 1.2–1.4 and service integration. Deployment and health checks are repeatable; cost owner confirmed. |
| 3.4 | Run workload tests against agreed targets; diagnose bottlenecks and verify recovery, event lag, and rollback procedure. | W10–11 | QA + SRE + Backend | 3.1, 3.3. Results record load profile, environment, throughput, p95, errors, and follow-up actions. |
| 3.5 | Close release-critical defects, complete runbooks and support handover, demo acceptance flows, and issue readiness recommendation. | W12 | Tech Lead + PM | 3.2–3.4. Go/no-go checklist completed; unresolved risks and next-phase work are explicit. |

## 3. Resource allocation plan

The estimate is **5.5 FTE** (66 person-weeks across 12 weeks before leave and interruptions). This is a lean planning baseline, not a guarantee of throughput; one QA/Security engineer and two backend engineers are shared across multiple services. Re-estimate after Sprint 1 and protect integration/testing capacity.

| Role | People | Allocation | Main accountability |
|---|---:|---:|---|
| Tech Lead / Architect | 1 | 100% | Scope/technical decisions, service and event contracts, reviews, risk escalation, release recommendation |
| Backend Engineer | 2 | 100% each | Service APIs, persistence, messaging/payment adapters, unit and integration tests |
| DevOps / SRE Engineer | 1 | 100% | Local/shared environments, CI/container workflow, approved deployment, secrets/configuration, basic observability |
| QA / Security Engineer | 1 | 100% | Acceptance and contract tests, test evidence, security review coordination, workload testing |
| Product / Project Manager | 1 | 50% | Prioritization, sprint ceremonies, stakeholder decisions, access/budget follow-up, schedule and risk register |

### Tools and non-labor resources

- **Development:** GitHub repository/actions, Python/FastAPI toolchain, Docker Compose, pytest, and agreed API/contract-test tooling.
- **Data and messaging:** PostgreSQL, MongoDB, Redis, and Kafka; use local/test instances before approving paid managed services.
- **External dependencies:** payment and email/SMS sandbox accounts, test credentials, and provider documentation. Mock adapters are the fallback when access is delayed.
- **Deployment and operations:** container registry, approved test/staging cloud resources if funded, metrics/logging/trace tooling, and a named environment/cost owner.
- **Budget:** not estimated because provider, cloud region, traffic, retention, and service tiers are undecided. PM/SRE must record a cost estimate and approval before provisioning chargeable shared infrastructure.

## 4. Timeline and milestones

| Sprint / weeks | Focus and planned outcome | Milestone / acceptance gate |
|---|---|---|
| Sprint 1 — W1–2 | Scope/contracts, local development baseline, CI, service conventions, environment and cost decisions. | **M1 — Foundation agreed (W2):** backlog and contracts baselined; local setup and CI checks repeatable; access/budget blockers assigned. |
| Sprint 2 — W3–4 | User/auth and product catalog vertical slices, with tests and API documentation. | Auth/catalog flows demonstrated against test dependencies; defects and revised estimates reviewed. |
| Sprint 3 — W5–6 | Cart and order lifecycle; checkout state model and failure/compensation design. | **M2 — Core commerce flow (W6):** user, catalog, cart, and order integration works in test with documented state transitions. |
| Sprint 4 — W7–8 | Payment sandbox/mock, idempotency/webhooks, notification consumer, and failure-path integration. | **M3 — Checkout integration (W8):** repeatable cart-to-order-to-payment-result flow; notifications and retry/DLQ behavior demonstrated. |
| Sprint 5 — W9–10 | End-to-end/contract testing, security review, approved shared environment, basic observability. | **M4 — Test-environment readiness (W10):** critical acceptance suite passes; security findings have owners; deployment and health checks verified. |
| Sprint 6 — W11–12 | Workload/reliability testing, defect fixes, operational docs, demo, and release-readiness decision. | **M5 — MVP handover (W12):** evidence and runbooks complete; go/no-go recommendation made. Production deployment is a separate gated decision. |

**Cadence:** Two-week sprints, weekly risk/dependency review, sprint review/demo, and retrospective. Track progress using accepted vertical-slice outcomes and open blockers, not task completion percentages alone.

### Release gate

Production is not an automatic Week 12 milestone. Proceed only when the business owner accepts the MVP; a funded and secured environment exists; critical tests pass; no unresolved critical security issue remains; payment/data handling has the required review; measured capacity meets stakeholder-approved targets; backup/recovery, monitoring, rollback, and on-call ownership are verified. Otherwise, hand over the tested MVP to a non-production environment and schedule the remaining work.

## 5. Risk management plan

Review risks weekly and at each sprint boundary. Likelihood and impact are initial qualitative ratings, not measured probabilities.

| Risk | Likelihood / impact | Early warning | Mitigation and contingency | Owner |
|---|---|---|---|---|
| Six services and cross-service checkout exceed the 12-week capacity. | High / High | Sprint commitments repeatedly roll over; integration work is deferred. | Prioritize a thin vertical MVP; confirm scope in Sprint 1; reforecast each sprint. Defer optional features and move production readiness to a later phase rather than drop critical tests. | PM + Tech Lead |
| Cloud access, budget, or provider credentials are delayed. | Medium / High | No named account/cost owner or sandbox access by end of W1. | Track access as a dependency; use Compose and mock adapters. Do not provision paid resources without approval; revise staging/release scope if unresolved. | PM + SRE |
| Retries or duplicate webhooks cause repeated payment/state changes. | Medium / Critical | Duplicate requests/events create inconsistent order/payment records in tests. | Persist idempotency keys and provider references with uniqueness constraints; verify webhook signatures; test duplicate, timeout, and retry cases. Stop rollout and reconcile affected test transactions if invariants fail. | Backend 2 + Tech Lead |
| Kafka delivery is delayed, duplicated, or out of order; poison events block processing. | Medium / High | Consumer lag grows or retries repeatedly fail on the same message. | Make handlers idempotent; define retry limits, DLQ, event versioning, and lag alerts. Reprocess after repair with an auditable procedure; use synchronous/mock notification path only if approved for MVP. | Backend 2 + SRE |
| Product availability or price becomes stale between browse and checkout. | Medium / High | Cart/checkout uses outdated product values or concurrent updates oversell. | Treat displayed prices as indicative; snapshot and validate price/availability at order creation; define stock reservation/consistency behavior. Reject/reprice safely and inform the user when validation fails. | Backend 1 + Tech Lead |
| Credentials, tokens, or personal/payment data are exposed. | Low / Critical | Secrets appear in repository/logs or security review finds unsafe data retention. | Use managed secret injection, least privilege, redaction, dependency/container checks, and provider tokenization; never store raw card data. Remove exposure, rotate credentials, assess impact, and block release until addressed. | QA/Security + SRE |
| Performance targets are unsupported by the environment or workload model. | High / Medium | Tests use unrealistic data/concurrency or no agreed capacity baseline exists. | Agree representative workload and environment before testing; report measured results and limits. Tune only against evidence; revise target or infrastructure and obtain stakeholder approval before any SLA commitment. | QA + SRE |
| A critical dependency or security finding arrives late. | Medium / High | Unpatched high/critical issue or provider/API incompatibility near release gate. | Validate dependencies and provider contracts early; maintain a mockable adapter; triage findings with owners and due dates. Defer release or affected integration if no safe remediation exists. | Tech Lead + QA/Security |

## 6. Reporting and change control

- The PM maintains the backlog, milestone status, dependencies, and risk register; owners update blockers at least weekly.
- A scope or target change that affects timeline, data handling, provider choice, environment cost, or acceptance criteria is reviewed by the PM and Tech Lead and recorded before implementation.
- At each sprint review, demonstrate working flows and record accepted criteria, known limitations, and revised effort.
- The Week 12 handover includes test results, deployment instructions, architecture/configuration notes, risk disposition, known defects, and the production-readiness decision.
