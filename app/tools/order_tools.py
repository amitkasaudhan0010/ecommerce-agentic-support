from langchain_core.tools import tool
from app.database.db import get_connection


@tool
def get_order_details(
    order_id: str,
    customer_id: str
) -> str:
    """
    Retrieve an order belonging to a customer.

    Use this tool when a customer asks about
    their order, order status or purchase details.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            o.order_id,
            o.order_date,
            o.order_status,
            o.total_amount,
            p.product_name,
            p.category
        FROM orders o
        JOIN products p
            ON o.product_id = p.product_id
        WHERE o.order_id = ?
        AND o.customer_id = ?
    """, (order_id, customer_id))

    order = cursor.fetchone()
    connection.close()

    if not order:
        return "Order not found for this customer."

    return str(dict(order))


@tool
def track_shipment(
    order_id: str,
    customer_id: str
) -> str:
    """
    Retrieve shipment and delivery information
    for a customer's order.

    Use when customers ask where their package is
    or when it will be delivered.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            s.shipment_id,
            s.carrier,
            s.tracking_number,
            s.shipment_status,
            s.estimated_delivery
        FROM shipments s
        JOIN orders o
            ON s.order_id = o.order_id
        WHERE s.order_id = ?
        AND o.customer_id = ?
    """, (order_id, customer_id))

    shipment = cursor.fetchone()
    connection.close()

    if not shipment:
        return (
            "No shipment information is available. "
            "The order may not have been dispatched."
        )

    return str(dict(shipment))