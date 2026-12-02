# 2. Detailed Description of Each Microservice

The target design uses **Python 3.12** and **FastAPI** (ASGI via Uvicorn), with Docker containers and REST/JSON plus asynchronous **Apache Kafka** events. The repository currently contains endpoint scaffolds, not complete implementations: database persistence, Kafka producers/consumers, JWT authorization, and payment-provider calls remain future work.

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
- **Communication**: Synchronous REST via API Gateway; the production design publishes `user.registered` through a reliable event publisher. A public JWKS endpoint supports token validation in a configured gateway or downstream service.

---

## 2.2 Product Catalog Service (`product-service`)
- **Port**: `8002`
- **Primary Responsibilities**:
  - Managing product listings, categories, pricing, variants (size/color), and inventory availability.
  - High-throughput search, pagination, and filtering.
- **Database & Cache**: **MongoDB** (`products_db`) for schema-flexible product attributes + **Redis** (`Cache-Aside`, 5-minute TTL) for hot product pages.
- **Key Endpoints**:
  - `GET /` — Paginated product listing with category and keyword filters.
  - `GET /{product_id}` — Detailed product view.
  - `POST /` — Admin endpoint to create/update products.
- **Communication**: Sync REST for reads/writes; consumes inventory-reservation or order events to update stock. In production, reserve stock atomically and release it when checkout fails; do not rely on an uncoordinated decrement after payment.

---

## 2.3 Cart Service (`cart-service`)
- **Port**: `8003`
- **Primary Responsibilities**:
  - Managing active shopping carts (add item, update quantity, remove item, clear cart).
  - Supporting both guest carts (via session ID) and authenticated user carts.
- **Database**: **Redis** (in-memory hash structures `cart:{user_id}` with a 7-day sliding TTL) for sub-millisecond read/write performance under heavy concurrent traffic.
- **Key Endpoints**:
  - `GET /me` — Retrieve the authenticated user's current cart and subtotal.
  - `POST /me/items` — Add or increment an item quantity.
  - `DELETE /me` — Clear the authenticated user's cart after checkout.
- **Communication**: Sync REST; clears the cart after a confirmed order event. Resolve cart ownership from the verified token subject rather than trusting a client-supplied user ID.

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
- **Communication**: Sync REST for order creation/lookup and payment initiation; consumes payment outcome events and publishes order lifecycle events. Use idempotent handlers and a transactional outbox so retries and broker outages do not corrupt order state.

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
- **Communication**: Sync REST for checkout initiation + authenticated webhook ingestion; emits `payment.succeeded` / `payment.failed` events to Kafka. Require an idempotency key and validate amount, currency, and order ownership against trusted server-side records.

---

## 2.6 Notification Service (`notification-service`)
- **Port**: `8006`
- **Primary Responsibilities**:
  - Dispatching transactional emails (order confirmation, payment receipt, shipping updates) and SMS alerts via SendGrid/AWS SES/Twilio.
  - Retry handling with Dead-Letter Queues (DLQ) if an external email/SMS provider is temporarily unavailable.
- **Database**: **PostgreSQL** (lightweight delivery audit log).
- **Communication**: Purely **asynchronous Kafka consumer** subscribing to `user.registered`, `order.confirmed`, and `payment.failed` topics (plus `/health` REST endpoint for Kubernetes liveness probes).

## Cross-Service Design Rules

- Each service is the sole writer for its own data; other services use APIs or versioned events rather than reading its database directly.
- Treat Kafka delivery as at-least-once: consumers must be idempotent, messages need stable event IDs, and poison messages need bounded retries and a dead-letter path.
- Do not accept client-supplied prices as authoritative at checkout. The order service should retrieve/validate current product prices and inventory, then store a price snapshot.
- Protect user-scoped endpoints by deriving the user identity from a verified access token. The current scaffold's `{user_id}` paths are demonstration routes and do not enforce ownership.
