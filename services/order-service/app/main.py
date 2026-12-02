from fastapi import FastAPI
from pydantic import BaseModel
from typing import List

app = FastAPI(title="Order Service", version="1.0.0")


class OrderItem(BaseModel):
    product_id: str
    quantity: int
    unit_price: float


class OrderCreate(BaseModel):
    user_id: str
    items: List[OrderItem]


@app.get("/health")
async def health():
    return {"service": "order-service", "status": "healthy"}


@app.post("/", status_code=201)
async def create_order(payload: OrderCreate):
    # Production: persist PENDING order in PostgreSQL, publish OrderCreated to Kafka
    total = sum(i.quantity * i.unit_price for i in payload.items)
    return {"order_id": "ord-1001", "status": "PENDING", "total": total}


@app.get("/{order_id}")
async def get_order(order_id: str):
    return {"order_id": order_id, "status": "CONFIRMED"}
