import psycopg


def get_payments(connection, method_filter="All"):
    """Fetch payments JOINed with Reservations, Customers, and Rooms."""
    query = """
        SELECT
            p.payment_id,
            p.reservation_id,
            c.first_name || ' ' || c.last_name AS customer_name,
            rm.room_number,
            p.amount,
            p.payment_date,
            p.payment_method
        FROM Payments p
        JOIN Reservations res ON p.reservation_id = res.reservation_id
        JOIN Customers c ON res.customer_id = c.customer_id
        JOIN Rooms rm ON res.room_id = rm.room_id
        WHERE 1 = 1
    """
    params = []

    if method_filter and method_filter != "All":
        query += " AND p.payment_method = %s"
        params.append(method_filter)

    query += " ORDER BY p.payment_id"

    with connection.cursor() as cursor:
        cursor.execute(query, tuple(params))
        return cursor.fetchall()


def add_payment(connection, reservation_id, amount, payment_date, payment_method):
    """Insert a new payment."""
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO Payments (reservation_id, amount, payment_date, payment_method)
                VALUES (%s, %s, %s, %s)
                """,
                (reservation_id, amount, payment_date, payment_method),
            )
        connection.commit()
    except psycopg.Error:
        connection.rollback()
        raise


def update_payment(connection, payment_id, reservation_id, amount, payment_date, payment_method):
    """Update an existing payment."""
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE Payments
                SET reservation_id = %s,
                    amount = %s,
                    payment_date = %s,
                    payment_method = %s
                WHERE payment_id = %s
                """,
                (reservation_id, amount, payment_date, payment_method, payment_id),
            )
            updated_count = cursor.rowcount
        connection.commit()
        return updated_count
    except psycopg.Error:
        connection.rollback()
        raise


def delete_payment(connection, payment_id):
    """Delete a payment by ID."""
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "DELETE FROM Payments WHERE payment_id = %s",
                (payment_id,),
            )
            deleted_count = cursor.rowcount
        connection.commit()
        return deleted_count
    except psycopg.Error:
        connection.rollback()
        raise
