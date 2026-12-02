from fastapi import FastAPI, Header
from pydantic import BaseModel
from typing import Optional

app = FastAPI(title="Payment Service", version="1.0.0")


class PaymentRequest(BaseModel):
    order_id: str
    amount: float
    currency: str = "USD"
    payment_token: str  # Tokenized by Stripe/Razorpay SDK on client


@app.get("/health")
async def health():
    return {"service": "payment-service", "status": "healthy"}


@app.post("/charge")
async def process_payment(
    payload: PaymentRequest,
    idempotency_key: Optional[str] = Header(default=None),
):
    # Production: enforce idempotency_key, call PSP (Stripe/Razorpay),
    # record transaction in PostgreSQL, emit PaymentSucceeded/Failed to Kafka
    return {
        "order_id": payload.order_id,
        "status": "SUCCEEDED",
        "idempotency_key": idempotency_key,
    }
