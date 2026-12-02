# Scalable E-Commerce Platform — Microservices Architecture

A comprehensive, production-oriented **microservices software architecture** for a high-traffic e-commerce platform built with **Python (FastAPI)**, **PostgreSQL**, **MongoDB**, **Redis**, **Apache Kafka**, **NGINX API Gateway**, and **Docker/Kubernetes**.

> **Deliverables included in this repository:**
> - **Architecture Documentation** ([docs/](docs/)) covering all 5 required sections
> - **Architecture & Data Flow Diagrams** ([docs/diagrams/](docs/diagrams/))
> - **FastAPI Microservices Scaffolds & Docker Compose** ([services/](services/), [docker-compose.yml](docker-compose.yml))
> - **Formal Word Report (`.docx`)** ([report/Scalable_Ecommerce_Architecture_Report.docx](report/Scalable_Ecommerce_Architecture_Report.docx))

---

## High-Level Architecture

The platform separates concerns into **6 independent domain microservices** behind an **NGINX API Gateway** and CDN/Load Balancer layer:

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

## Quick Start (Local Development)

```bash
# Start all microservices, databases, Redis, and Kafka
docker compose up --build -d

# Check API Gateway health
curl http://localhost:8080/health
```

### API Gateway Routes
- `POST /api/v1/users/register`, `POST /api/v1/users/login` → `user-service:8001`
- `GET /api/v1/products`, `GET /api/v1/products/{id}` → `product-service:8002`
- `GET /api/v1/cart/{user_id}`, `POST /api/v1/cart/{user_id}/items` → `cart-service:8003`
- `POST /api/v1/orders`, `GET /api/v1/orders/{order_id}` → `order-service:8004`
- `POST /api/v1/payments/charge` → `payment-service:8005`
- `GET /api/v1/notifications/health` → `notification-service:8006`
