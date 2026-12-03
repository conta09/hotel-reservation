
from db_connection import get_connection

# Establish database connection
connection = get_connection()

if connection is not None:

    cursor = connection.cursor()

    # Ask PostgreSQL which database we connected to
    cursor.execute("SELECT current_database();")

    result = cursor.fetchone()

    print("Connected database:", result[0])

    cursor.close()
    connection.close()

    print("Database connection closed.")

else:
    print("Could not connect to database.")
