
from app.tools.cancellation_tools import (
    check_cancellation_eligibility,
)


def test_processing_order_is_eligible():
    result = check_cancellation_eligibility(
        "ORD-1002",
        "CUST-001",
    )

    assert result["eligible"] is True


def test_shipped_order_is_not_eligible():
    result = check_cancellation_eligibility(
        "ORD-1001",
        "CUST-001",
    )

    assert result["eligible"] is False


def test_another_customers_order_is_not_accessible():
    result = check_cancellation_eligibility(
        "ORD-1001",
        "CUST-002",
    )

    assert result["eligible"] is False


def test_unknown_order_is_not_eligible():
    result = check_cancellation_eligibility(
        "ORD-9999",
        "CUST-001",
    )

    assert result["eligible"] is False
