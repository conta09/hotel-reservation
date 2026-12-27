def get_customers(connection):
    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT customer_id, first_name, last_name, email, phone
            FROM Customers
            ORDER BY customer_id
            """
        )
        return cursor.fetchall()


def add_customer(connection, first_name, last_name, email, phone):
    with connection.cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO Customers (first_name, last_name, email, phone)
            VALUES (%s, %s, %s, %s)
            """,
            (first_name, last_name, email, phone),
        )
    connection.commit()


def update_customer(connection, customer_id, first_name, last_name, email, phone):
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


def delete_customer(connection, customer_id):
    with connection.cursor() as cursor:
        cursor.execute(
            "DELETE FROM Customers WHERE customer_id = %s",
            (customer_id,),
        )
        deleted_count = cursor.rowcount
    connection.commit()
    return deleted_count