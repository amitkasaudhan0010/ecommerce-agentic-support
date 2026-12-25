from app.tools.order_tools import (
    get_order_details,
    track_shipment
)

customer_id = "CUST-001"

print("\nORDER DETAILS")

order = get_order_details.invoke({
    "order_id": "ORD-1001",
    "customer_id": customer_id
})

print(order)


print("\nSHIPMENT DETAILS")

shipment = track_shipment.invoke({
    "order_id": "ORD-1001",
    "customer_id": customer_id
})

print(shipment)