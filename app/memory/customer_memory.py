
from app.database.db import get_connection


# Only allow safe, useful customer preferences.
ALLOWED_MEMORY_KEYS = {
    "preferred_language",
    "communication_style",
}


def initialize_memory_table():
    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS customer_memories (
            customer_id TEXT NOT NULL,
            memory_key TEXT NOT NULL,
            memory_value TEXT NOT NULL,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (customer_id, memory_key)
        )
    """)

    connection.commit()
    connection.close()


def save_memory(customer_id: str, key: str, value: str):
    if key not in ALLOWED_MEMORY_KEYS:
        raise ValueError("This memory type is not allowed.")

    if not value or len(value) > 200:
        raise ValueError("Memory value must be 1–200 characters.")

    connection = get_connection()

    connection.execute("""
        INSERT INTO customer_memories (
            customer_id, memory_key, memory_value, updated_at
        )
        VALUES (?, ?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(customer_id, memory_key)
        DO UPDATE SET
            memory_value = excluded.memory_value,
            updated_at = CURRENT_TIMESTAMP
    """, (customer_id, key, value))

    connection.commit()
    connection.close()


def get_customer_memories(customer_id: str) -> dict:
    connection = get_connection()

    rows = connection.execute("""
        SELECT memory_key, memory_value
        FROM customer_memories
        WHERE customer_id = ?
    """, (customer_id,)).fetchall()

    connection.close()

    return {
        row["memory_key"]: row["memory_value"]
        for row in rows
    }


def delete_memory(customer_id: str, key: str):
    if key not in ALLOWED_MEMORY_KEYS:
        raise ValueError("This memory type is not allowed.")

    connection = get_connection()

    connection.execute("""
        DELETE FROM customer_memories
        WHERE customer_id = ? AND memory_key = ?
    """, (customer_id, key))

    connection.commit()
    connection.close()


if __name__ == "__main__":
    initialize_memory_table()
    print("Customer memory table is ready.")
