
from app.database.db import get_connection


def check_cancellation_eligibility(
    order_id: str,
    customer_id: str,
) -> dict:
    connection = get_connection()

    order = connection.execute(
        """
        SELECT order_id, order_status
        FROM orders
        WHERE order_id = ? AND customer_id = ?
        """,
        (order_id, customer_id),
    ).fetchone()

    connection.close()

    if order is None:
        return {
            "eligible": False,
            "reason": "Order not found for this customer.",
        }

    if order["order_status"] != "Processing":
        return {
            "eligible": False,
            "reason": (
                f"Order status is {order['order_status']}. "
                "Cancellation is only available before dispatch."
            ),
        }

    return {
        "eligible": True,
        "reason": "Order is processing and has not been dispatched.",
    }


def cancel_order(
    order_id: str,
    customer_id: str,
) -> dict:
    connection = get_connection()

    cursor = connection.execute(
        """
        UPDATE orders
        SET order_status = 'Cancelled'
        WHERE order_id = ?
          AND customer_id = ?
          AND order_status = 'Processing'
        """,
        (order_id, customer_id),
    )

    connection.commit()
    updated = cursor.rowcount
    connection.close()

    if updated != 1:
        return {
            "success": False,
            "message": (
                "Cancellation was not completed. "
                "The order may have changed or is no longer eligible."
            ),
        }

    return {
        "success": True,
        "message": f"Order {order_id} was cancelled successfully.",
    }
