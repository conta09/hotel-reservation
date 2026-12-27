import psycopg


def get_customers(connection, search_text=""):
    """Fetch customers, optionally filtered by name, email, or phone using parameterized SQL."""
    with connection.cursor() as cursor:
        if search_text.strip():
            pattern = f"%{search_text.strip()}%"
            cursor.execute(
                """
                SELECT customer_id, first_name, last_name, email, COALESCE(phone, '')
                FROM Customers
                WHERE first_name ILIKE %s
                   OR last_name ILIKE %s
                   OR email ILIKE %s
                   OR phone ILIKE %s
                ORDER BY customer_id
                """,
                (pattern, pattern, pattern, pattern),
            )
        else:
            cursor.execute(
                """
                SELECT customer_id, first_name, last_name, email, COALESCE(phone, '')
                FROM Customers
                ORDER BY customer_id
                """
            )
        return cursor.fetchall()


def add_customer(connection, first_name, last_name, email, phone):
    """Insert a new customer record."""
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO Customers (first_name, last_name, email, phone)
                VALUES (%s, %s, %s, %s)
                """,
                (first_name, last_name, email, phone),
            )
        connection.commit()
    except psycopg.Error:
        connection.rollback()
        raise


def update_customer(connection, customer_id, first_name, last_name, email, phone):
    """Update an existing customer by ID."""
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE Customers
                SET first_name = %s, last_name = %s, email = %s, phone = %s
                WHERE customer_id = %s
                """,
                (first_name, last_name, email, phone, customer_id),
            )
            updated_count = cursor.rowcount
        connection.commit()
        return updated_count
    except psycopg.Error:
        connection.rollback()
        raise


def delete_customer(connection, customer_id):
    """Delete a customer by ID (fails cleanly if referenced by reservations)."""
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "DELETE FROM Customers WHERE customer_id = %s",
                (customer_id,),
            )
            deleted_count = cursor.rowcount
        connection.commit()
        return deleted_count
    except psycopg.Error:
        connection.rollback()
        raise
