# 3. Data Flow Diagrams (DFDs)

This document details how data moves through the system across the four primary e-commerce workflows.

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

    Client->>Gateway: POST /api/v1/cart/{user_id}/items (Bearer JWT)
    Gateway->>Gateway: Verify JWT signature
    Gateway->>CartSvc: Forward (product_id, quantity)
    CartSvc->>Redis: HSET cart:{user_id} product_id quantity
    CartSvc->>Redis: EXPIRE cart:{user_id} 604800 (7 days)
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
    participant PaySvc as Payment Service
    participant PSP as Stripe / Razorpay
    participant Kafka as Apache Kafka
    participant CartSvc as Cart Service
    participant Notif as Notification Service

    Client->>Gateway: POST /api/v1/orders (items, payment_token)
    Gateway->>OrderSvc: Create Order
    OrderSvc->>OrderDB: INSERT order (status=PENDING)
    OrderSvc->>PaySvc: POST /charge (order_id, amount, Idempotency-Key)
    PaySvc->>PSP: Charge tokenized card
    PSP-->>PaySvc: Payment Succeeded
    PaySvc-->>Kafka: Publish payment.succeeded
    PaySvc-->>OrderSvc: 200 OK (SUCCEEDED)
    OrderSvc->>OrderDB: UPDATE order (status=CONFIRMED)
    OrderSvc-->>Kafka: Publish order.confirmed
    OrderSvc-->>Gateway: 201 Created (CONFIRMED)
    Gateway-->>Client: 201 Created
    Kafka-->>CartSvc: Consume order.confirmed -> Clear cart
    Kafka-->>Notif: Consume order.confirmed -> Send receipt email
```
