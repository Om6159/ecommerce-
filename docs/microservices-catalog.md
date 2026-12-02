# 2. Detailed Description of Each Microservice

Each microservice is implemented in **Python 3.12** using **FastAPI** (ASGI via Uvicorn), containerized with **Docker**, and exposed internally over REST/JSON and asynchronously via **Apache Kafka**.

---

## 2.1 User & Authentication Service (`user-service`)
- **Port**: `8001`
- **Primary Responsibilities**:
  - User registration, email verification, and profile management.
  - Authentication via password verification (Argon2id/bcrypt) and issuance of short-lived **RS256 JWT** access tokens + refresh tokens.
  - Role-Based Access Control (`customer`, `admin`, `seller`).
- **Database**: **PostgreSQL** (`users_db`) — relational schema with strict uniqueness constraints on `email` and ACID guarantees.
- **Key Endpoints**:
  - `POST /register` — Create new user account.
  - `POST /login` — Authenticate and return JWT pair.
  - `GET /profile/{user_id}` — Fetch authenticated user profile.
- **Communication**: Synchronous REST via API Gateway; public JWKS endpoint cached by API Gateway for token validation.

---

## 2.2 Product Catalog Service (`product-service`)
- **Port**: `8002`
- **Primary Responsibilities**:
  - Managing product listings, categories, pricing, variants (size/color), and stock counts.
  - High-throughput search, pagination, and filtering.
- **Database & Cache**: **MongoDB** (`products_db`) for schema-flexible product attributes + **Redis** (`Cache-Aside`, 5-minute TTL) for hot product pages.
- **Key Endpoints**:
  - `GET /` — Paginated product listing with category and keyword filters.
  - `GET /{product_id}` — Detailed product view.
  - `POST /` — Admin endpoint to create/update products.
- **Communication**: Sync REST for reads; subscribes to `order.confirmed` Kafka topic to decrement inventory asynchronously.

---

## 2.3 Cart Service (`cart-service`)
- **Port**: `8003`
- **Primary Responsibilities**:
  - Managing active shopping carts (add item, update quantity, remove item, clear cart).
  - Supporting both guest carts (via session ID) and authenticated user carts.
- **Database**: **Redis** (in-memory hash structures `cart:{user_id}` with a 7-day sliding TTL) for sub-millisecond read/write performance under heavy concurrent traffic.
- **Key Endpoints**:
  - `GET /{user_id}` — Retrieve current cart items and subtotal.
  - `POST /{user_id}/items` — Add or increment item quantity.
  - `DELETE /{user_id}` — Clear cart after checkout.
- **Communication**: Sync REST; also listens to `order.created` events to clear the user's cart upon successful checkout.

---

## 2.4 Order Service (`order-service`)
- **Port**: `8004`
- **Primary Responsibilities**:
  - Orchestrating the **Checkout Saga** (creating `PENDING` orders, coordinating payment, transitioning to `CONFIRMED` or `CANCELLED`).
  - Maintaining immutable order history and line-item snapshots (price at time of purchase).
- **Database**: **PostgreSQL** (`orders_db`) — ensures transactional integrity for financial/order state transitions.
- **Key Endpoints**:
  - `POST /` — Create a new order from cart items.
  - `GET /{order_id}` — Retrieve order status and details.
- **Communication**: Sync REST for order creation/lookup; produces `order.created` and `order.confirmed` Kafka events; consumes `payment.succeeded` and `payment.failed`.

---

## 2.5 Payment Service (`payment-service`)
- **Port**: `8005`
- **Primary Responsibilities**:
  - Integrating with external Payment Service Providers (**Stripe / Razorpay**) using client-side tokenized payment methods.
  - Enforcing **idempotency keys** (`Idempotency-Key` header) to prevent double-charging on network retries.
  - Recording immutable payment audit logs and handling refunds/webhooks.
- **Database**: **PostgreSQL** (`payments_db`) — strict ACID ledger of payment attempts and statuses.
- **Key Endpoints**:
  - `POST /charge` — Execute tokenized charge with idempotency protection.
- **Communication**: Sync REST for checkout initiation + webhook ingestion; emits `payment.succeeded` / `payment.failed` events to Kafka.

---

## 2.6 Notification Service (`notification-service`)
- **Port**: `8006`
- **Primary Responsibilities**:
  - Dispatching transactional emails (order confirmation, payment receipt, shipping updates) and SMS alerts via SendGrid/AWS SES/Twilio.
  - Retry handling with Dead-Letter Queues (DLQ) if an external email/SMS provider is temporarily unavailable.
- **Database**: **PostgreSQL** (lightweight delivery audit log).
- **Communication**: Purely **asynchronous Kafka consumer** subscribing to `user.registered`, `order.confirmed`, and `payment.failed` topics (plus `/health` REST endpoint for Kubernetes liveness probes).
