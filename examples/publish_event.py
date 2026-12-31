from client.sdk import DispatchLabClient

client = DispatchLabClient("http://localhost:8000", "change-me-local-api-key")
print(
    client.publish(
        "order.created",
        {"order_id": "ORD-1001", "amount": 1499, "currency": "INR"},
        idempotency_key="order-ORD-1001-created",
    )
)
