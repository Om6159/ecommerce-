# Scalable E-Commerce Platform — Microservices Architecture

A documented **target microservices architecture** for a high-traffic e-commerce platform, with a small local reference scaffold using **Python (FastAPI)**, **PostgreSQL**, **MongoDB**, **Redis**, **Apache Kafka**, **NGINX**, and **Docker Compose**.

> **Scope:** This is an architecture-design internship deliverable, not a production-ready commerce system. The service endpoints are illustrative scaffolds: they return sample responses and do not yet persist business data, publish/consume Kafka events, authenticate requests, or charge payments. The production controls described in the design are recommendations, not implemented guarantees.

> **Deliverables included in this repository:**
> - **Week 1 Architecture Documentation** ([docs/](docs/)) & **Diagrams** ([docs/diagrams/](docs/diagrams/))
> - **Week 1 Architecture Report (`.docx`)** ([report/Scalable_Ecommerce_Architecture_Report.docx](report/Scalable_Ecommerce_Architecture_Report.docx))
> - **Week 2 Implementation Project Plan** ([docs/project-plan.md](docs/project-plan.md)) & **Report (`.docx`)** ([report/Week2_Ecommerce_Project_Plan.docx](report/Week2_Ecommerce_Project_Plan.docx))
> - **FastAPI Microservices Scaffolds & Docker Compose** ([services/](services/), [docker-compose.yml](docker-compose.yml))

---

## High-Level Architecture

The proposed platform separates concerns into **6 independent domain microservices** behind an **NGINX API Gateway** and CDN/Load Balancer layer:

| Service | Responsibility | Database / Store | Communication |
| :--- | :--- | :--- | :--- |
| **User & Auth Service** | Registration, login, JWT/OAuth2, RBAC, profile management | PostgreSQL | Sync (REST) |
| **Product Catalog Service** | Product listings, categories, inventory, search/filtering | MongoDB + Redis Cache | Sync (REST) + Async (Kafka) |
| **Cart Service** | Add/remove/update cart items, TTL-based session persistence | Redis | Sync (REST) |
| **Order Service** | Order lifecycle, Saga orchestration, order history | PostgreSQL | Sync (REST) + Async (Kafka) |
| **Payment Service** | Tokenized payment processing (Stripe/Razorpay), idempotency, PCI-DSS | PostgreSQL | Sync (REST) + Async (Kafka) |
| **Notification Service** | Async email/SMS/push notifications on order & payment events | PostgreSQL (audit log) | Async (Kafka Consumer) |

---

## Repository Structure

```text
.
├── README.md
├── .gitignore
├── docker-compose.yml              # Local multi-container orchestration
├── api-gateway/
│   └── nginx.conf                  # Reverse proxy, rate limiting & routing
├── docs/
│   ├── architecture-overview.md    # Section 1: High-level architecture & scaling
│   ├── microservices-catalog.md    # Section 2: Detailed microservice breakdown
│   ├── data-flow-diagrams.md       # Section 3: DFDs & sequence flows
│   ├── tech-stack-justification.md # Section 4: Technology choices & trade-offs
│   ├── security-measures.md        # Section 5: Security & compliance controls
│   └── diagrams/                   # Rendered PNG architecture & DFD diagrams
├── services/
│   ├── user-service/               # FastAPI User & Auth Service
│   ├── product-service/            # FastAPI Product Catalog Service
│   ├── cart-service/               # FastAPI Cart Service
│   ├── order-service/              # FastAPI Order Service
│   ├── payment-service/            # FastAPI Payment Service
│   └── notification-service/       # FastAPI Notification Consumer
└── report/
    └── Scalable_Ecommerce_Architecture_Report.docx
```

---

## Local Reference Scaffold

The Compose file starts the API containers and local backing services for demonstration. It does not configure Kubernetes, TLS, a CDN/WAF, JWT verification, or production secrets. Database access, Kafka event flows, and external payment/email integrations are not wired into the sample endpoints.

```bash
# Start the local reference scaffold
docker compose up --build

# In a second terminal, check the API Gateway health
curl http://localhost:8080/health
```

Stop the containers with `Ctrl+C` (or `docker compose down`). The sample database credentials in Compose are for local learning only; replace them and use a secrets manager before any shared or deployed environment.

### API Gateway Routes
- `POST /api/v1/users/register`, `POST /api/v1/users/login` → `user-service:8001`
- `GET /api/v1/products`, `GET /api/v1/products/{id}` → `product-service:8002`
- `GET /api/v1/cart/{user_id}`, `POST /api/v1/cart/{user_id}/items` → `cart-service:8003`
- `POST /api/v1/orders`, `GET /api/v1/orders/{order_id}` → `order-service:8004`
- `POST /api/v1/payments/charge` → `payment-service:8005`
- `GET /api/v1/notifications/health` → `notification-service:8006`

The NGINX configuration currently provides path routing and per-IP rate limits only; it does not verify JWTs or terminate HTTPS. Treat the route list as a scaffold contract, not evidence that the full business workflows are implemented.

## Submission Checklist

1. Push the completed project to your GitHub repository and submit its repository URL.
2. Upload [the Word report](report/Scalable_Ecommerce_Architecture_Report.docx) as the requested report file.
3. Keep the report and the Markdown source documents in `docs/` together so the design can be reviewed and maintained.
