from fastapi import FastAPI

app = FastAPI(title="Notification Service", version="1.0.0")


@app.get("/health")
async def health():
    return {"service": "notification-service", "status": "healthy"}


# Production: background Kafka consumer subscribing to
# `order.confirmed` and `payment.failed` topics to dispatch
# transactional emails (SES/SendGrid) and SMS alerts.
