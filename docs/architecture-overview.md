# 1. Overview of the Architecture

## 1.1 Architectural Vision
The platform is designed as a **cloud-native, event-driven microservices architecture** tailored for high-traffic e-commerce workloads. Rather than a monolithic application where a traffic spike in product browsing or flash sales could degrade checkout or authentication, the system decomposes core business capabilities into **six independently deployable Python (FastAPI) microservices**.

![High-Level System Architecture](diagrams/system_architecture.png)

## 1.2 Request Lifecycle & Edge Layer
1. **CDN (Cloudflare / CloudFront)**: Caches static frontend bundles, product images, and frequently accessed public catalog responses at edge locations globally, absorbing 60–70% of read traffic before it hits origin servers.
2. **Load Balancer (AWS ALB / NGINX Plus)**: Distributes incoming HTTPS traffic across multiple stateless API Gateway instances with health checks and TLS termination.
3. **API Gateway (NGINX / Kong)**: Acts as the single entry point for all client applications (Web, iOS, Android). It handles:
   - Request routing (`/api/v1/users`, `/api/v1/products`, `/api/v1/cart`, `/api/v1/orders`, `/api/v1/payments`)
   - JWT signature verification and rate limiting (`50 req/s` per IP with burst controls)
   - Request/response logging and correlation ID injection (`X-Request-ID`)

## 1.3 Scalability & High-Availability Patterns
- **Stateless Services & Horizontal Pod Autoscaling (HPA)**: Every FastAPI service is stateless; session/cart state lives in **Redis**, allowing Kubernetes to scale replicas dynamically based on CPU, memory, or request latency.
- **Database-per-Service Isolation**: Each microservice owns its private data store (PostgreSQL for ACID-compliant user/order/payment records, MongoDB for flexible product schemas, Redis for sub-millisecond cart operations). No service directly queries another service's database.
- **Asynchronous Event-Driven Decoupling**: Long-running or cross-service workflows (e.g., order confirmation → payment → email notification → inventory deduction) communicate asynchronously via **Apache Kafka**, preventing cascading failures and smoothing traffic spikes during flash sales.
- **Caching & Read Replicas**: Hot product catalog queries are served from Redis (`Cache-Aside` pattern), while PostgreSQL read replicas handle analytics and order history reads.
