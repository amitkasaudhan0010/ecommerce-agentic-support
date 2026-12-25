from app.database.db import get_connection


def setup_database():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.executescript("""

    CREATE TABLE IF NOT EXISTS customers (
        customer_id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        email TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS products (
        product_id TEXT PRIMARY KEY,
        product_name TEXT NOT NULL,
        category TEXT,
        price REAL
    );

    CREATE TABLE IF NOT EXISTS orders (
        order_id TEXT PRIMARY KEY,
        customer_id TEXT NOT NULL,
        product_id TEXT NOT NULL,
        order_date TEXT,
        order_status TEXT,
        total_amount REAL,
        FOREIGN KEY(customer_id)
            REFERENCES customers(customer_id),
        FOREIGN KEY(product_id)
            REFERENCES products(product_id)
    );

    CREATE TABLE IF NOT EXISTS shipments (
        shipment_id TEXT PRIMARY KEY,
        order_id TEXT NOT NULL,
        carrier TEXT,
        tracking_number TEXT,
        shipment_status TEXT,
        estimated_delivery TEXT,
        FOREIGN KEY(order_id)
            REFERENCES orders(order_id)
    );

    """)

    cursor.executemany("""
        INSERT OR IGNORE INTO customers
        VALUES (?, ?, ?)
    """, [
        ("CUST-001", "Rahul Sharma", "rahul@example.com"),
        ("CUST-002", "Priya Verma", "priya@example.com")
    ])

    cursor.executemany("""
        INSERT OR IGNORE INTO products
        VALUES (?, ?, ?, ?)
    """, [
        ("PROD-001", "Laptop", "Electronics", 65000),
        ("PROD-002", "Headphones", "Electronics", 2500),
        ("PROD-003", "Office Chair", "Furniture", 8500)
    ])

    cursor.executemany("""
        INSERT INTO orders
        VALUES (?, ?, ?, ?, ?, ?)
        ON CONFLICT(order_id) DO UPDATE SET
            customer_id = excluded.customer_id,
            product_id = excluded.product_id,
            order_date = excluded.order_date,
            order_status = excluded.order_status,
            total_amount = excluded.total_amount
    """, [
        (
            "ORD-1001", "CUST-001", "PROD-001",
            "2026-12-20", "Shipped", 65000
        ),
        (
            "ORD-1002", "CUST-001", "PROD-002",
            "2026-12-22", "Processing", 2500
        ),
        (
            "ORD-1003", "CUST-002", "PROD-003",
            "2026-12-21", "Delivered", 8500
        )
    ])

    cursor.executemany("""
        INSERT OR IGNORE INTO shipments
        VALUES (?, ?, ?, ?, ?, ?)
    """, [
        (
            "SHIP-001", "ORD-1001",
            "BlueDart", "BD123456",
            "In Transit", "2026-12-27"
        ),
        (
            "SHIP-002", "ORD-1003",
            "Delhivery", "DL789012",
            "Delivered", "2026-12-23"
        )
    ])

    connection.commit()
    connection.close()

    print("ShopSmart database created successfully.")


if __name__ == "__main__":
    setup_database()