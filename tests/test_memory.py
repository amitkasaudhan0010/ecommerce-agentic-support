
import pytest

from app.memory.customer_memory import (
    initialize_memory_table,
    save_memory,
    get_customer_memories,
    delete_memory,
)


@pytest.fixture(autouse=True)
def setup_memory():
    initialize_memory_table()


def test_save_and_retrieve_preference():
    save_memory(
        "CUST-TEST",
        "preferred_language",
        "Hindi",
    )

    memories = get_customer_memories("CUST-TEST")

    assert memories["preferred_language"] == "Hindi"


def test_update_existing_preference():
    save_memory(
        "CUST-TEST",
        "preferred_language",
        "Hindi",
    )

    save_memory(
        "CUST-TEST",
        "preferred_language",
        "English",
    )

    memories = get_customer_memories("CUST-TEST")

    assert memories["preferred_language"] == "English"


def test_reject_unknown_memory_key():
    with pytest.raises(ValueError):
        save_memory(
            "CUST-TEST",
            "password",
            "secret",
        )


def test_delete_preference():
    save_memory(
        "CUST-TEST",
        "preferred_language",
        "Hindi",
    )

    delete_memory(
        "CUST-TEST",
        "preferred_language",
    )

    assert get_customer_memories("CUST-TEST") == {}
