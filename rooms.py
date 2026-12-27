import psycopg


def get_room_types(connection):
    """Return all room types for dropdowns and management."""
    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT room_type_id, type_name, price_per_night, COALESCE(description, '')
            FROM Room_Types
            ORDER BY room_type_id
            """
        )
        return cursor.fetchall()


def add_room_type(connection, type_name, price_per_night, description):
    """Insert a new room type."""
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO Room_Types (type_name, price_per_night, description)
                VALUES (%s, %s, %s)
                """,
                (type_name, price_per_night, description),
            )
        connection.commit()
    except psycopg.Error:
        connection.rollback()
        raise


def update_room_type(connection, room_type_id, type_name, price_per_night, description):
    """Update an existing room type."""
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE Room_Types
                SET type_name = %s, price_per_night = %s, description = %s
                WHERE room_type_id = %s
                """,
                (type_name, price_per_night, description, room_type_id),
            )
            updated_count = cursor.rowcount
        connection.commit()
        return updated_count
    except psycopg.Error:
        connection.rollback()
        raise


def delete_room_type(connection, room_type_id):
    """Delete a room type by ID."""
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "DELETE FROM Room_Types WHERE room_type_id = %s",
                (room_type_id,),
            )
            deleted_count = cursor.rowcount
        connection.commit()
        return deleted_count
    except psycopg.Error:
        connection.rollback()
        raise


def get_rooms(connection, status_filter="All", type_filter="All", search_number=""):
    """Fetch rooms JOINed with Room_Types, with optional parameterized filters."""
    query = """
        SELECT
            r.room_id,
            r.room_number,
            rt.type_name,
            rt.price_per_night,
            r.floor_number,
            r.status,
            r.room_type_id
        FROM Rooms r
        JOIN Room_Types rt ON r.room_type_id = rt.room_type_id
        WHERE 1 = 1
    """
    params = []

    if status_filter and status_filter != "All":
        query += " AND r.status = %s"
        params.append(status_filter)

    if type_filter and type_filter != "All":
        query += " AND rt.type_name = %s"
        params.append(type_filter)

    if search_number.strip():
        query += " AND r.room_number ILIKE %s"
        params.append(f"%{search_number.strip()}%")

    query += " ORDER BY r.room_number"

    with connection.cursor() as cursor:
        cursor.execute(query, tuple(params))
        return cursor.fetchall()


def add_room(connection, room_number, room_type_id, floor_number, status):
    """Insert a new room."""
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO Rooms (room_number, room_type_id, floor_number, status)
                VALUES (%s, %s, %s, %s)
                """,
                (room_number, room_type_id, floor_number, status),
            )
        connection.commit()
    except psycopg.Error:
        connection.rollback()
        raise


def update_room(connection, room_id, room_number, room_type_id, floor_number, status):
    """Update an existing room."""
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE Rooms
                SET room_number = %s,
                    room_type_id = %s,
                    floor_number = %s,
                    status = %s
                WHERE room_id = %s
                """,
                (room_number, room_type_id, floor_number, status, room_id),
            )
            updated_count = cursor.rowcount
        connection.commit()
        return updated_count
    except psycopg.Error:
        connection.rollback()
        raise


def delete_room(connection, room_id):
    """Delete a room by ID."""
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "DELETE FROM Rooms WHERE room_id = %s",
                (room_id,),
            )
            deleted_count = cursor.rowcount
        connection.commit()
        return deleted_count
    except psycopg.Error:
        connection.rollback()
        raise
