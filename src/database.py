import sqlite3

def get_connection():
    conn = sqlite3.connect("data/database.db")
    return conn

def setup_database():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY,
            name VARCHAR,
            email VARCHAR,
            created_at DATE
        );

        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY,
            name VARCHAR,
            price FLOAT,
            stock INT
        );

        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY,
            customer_id INT,
            amount FLOAT,
            order_date DATE
        );

        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY,
            order_id INT,
            product_id INT,
            quantity INT
        );
    """)

    conn.commit()
    conn.close()
    print("Database created successfully")


def seed_data():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.executescript("""
        INSERT OR IGNORE INTO customers (id, name, email, created_at) VALUES
        (1, 'Alice', 'alice@example.com', date('now')),
        (2, 'Bob', 'bob@example.com', date('now', '-5 days')),
        (3, 'Charlie', 'charlie@example.com', date('now', '-40 days'));

        INSERT OR IGNORE INTO products (id, name, price, stock) VALUES
        (1, 'Laptop', 999.99, 10),
        (2, 'Phone', 499.99, 25),
        (3, 'Tablet', 299.99, 15);

        INSERT OR IGNORE INTO orders (id, customer_id, amount, order_date) VALUES
        (1, 1, 999.99, date('now', '-2 days')),
        (2, 2, 499.99, date('now', '-10 days')),
        (3, 3, 299.99, date('now', '-45 days'));

        INSERT OR IGNORE INTO order_items (id, order_id, product_id, quantity) VALUES
        (1, 1, 1, 1),
        (2, 2, 2, 1),
        (3, 3, 3, 1);
    """)

    conn.commit()
    conn.close()
    print("Data seeded successfully")



if __name__ == "__main__":
    setup_database()
    seed_data()