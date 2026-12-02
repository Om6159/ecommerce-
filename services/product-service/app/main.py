from fastapi import FastAPI, Query
from pydantic import BaseModel
from typing import Optional

app = FastAPI(title="Product Catalog Service", version="1.0.0")


class ProductCreate(BaseModel):
    name: str
    category: str
    price: float
    stock: int


@app.get("/health")
async def health():
    return {"service": "product-service", "status": "healthy"}


@app.get("/")
async def list_products(
    category: Optional[str] = None,
    q: Optional[str] = None,
    page: int = Query(1, ge=1),
    limit: int = Query(20, le=100),
):
    # Production: check Redis cache first, fallback to MongoDB/OpenSearch
    return {"page": page, "limit": limit, "category": category, "query": q, "items": []}


@app.get("/{product_id}")
async def get_product(product_id: str):
    return {"product_id": product_id, "name": "Sample Product", "stock": 42}


@app.post("/", status_code=201)
async def create_product(payload: ProductCreate):
    # Production: persist to MongoDB, invalidate Redis cache, emit ProductUpdated to Kafka
    return {"message": "Product created", "product": payload.model_dump()}
