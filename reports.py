def get_overview_stats(connection):
    """Return high-level summary counts and revenue using aggregate functions."""
    with connection.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM Customers")
        total_customers = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM Rooms WHERE status = 'Available'")
        available_rooms = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM Reservations WHERE status IN ('Pending', 'Confirmed')")
        active_reservations = cursor.fetchone()[0]

        cursor.execute("SELECT COALESCE(SUM(amount), 0), COALESCE(AVG(amount), 0) FROM Payments")
        total_revenue, avg_payment = cursor.fetchone()

    return {
        "total_customers": total_customers,
        "available_rooms": available_rooms,
        "active_reservations": active_reservations,
        "total_revenue": total_revenue,
        "avg_payment": avg_payment,
    }


def get_revenue_by_room_type(connection):
    """
    Aggregate report 1:
    JOIN Room_Types, Rooms, Reservations, and Payments with COUNT, SUM, AVG, and GROUP BY.
    """
    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT
                rt.type_name,
                rt.price_per_night,
                COUNT(DISTINCT res.reservation_id) AS total_bookings,
                COALESCE(SUM(p.amount), 0) AS total_revenue,
                ROUND(COALESCE(AVG(p.amount), 0), 2) AS avg_payment
            FROM Room_Types rt
            LEFT JOIN Rooms rm ON rt.room_type_id = rm.room_type_id
            LEFT JOIN Reservations res ON rm.room_id = res.room_id
            LEFT JOIN Payments p ON res.reservation_id = p.reservation_id
            GROUP BY rt.room_type_id, rt.type_name, rt.price_per_night
            ORDER BY total_revenue DESC, rt.type_name
            """
        )
        return cursor.fetchall()


def get_payments_by_method(connection):
    """
    Aggregate report 2:
    Summary of payments grouped by payment_method using COUNT, SUM, and AVG.
    """
    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT
                payment_method,
                COUNT(payment_id) AS payment_count,
                SUM(amount) AS total_collected,
                ROUND(AVG(amount), 2) AS average_amount
            FROM Payments
            GROUP BY payment_method
            ORDER BY total_collected DESC
            """
        )
        return cursor.fetchall()


def get_reservations_by_status(connection):
    """
    Aggregate report 3:
    Reservation count grouped by reservation status.
    """
    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT
                status,
                COUNT(reservation_id) AS reservation_count
            FROM Reservations
            GROUP BY status
            ORDER BY reservation_count DESC
            """
        )
        return cursor.fetchall()
