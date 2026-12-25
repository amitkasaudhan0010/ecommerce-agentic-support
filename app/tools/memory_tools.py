
from langchain_core.tools import tool

from app.memory.customer_memory import (
    save_memory,
    get_customer_memories,
)


@tool
def save_customer_preference(
    key: str,
    value: str,
    customer_id: str,
) -> str:
    """
    Save a customer preference when the customer explicitly
    asks the assistant to remember it.

    Allowed keys:
    - preferred_language
    - communication_style
    """
    try:
        save_memory(customer_id, key, value)
        return f"Saved customer preference: {key}."

    except ValueError as error:
        return str(error)


@tool
def retrieve_customer_preferences(customer_id: str) -> str:
    """
    Retrieve the authenticated customer's saved preferences.
    """
    memories = get_customer_memories(customer_id)

    if not memories:
        return "No saved customer preferences."

    return str(memories)
