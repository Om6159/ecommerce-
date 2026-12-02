from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Cart Service", version="1.0.0")


class CartItem(BaseModel):
    product_id: str
    quantity: int


@app.get("/health")
async def health():
    return {"service": "cart-service", "status": "healthy"}


@app.get("/{user_id}")
async def get_cart(user_id: str):
    # Production: fetch Redis hash cart:{user_id}
    return {"user_id": user_id, "items": []}


@app.post("/{user_id}/items", status_code=201)
async def add_to_cart(user_id: str, item: CartItem):
    # Production: HSET in Redis with 7-day TTL
    return {"user_id": user_id, "added": item.model_dump()}


@app.delete("/{user_id}")
async def clear_cart(user_id: str):
    return {"user_id": user_id, "cleared": True}
