# 3. Data Flow Diagrams (DFDs)

This document describes the **target** data flows across the four primary e-commerce workflows. These are design diagrams, not traces of the current demo code: the local service endpoints do not yet publish or consume Kafka events or persist the illustrated records.

---

## 3.1 User Registration & Authentication Flow
![User Registration Data Flow](diagrams/dfd_user_registration.png)

```mermaid
sequenceDiagram
    actor Client
    participant Gateway as API Gateway (NGINX)
    participant UserSvc as User Service (FastAPI)
    participant DB as PostgreSQL (users_db)
    participant Kafka as Apache Kafka
    participant Notif as Notification Service

    Client->>Gateway: POST /api/v1/users/register (email, password, name)
    Gateway->>UserSvc: Forward request (rate-limited)
    UserSvc->>UserSvc: Validate payload & hash password (Argon2)
    UserSvc->>DB: INSERT user record
    DB-->>UserSvc: User created (user_id)
    UserSvc-->>Kafka: Publish event: user.registered
    UserSvc-->>Gateway: 201 Created (user_id)
    Gateway-->>Client: 201 Created
    Kafka-->>Notif: Consume user.registered
    Notif->>Notif: Send welcome/verification email
```

---

## 3.2 Product Listing & Search Flow (Cache-Aside)
![Product Browsing Data Flow](diagrams/dfd_product_browsing.png)

```mermaid
sequenceDiagram
    actor Client
    participant CDN as CDN / Edge
    participant Gateway as API Gateway
    participant ProdSvc as Product Service (FastAPI)
    participant Redis as Redis Cache
    participant Mongo as MongoDB (products_db)

    Client->>CDN: GET /api/v1/products?category=electronics&page=1
    CDN->>Gateway: Cache miss -> forward to origin
    Gateway->>ProdSvc: Route to product-service
    ProdSvc->>Redis: GET cache key products:electronics:1
    alt Cache Hit
        Redis-->>ProdSvc: Return cached JSON
    else Cache Miss
        Redis-->>ProdSvc: Null
        ProdSvc->>Mongo: Query products collection
        Mongo-->>ProdSvc: Return documents
        ProdSvc->>Redis: SETEX key (TTL 300s)
    end
    ProdSvc-->>Gateway: 200 OK (product list)
    Gateway-->>Client: 200 OK
```

---

## 3.3 Cart Management Flow
![Cart Management Data Flow](diagrams/dfd_cart_management.png)

```mermaid
sequenceDiagram
    actor Client
    participant Gateway as API Gateway (JWT Check)
    participant CartSvc as Cart Service (FastAPI)
    participant Redis as Redis (Cart Store)

    Client->>Gateway: POST /api/v1/cart/me/items
    Gateway->>Gateway: Verify JWT signature
    Gateway->>CartSvc: Forward verified subject + (product_id, quantity)
    CartSvc->>Redis: HSET cart:{subject} product_id quantity
    CartSvc->>Redis: EXPIRE cart:{subject} 604800 (7 days)
    Redis-->>CartSvc: OK
    CartSvc-->>Gateway: 201 Created (updated cart)
    Gateway-->>Client: 201 Created
```

---

## 3.4 Checkout & Payment Processing Flow (Saga Pattern)
![Checkout and Payment Data Flow](diagrams/dfd_checkout_payment.png)

```mermaid
sequenceDiagram
    actor Client
    participant Gateway as API Gateway
    participant OrderSvc as Order Service
    participant OrderDB as PostgreSQL (orders_db)
    participant ProdSvc as Product/Inventory Service
    participant PaySvc as Payment Service
    participant PSP as Stripe / Razorpay
    participant Kafka as Apache Kafka
    participant CartSvc as Cart Service
    participant Notif as Notification Service

    Client->>Gateway: POST /api/v1/orders (cart reference, payment token)
    Gateway->>OrderSvc: Create Order
    OrderSvc->>OrderDB: INSERT order (status=PENDING, server-priced items)
    OrderSvc->>ProdSvc: Reserve stock (order_id, items)
    ProdSvc-->>OrderSvc: Reservation confirmed
    OrderSvc->>PaySvc: POST /charge (order_id, amount, Idempotency-Key)
    PaySvc->>PSP: Charge tokenized card
    PSP-->>PaySvc: Payment Succeeded
    PaySvc-->>Kafka: Publish payment.succeeded
    PaySvc-->>OrderSvc: 202 Accepted (payment pending/accepted)
    OrderSvc-->>Gateway: 202 Accepted (PENDING)
    Gateway-->>Client: 202 Accepted
    Kafka-->>OrderSvc: Consume payment.succeeded
    OrderSvc->>OrderDB: Update order (status=CONFIRMED)
    OrderSvc-->>Kafka: Publish order.confirmed (via outbox)
    Kafka-->>CartSvc: Consume order.confirmed -> Clear cart
    Kafka-->>Notif: Consume order.confirmed -> Send receipt email
```

The checkout workflow is asynchronous after payment initiation: return a pending order, then update its final status from the payment event. On payment failure or timeout, the order service runs compensating actions (release reserved stock and mark the order failed/cancelled). A transactional outbox, idempotency keys, and reconciliation jobs are required to handle retries and partial outages safely.
