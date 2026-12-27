
from flask import Flask, render_template, request, jsonify

from db_connection import get_connection
from customers import (
    add_customer,
    get_customers,
    update_customer,
    delete_customer
)

app = Flask(__name__)


# HOME PAGE
@app.route("/")
def home():
    return render_template("index.html")


# GET CUSTOMERS AND SEARCH CUSTOMERS
@app.route("/api/customers", methods=["GET"])
def view_customers():

    search = request.args.get("search", "").strip()

    connection = get_connection()

    if not connection:
        return jsonify({"error": "Database connection failed"}), 500

    try:
        if search:
            with connection.cursor() as cursor:
                pattern = "%" + search + "%"

                cursor.execute("""
                    SELECT customer_id, first_name, last_name,
                           email, phone
                    FROM Customers
                    WHERE first_name ILIKE %s
                       OR last_name ILIKE %s
                       OR email ILIKE %s
                       OR phone ILIKE %s
                    ORDER BY customer_id
                """, (pattern, pattern, pattern, pattern))

                customers = cursor.fetchall()
        else:
            customers = get_customers(connection)

        return jsonify(customers)

    except Exception as error:
        connection.rollback()
        return jsonify({"error": str(error)}), 500

    finally:
        connection.close()


# ADD CUSTOMER
@app.route("/api/customers", methods=["POST"])
def insert_customer():

    data = request.get_json(silent=True) or {}

    first_name = str(data.get("first_name", "")).strip()
    last_name = str(data.get("last_name", "")).strip()
    email = str(data.get("email", "")).strip()
    phone = str(data.get("phone", "")).strip()

    if not all([first_name, last_name, email, phone]):
        return jsonify({
            "error": "All fields are required."
        }), 400

    if "@" not in email or "." not in email:
        return jsonify({
            "error": "Please enter a valid email address."
        }), 400

    connection = get_connection()

    if not connection:
        return jsonify({"error": "Database connection failed"}), 500

    try:
        add_customer(
            connection,
            first_name,
            last_name,
            email,
            phone
        )

        return jsonify({
            "message": "Customer added successfully."
        }), 201

    except Exception as error:
        connection.rollback()

        return jsonify({
            "error": "Could not add customer. " + str(error)
        }), 400

    finally:
        connection.close()


# UPDATE CUSTOMER
@app.route("/api/customers/<int:customer_id>", methods=["PUT"])
def edit_customer(customer_id):

    data = request.get_json(silent=True) or {}

    first_name = str(data.get("first_name", "")).strip()
    last_name = str(data.get("last_name", "")).strip()
    email = str(data.get("email", "")).strip()
    phone = str(data.get("phone", "")).strip()

    if not all([first_name, last_name, email, phone]):
        return jsonify({"error": "All fields are required."}), 400

    if "@" not in email or "." not in email:
        return jsonify({"error": "Invalid email address."}), 400

    connection = get_connection()

    if not connection:
        return jsonify({"error": "Database connection failed"}), 500

    try:
        updated = update_customer(
            connection,
            customer_id,
            first_name,
            last_name,
            email,
            phone
        )

        if updated == 0:
            return jsonify({"error": "Customer not found."}), 404

        return jsonify({"message": "Customer updated successfully."})

    except Exception as error:
        connection.rollback()
        return jsonify({"error": str(error)}), 400

    finally:
        connection.close()


# DELETE CUSTOMER
@app.route("/api/customers/<int:customer_id>", methods=["DELETE"])
def remove_customer(customer_id):

    connection = get_connection()

    if not connection:
        return jsonify({"error": "Database connection failed"}), 500

    try:
        deleted = delete_customer(connection, customer_id)

        if deleted == 0:
            return jsonify({"error": "Customer not found."}), 404

        return jsonify({"message": "Customer deleted successfully."})

    except Exception as error:
        connection.rollback()

        return jsonify({
            "error": "Could not delete customer. Check whether reservations reference this customer."
        }), 400

    finally:
        connection.close()


# DASHBOARD SUMMARY
@app.route("/api/reports/customer-count", methods=["GET"])
def customer_count():

    connection = get_connection()

    if not connection:
        return jsonify({"error": "Database connection failed"}), 500

    try:
        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT COUNT(*)
                FROM Customers
            """)

            total = cursor.fetchone()[0]

        return jsonify({"total_customers": total})

    except Exception as error:
        connection.rollback()
        return jsonify({"error": str(error)}), 500

    finally:
        connection.close()


if __name__ == "__main__":
    app.run(debug=True)
