import psycopg


def get_employees(connection, search_text=""):
    """Fetch employees, optionally filtered by name, email, or position."""
    with connection.cursor() as cursor:
        if search_text.strip():
            pattern = f"%{search_text.strip()}%"
            cursor.execute(
                """
                SELECT employee_id, first_name, last_name, email, position
                FROM Employees
                WHERE first_name ILIKE %s
                   OR last_name ILIKE %s
                   OR email ILIKE %s
                   OR position ILIKE %s
                ORDER BY employee_id
                """,
                (pattern, pattern, pattern, pattern),
            )
        else:
            cursor.execute(
                """
                SELECT employee_id, first_name, last_name, email, position
                FROM Employees
                ORDER BY employee_id
                """
            )
        return cursor.fetchall()


def add_employee(connection, first_name, last_name, email, position):
    """Insert a new employee."""
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO Employees (first_name, last_name, email, position)
                VALUES (%s, %s, %s, %s)
                """,
                (first_name, last_name, email, position),
            )
        connection.commit()
    except psycopg.Error:
        connection.rollback()
        raise


def update_employee(connection, employee_id, first_name, last_name, email, position):
    """Update an employee by ID."""
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE Employees
                SET first_name = %s, last_name = %s, email = %s, position = %s
                WHERE employee_id = %s
                """,
                (first_name, last_name, email, position, employee_id),
            )
            updated_count = cursor.rowcount
        connection.commit()
        return updated_count
    except psycopg.Error:
        connection.rollback()
        raise


def delete_employee(connection, employee_id):
    """Delete an employee by ID."""
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "DELETE FROM Employees WHERE employee_id = %s",
                (employee_id,),
            )
            deleted_count = cursor.rowcount
        connection.commit()
        return deleted_count
    except psycopg.Error:
        connection.rollback()
        raise
