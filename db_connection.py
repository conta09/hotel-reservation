import psycopg


def get_connection():
    """Create and return a PostgreSQL database connection."""
    try:
        connection = psycopg.connect(
            host="localhost",
            dbname="hotel_management",
            user="postgres",
            password="root",
            port="5432"
        )
        return connection
    except psycopg.Error as error:
        print("Connection failed:", error)
        return None
