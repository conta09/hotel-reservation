
import psycopg

def get_connection():
    try:
        connection = psycopg.connect(
            host="localhost",
            dbname="hotel_management",
            user="postgres",
            password="M0786142731c",
            port="5434"
        )

        print("Database connected successfully!")

        return connection

    except psycopg.Error as error:
        print("Connection failed:", error)
        return None
