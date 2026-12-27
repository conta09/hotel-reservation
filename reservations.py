import psycopg


def get_reservations(connection, status_filter="All", customer_search=""):
    """
    Multi-table JOIN query across Reservations, Customers, Rooms, Room_Types, and Employees.
    Calculates stay duration and total estimated cost, with parameterized filtering.
    """
    query = """
        SELECT
            res.reservation_id,
            c.first_name || ' ' || c.last_name AS customer_name,
            rm.room_number,
            rt.type_name,
            COALESCE(e.first_name || ' ' || e.last_name, 'Unassigned') AS employee_name,
            res.check_in,
            res.check_out,
            (res.check_out - res.check_in) * rt.price_per_night AS total_price,
            res.status,
            res.customer_id,
            res.room_id,
            res.employee_id
        FROM Reservations res
        JOIN Customers c ON res.customer_id = c.customer_id
        JOIN Rooms rm ON res.room_id = rm.room_id
        JOIN Room_Types rt ON rm.room_type_id = rt.room_type_id
        LEFT JOIN Employees e ON res.employee_id = e.employee_id
        WHERE 1 = 1
    """
    params = []

    if status_filter and status_filter != "All":
        query += " AND res.status = %s"
        params.append(status_filter)

    if customer_search.strip():
        pattern = f"%{customer_search.strip()}%"
        query += " AND (c.first_name ILIKE %s OR c.last_name ILIKE %s OR rm.room_number ILIKE %s)"
        params.extend([pattern, pattern, pattern])

    query += " ORDER BY res.reservation_id"

    with connection.cursor() as cursor:
        cursor.execute(query, tuple(params))
        return cursor.fetchall()


def has_overlapping_reservation(connection, room_id, check_in, check_out, exclude_reservation_id=None):
    """Check if the selected room is already booked during the requested dates."""
    query = """
        SELECT COUNT(*)
        FROM Reservations
        WHERE room_id = %s
          AND status IN ('Pending', 'Confirmed')
          AND check_in < %s
          AND check_out > %s
    """
    params = [room_id, check_out, check_in]

    if exclude_reservation_id is not None:
        query += " AND reservation_id <> %s"
        params.append(exclude_reservation_id)

    with connection.cursor() as cursor:
        cursor.execute(query, tuple(params))
        count = cursor.fetchone()[0]
        return count > 0


def add_reservation(connection, customer_id, room_id, employee_id, check_in, check_out, status):
    """Insert a new reservation."""
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO Reservations (customer_id, room_id, employee_id, check_in, check_out, status)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (customer_id, room_id, employee_id, check_in, check_out, status),
            )
        connection.commit()
    except psycopg.Error:
        connection.rollback()
        raise


def update_reservation(connection, reservation_id, customer_id, room_id, employee_id, check_in, check_out, status):
    """Update an existing reservation."""
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE Reservations
                SET customer_id = %s,
                    room_id = %s,
                    employee_id = %s,
                    check_in = %s,
                    check_out = %s,
                    status = %s
                WHERE reservation_id = %s
                """,
                (customer_id, room_id, employee_id, check_in, check_out, status, reservation_id),
            )
            updated_count = cursor.rowcount
        connection.commit()
        return updated_count
    except psycopg.Error:
        connection.rollback()
        raise


def delete_reservation(connection, reservation_id):
    """Delete a reservation by ID."""
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "DELETE FROM Reservations WHERE reservation_id = %s",
                (reservation_id,),
            )
            deleted_count = cursor.rowcount
        connection.commit()
        return deleted_count
    except psycopg.Error:
        connection.rollback()
        raise
