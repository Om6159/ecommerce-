# 1. Overview of the Architecture

## 1.1 Architectural Vision
The proposed platform is a **cloud-native, event-driven microservices architecture** tailored for high-traffic e-commerce workloads. Rather than a monolithic application where a traffic spike in product browsing or flash sales could degrade checkout or authentication, the target design decomposes core business capabilities into **six independently deployable Python (FastAPI) microservices**.

> **Implementation boundary:** The diagrams and controls in this document describe the target design. The included FastAPI applications and Docker Compose setup are learning scaffolds; they return sample responses and do not yet implement database persistence, Kafka messaging, JWT verification, external integrations, or Kubernetes deployment. See the [README](../README.md) for the current scaffold limitations.

![High-Level System Architecture](diagrams/system_architecture.png)

## 1.2 Request Lifecycle & Edge Layer
1. **CDN (Cloudflare / CloudFront)**: Caches static frontend bundles, product images, and eligible public catalog responses at edge locations globally. Cache hit rate is a measured outcome, not a design assumption; validate it with representative traffic and load tests.
2. **Load Balancer (AWS ALB / NGINX Plus)**: Distributes incoming HTTPS traffic across multiple stateless API Gateway instances with health checks and TLS termination.
3. **API Gateway (NGINX / Kong)**: In the target design, this is the single entry point for all client applications (Web, iOS, Android). It handles:
   - Request routing (`/api/v1/users`, `/api/v1/products`, `/api/v1/cart`, `/api/v1/orders`, `/api/v1/payments`)
   - JWT signature verification and rate limiting (illustrative per-route limits tuned through load testing)
   - Request/response logging and correlation ID injection (`X-Request-ID`)

The local NGINX configuration is intentionally smaller: it routes paths and applies per-IP rate limits. TLS termination and JWT verification require additional gateway configuration or a gateway product/plugin and are not enabled in the local scaffold.

## 1.3 Scalability & High-Availability Patterns
- **Stateless Services & Horizontal Pod Autoscaling (HPA)**: Every FastAPI service is stateless; session/cart state lives in **Redis**, allowing Kubernetes to scale replicas dynamically based on CPU, memory, or request latency.
- **Database-per-Service Isolation**: Each microservice owns its private data store (PostgreSQL for ACID-compliant user/order/payment records, MongoDB for flexible product schemas, Redis for sub-millisecond cart operations). No service directly queries another service's database.
- **Asynchronous Event-Driven Decoupling**: Long-running or cross-service workflows (e.g., order confirmation → payment → email notification → inventory deduction) communicate asynchronously via **Apache Kafka**, preventing cascading failures and smoothing traffic spikes during flash sales.
- **Caching & Read Replicas**: Hot product catalog queries are served from Redis (`Cache-Aside` pattern), while PostgreSQL read replicas handle analytics and order history reads.
- **Reliability & consistency**: Use bounded timeouts, retries with backoff, circuit breakers, and idempotent event consumers. For order/payment state changes, use a transactional outbox (or equivalent reliable publish pattern), event versioning, and reconciliation so a database commit cannot silently lose its corresponding event.

## Deployment and Scope

The target production deployment places stateless service replicas behind a load balancer and gateway, with managed databases, Redis, and a replicated Kafka cluster. Kubernetes HPA, service-mesh mTLS, CDN/WAF, and managed secrets are proposed production components; they are not provisioned by this repository. The included Compose file is for local demonstration and does not provide production high availability.
