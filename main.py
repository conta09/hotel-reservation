<<<<<<< HEAD
from db_connection import get_connection
from customers import add_customer, delete_customer, get_customers, update_customer

connection = get_connection()

if connection:
    while True:
        print("\nCustomer menu")
        print("1. View customers")
        print("2. Insert customer")
        print("3. Update customer")
        print("4. Delete customer")
        print("5. Exit")
        choice = input("Choose an option: ")

        if choice == "1":
            customers = get_customers(connection)
            print("ID | First name | Last name | Email | Phone")
            for customer in customers:
                print(" | ".join(str(value) for value in customer))
            if not customers:
                print("No customers found.")
        elif choice == "2":
            first_name = input("First name: ")
            last_name = input("Last name: ")
            email = input("Email: ")
            phone = input("Phone: ")
            add_customer(connection, first_name, last_name, email, phone)
            print("Customer added.")
        elif choice == "3":
            customer_id = int(input("Customer ID: "))
            first_name = input("New first name: ")
            last_name = input("New last name: ")
            email = input("New email: ")
            phone = input("New phone: ")
            if update_customer(
                connection, customer_id, first_name, last_name, email, phone
            ):
                print("Customer updated.")
            else:
                print("No customer found with that ID.")
        elif choice == "4":
            customer_id = int(input("Customer ID: "))
            if input("Confirm delete? (y/n): ").lower() == "y":
                if delete_customer(connection, customer_id):
                    print("Customer deleted.")
                else:
                    print("No customer found with that ID.")
            else:
                print("Delete cancelled.")
        elif choice == "5":
            break
        else:
            print("Invalid option.")

    connection.close()
else:
    print("Could not connect to database.")
=======
import datetime
import os
import subprocess
import threading
import webbrowser
from decimal import Decimal
from flask import Flask, jsonify, render_template, request
import psycopg

from db_connection import get_connection
from customers import add_customer, delete_customer, get_customers, update_customer
from rooms import (
    add_room,
    add_room_type,
    delete_room,
    delete_room_type,
    get_room_types,
    get_rooms,
    update_room,
    update_room_type,
)
from employees import add_employee, delete_employee, get_employees, update_employee
from reservations import (
    add_reservation,
    delete_reservation,
    get_reservations,
    has_overlapping_reservation,
    update_reservation,
)
from payments import add_payment, delete_payment, get_payments, update_payment
from reports import (
    get_overview_stats,
    get_payments_by_method,
    get_reservations_by_status,
    get_revenue_by_room_type,
)

app = Flask(__name__, template_folder="templates", static_folder="static")


def format_db_error(error, action="Operation"):
    """Translate PostgreSQL constraint exceptions into clear user-facing messages."""
    if isinstance(error, psycopg.errors.UniqueViolation):
        return (
            f"{action} rejected: A record with that unique value already exists "
            f"(e.g. duplicate email, room number, or room type name)."
        ), 409
    if isinstance(error, psycopg.errors.ForeignKeyViolation):
        return (
            f"{action} rejected by Foreign Key constraint: This record is still referenced "
            f"in another table (e.g. reservations or payments). Remove linked records first."
        ), 409
    if isinstance(error, psycopg.errors.CheckViolation):
        return f"{action} rejected by database CHECK constraint: {error.diag.message_primary or error}", 400
    return f"{action} failed: {error}", 500


def to_float(value):
    if isinstance(value, Decimal):
        return float(value)
    return value


def with_db(fn):
    """Open a PostgreSQL connection for the request and always release it cleanly (Task 6)."""
    conn = get_connection()
    if not conn:
        return jsonify({"error": "Could not connect to PostgreSQL database 'hotel_management'."}), 500
    try:
        return fn(conn)
    except psycopg.Error as err:
        msg, code = format_db_error(err)
        return jsonify({"error": msg}), code
    finally:
        if not conn.closed:
            conn.close()


# =============================================================================
# FRONTEND ROUTE
# =============================================================================
@app.route("/")
def index():
    return render_template("index.html")


# =============================================================================
# 1. CUSTOMERS ENDPOINTS (CRUD + PARAMETERIZED SEARCH)
# =============================================================================
@app.route("/api/customers", methods=["GET"])
def api_get_customers():
    search = request.args.get("search", "")

    def run(conn):
        rows = get_customers(conn, search)
        data = [
            {
                "customer_id": r[0],
                "first_name": r[1],
                "last_name": r[2],
                "email": r[3],
                "phone": r[4],
            }
            for r in rows
        ]
        return jsonify(data)

    return with_db(run)


@app.route("/api/customers", methods=["POST"])
def api_add_customer():
    body = request.get_json(force=True)
    first = (body.get("first_name") or "").strip()
    last = (body.get("last_name") or "").strip()
    email = (body.get("email") or "").strip()
    phone = (body.get("phone") or "").strip()

    if not first or not last or not email:
        return jsonify({"error": "First name, last name, and email are required."}), 400
    if "@" not in email or "." not in email.split("@")[-1]:
        return jsonify({"error": "Please enter a valid email address (e.g. guest@domain.com)."}), 400

    def run(conn):
        add_customer(conn, first, last, email, phone)
        return jsonify({"message": "Guest record created."}), 201

    return with_db(run)


@app.route("/api/customers/<int:customer_id>", methods=["PUT"])
def api_update_customer(customer_id):
    body = request.get_json(force=True)
    first = (body.get("first_name") or "").strip()
    last = (body.get("last_name") or "").strip()
    email = (body.get("email") or "").strip()
    phone = (body.get("phone") or "").strip()

    if not first or not last or not email:
        return jsonify({"error": "First name, last name, and email are required."}), 400
    if "@" not in email or "." not in email.split("@")[-1]:
        return jsonify({"error": "Please enter a valid email address."}), 400

    def run(conn):
        updated = update_customer(conn, customer_id, first, last, email, phone)
        if not updated:
            return jsonify({"error": "Guest not found."}), 404
        return jsonify({"message": "Guest record updated."})

    return with_db(run)


@app.route("/api/customers/<int:customer_id>", methods=["DELETE"])
def api_delete_customer(customer_id):
    def run(conn):
        deleted = delete_customer(conn, customer_id)
        if not deleted:
            return jsonify({"error": "Guest not found."}), 404
        return jsonify({"message": "Guest record deleted."})

    return with_db(run)


# =============================================================================
# 2. ROOM TYPES ENDPOINTS
# =============================================================================
@app.route("/api/room-types", methods=["GET"])
def api_get_room_types():
    def run(conn):
        rows = get_room_types(conn)
        data = [
            {
                "room_type_id": r[0],
                "type_name": r[1],
                "price_per_night": to_float(r[2]),
                "description": r[3],
            }
            for r in rows
        ]
        return jsonify(data)

    return with_db(run)


@app.route("/api/room-types", methods=["POST"])
def api_add_room_type():
    body = request.get_json(force=True)
    name = (body.get("type_name") or "").strip()
    desc = (body.get("description") or "").strip()
    try:
        price = float(body.get("price_per_night", 0))
    except (TypeError, ValueError):
        return jsonify({"error": "Nightly rate must be a valid number."}), 400

    if not name or price <= 0:
        return jsonify({"error": "Type name is required and nightly rate must be greater than 0."}), 400

    def run(conn):
        add_room_type(conn, name, price, desc)
        return jsonify({"message": "Room category created."}), 201

    return with_db(run)


@app.route("/api/room-types/<int:room_type_id>", methods=["PUT"])
def api_update_room_type(room_type_id):
    body = request.get_json(force=True)
    name = (body.get("type_name") or "").strip()
    desc = (body.get("description") or "").strip()
    try:
        price = float(body.get("price_per_night", 0))
    except (TypeError, ValueError):
        return jsonify({"error": "Nightly rate must be a valid number."}), 400

    if not name or price <= 0:
        return jsonify({"error": "Type name is required and nightly rate must be greater than 0."}), 400

    def run(conn):
        updated = update_room_type(conn, room_type_id, name, price, desc)
        if not updated:
            return jsonify({"error": "Room category not found."}), 404
        return jsonify({"message": "Room category updated."})

    return with_db(run)


@app.route("/api/room-types/<int:room_type_id>", methods=["DELETE"])
def api_delete_room_type(room_type_id):
    def run(conn):
        deleted = delete_room_type(conn, room_type_id)
        if not deleted:
            return jsonify({"error": "Room category not found."}), 404
        return jsonify({"message": "Room category deleted."})

    return with_db(run)


# =============================================================================
# 3. ROOMS ENDPOINTS (JOIN WITH ROOM_TYPES + FILTERING)
# =============================================================================
@app.route("/api/rooms", methods=["GET"])
def api_get_rooms():
    status = request.args.get("status", "All")
    room_type = request.args.get("type", "All")
    search = request.args.get("search", "")

    def run(conn):
        rows = get_rooms(conn, status, room_type, search)
        data = [
            {
                "room_id": r[0],
                "room_number": r[1],
                "type_name": r[2],
                "price_per_night": to_float(r[3]),
                "floor_number": r[4],
                "status": r[5],
                "room_type_id": r[6],
            }
            for r in rows
        ]
        return jsonify(data)

    return with_db(run)


@app.route("/api/rooms", methods=["POST"])
def api_add_room():
    body = request.get_json(force=True)
    room_num = (body.get("room_number") or "").strip()
    status = (body.get("status") or "Available").strip()
    try:
        type_id = int(body.get("room_type_id"))
        floor_num = int(body.get("floor_number"))
    except (TypeError, ValueError):
        return jsonify({"error": "Room category and floor number must be valid numbers."}), 400

    if not room_num or floor_num < 0 or status not in ("Available", "Maintenance"):
        return jsonify({"error": "Valid room number, non-negative floor, and status are required."}), 400

    def run(conn):
        add_room(conn, room_num, type_id, floor_num, status)
        return jsonify({"message": f"Room {room_num} added to inventory."}), 201

    return with_db(run)


@app.route("/api/rooms/<int:room_id>", methods=["PUT"])
def api_update_room(room_id):
    body = request.get_json(force=True)
    room_num = (body.get("room_number") or "").strip()
    status = (body.get("status") or "Available").strip()
    try:
        type_id = int(body.get("room_type_id"))
        floor_num = int(body.get("floor_number"))
    except (TypeError, ValueError):
        return jsonify({"error": "Room category and floor number must be valid numbers."}), 400

    if not room_num or floor_num < 0 or status not in ("Available", "Maintenance"):
        return jsonify({"error": "Valid room number, non-negative floor, and status are required."}), 400

    def run(conn):
        updated = update_room(conn, room_id, room_num, type_id, floor_num, status)
        if not updated:
            return jsonify({"error": "Room not found."}), 404
        return jsonify({"message": f"Room {room_num} updated."})

    return with_db(run)


@app.route("/api/rooms/<int:room_id>", methods=["DELETE"])
def api_delete_room(room_id):
    def run(conn):
        deleted = delete_room(conn, room_id)
        if not deleted:
            return jsonify({"error": "Room not found."}), 404
        return jsonify({"message": "Room removed from inventory."})

    return with_db(run)


# =============================================================================
# 4. EMPLOYEES ENDPOINTS
# =============================================================================
@app.route("/api/employees", methods=["GET"])
def api_get_employees():
    search = request.args.get("search", "")

    def run(conn):
        rows = get_employees(conn, search)
        data = [
            {
                "employee_id": r[0],
                "first_name": r[1],
                "last_name": r[2],
                "email": r[3],
                "position": r[4],
            }
            for r in rows
        ]
        return jsonify(data)

    return with_db(run)


@app.route("/api/employees", methods=["POST"])
def api_add_employee():
    body = request.get_json(force=True)
    first = (body.get("first_name") or "").strip()
    last = (body.get("last_name") or "").strip()
    email = (body.get("email") or "").strip()
    pos = (body.get("position") or "").strip()

    if not first or not last or not email or not pos:
        return jsonify({"error": "All staff fields (first name, last name, email, role) are required."}), 400
    if "@" not in email or "." not in email.split("@")[-1]:
        return jsonify({"error": "Please enter a valid staff email address."}), 400

    def run(conn):
        add_employee(conn, first, last, email, pos)
        return jsonify({"message": "Staff member added."}), 201

    return with_db(run)


@app.route("/api/employees/<int:employee_id>", methods=["PUT"])
def api_update_employee(employee_id):
    body = request.get_json(force=True)
    first = (body.get("first_name") or "").strip()
    last = (body.get("last_name") or "").strip()
    email = (body.get("email") or "").strip()
    pos = (body.get("position") or "").strip()

    if not first or not last or not email or not pos:
        return jsonify({"error": "All staff fields are required."}), 400
    if "@" not in email or "." not in email.split("@")[-1]:
        return jsonify({"error": "Please enter a valid staff email address."}), 400

    def run(conn):
        updated = update_employee(conn, employee_id, first, last, email, pos)
        if not updated:
            return jsonify({"error": "Staff member not found."}), 404
        return jsonify({"message": "Staff member updated."})

    return with_db(run)


@app.route("/api/employees/<int:employee_id>", methods=["DELETE"])
def api_delete_employee(employee_id):
    def run(conn):
        deleted = delete_employee(conn, employee_id)
        if not deleted:
            return jsonify({"error": "Staff member not found."}), 404
        return jsonify({"message": "Staff member deleted."})

    return with_db(run)


# =============================================================================
# 5. RESERVATIONS ENDPOINTS (5-TABLE JOIN + OVERLAP VALIDATION)
# =============================================================================
@app.route("/api/reservations", methods=["GET"])
def api_get_reservations():
    status = request.args.get("status", "All")
    search = request.args.get("search", "")

    def run(conn):
        rows = get_reservations(conn, status, search)
        data = [
            {
                "reservation_id": r[0],
                "customer_name": r[1],
                "room_number": r[2],
                "type_name": r[3],
                "employee_name": r[4],
                "check_in": str(r[5]),
                "check_out": str(r[6]),
                "total_price": to_float(r[7]),
                "status": r[8],
                "customer_id": r[9],
                "room_id": r[10],
                "employee_id": r[11],
            }
            for r in rows
        ]
        return jsonify(data)

    return with_db(run)


def parse_and_validate_reservation(conn, body, exclude_id=None):
    try:
        customer_id = int(body.get("customer_id"))
        room_id = int(body.get("room_id"))
        employee_id = int(body.get("employee_id")) if body.get("employee_id") else None
    except (TypeError, ValueError):
        return None, ("Please select a valid guest, room, and staff member.", 400)

    try:
        check_in = datetime.date.fromisoformat((body.get("check_in") or "").strip())
        check_out = datetime.date.fromisoformat((body.get("check_out") or "").strip())
    except ValueError:
        return None, ("Check-in and Check-out dates must be valid YYYY-MM-DD dates.", 400)

    if check_out <= check_in:
        return None, ("Check-out date must be after Check-in date.", 400)

    status = (body.get("status") or "Confirmed").strip()
    if status not in ("Pending", "Confirmed", "Cancelled", "Completed"):
        return None, ("Invalid reservation status.", 400)

    # Check if room is under maintenance or has overlapping active dates
    if status in ("Pending", "Confirmed"):
        with conn.cursor() as cur:
            cur.execute("SELECT room_number, status FROM Rooms WHERE room_id = %s", (room_id,))
            room_row = cur.fetchone()
            if not room_row:
                return None, ("Selected room does not exist.", 404)
            if room_row[1] == "Maintenance":
                return None, (f"Room {room_row[0]} is currently in Maintenance and cannot be booked.", 400)

        if has_overlapping_reservation(conn, room_id, check_in, check_out, exclude_id):
            return None, ("This room already has an active reservation overlapping those dates.", 409)

    return (customer_id, room_id, employee_id, check_in, check_out, status), None


@app.route("/api/reservations", methods=["POST"])
def api_add_reservation():
    body = request.get_json(force=True)

    def run(conn):
        parsed, err = parse_and_validate_reservation(conn, body)
        if err:
            return jsonify({"error": err[0]}), err[1]
        add_reservation(conn, *parsed)
        return jsonify({"message": "Reservation booked."}), 201

    return with_db(run)


@app.route("/api/reservations/<int:reservation_id>", methods=["PUT"])
def api_update_reservation(reservation_id):
    body = request.get_json(force=True)

    def run(conn):
        parsed, err = parse_and_validate_reservation(conn, body, exclude_id=reservation_id)
        if err:
            return jsonify({"error": err[0]}), err[1]
        updated = update_reservation(conn, reservation_id, *parsed)
        if not updated:
            return jsonify({"error": "Reservation not found."}), 404
        return jsonify({"message": f"Reservation #{reservation_id} updated."})

    return with_db(run)


@app.route("/api/reservations/<int:reservation_id>", methods=["DELETE"])
def api_delete_reservation(reservation_id):
    def run(conn):
        deleted = delete_reservation(conn, reservation_id)
        if not deleted:
            return jsonify({"error": "Reservation not found."}), 404
        return jsonify({"message": f"Reservation #{reservation_id} deleted."})

    return with_db(run)


# =============================================================================
# 6. PAYMENTS ENDPOINTS (4-TABLE JOIN + METHOD FILTER)
# =============================================================================
@app.route("/api/payments", methods=["GET"])
def api_get_payments():
    method = request.args.get("method", "All")

    def run(conn):
        rows = get_payments(conn, method)
        data = [
            {
                "payment_id": r[0],
                "reservation_id": r[1],
                "customer_name": r[2],
                "room_number": r[3],
                "amount": to_float(r[4]),
                "payment_date": str(r[5]),
                "payment_method": r[6],
            }
            for r in rows
        ]
        return jsonify(data)

    return with_db(run)


@app.route("/api/payments", methods=["POST"])
def api_add_payment():
    body = request.get_json(force=True)
    try:
        res_id = int(body.get("reservation_id"))
        amount = float(body.get("amount"))
        pay_date = datetime.date.fromisoformat((body.get("payment_date") or "").strip())
    except (TypeError, ValueError):
        return jsonify({"error": "Valid reservation, positive amount, and YYYY-MM-DD date are required."}), 400

    method = (body.get("payment_method") or "").strip()
    if amount <= 0 or method not in ("Cash", "Card", "Bank Transfer"):
        return jsonify({"error": "Amount must be greater than 0 and payment method must be Cash, Card, or Bank Transfer."}), 400

    def run(conn):
        add_payment(conn, res_id, amount, pay_date, method)
        return jsonify({"message": "Payment recorded in folio."}), 201

    return with_db(run)


@app.route("/api/payments/<int:payment_id>", methods=["PUT"])
def api_update_payment(payment_id):
    body = request.get_json(force=True)
    try:
        res_id = int(body.get("reservation_id"))
        amount = float(body.get("amount"))
        pay_date = datetime.date.fromisoformat((body.get("payment_date") or "").strip())
    except (TypeError, ValueError):
        return jsonify({"error": "Valid reservation, positive amount, and YYYY-MM-DD date are required."}), 400

    method = (body.get("payment_method") or "").strip()
    if amount <= 0 or method not in ("Cash", "Card", "Bank Transfer"):
        return jsonify({"error": "Amount must be greater than 0 and payment method must be valid."}), 400

    def run(conn):
        updated = update_payment(conn, payment_id, res_id, amount, pay_date, method)
        if not updated:
            return jsonify({"error": "Payment record not found."}), 404
        return jsonify({"message": f"Payment #{payment_id} updated."})

    return with_db(run)


@app.route("/api/payments/<int:payment_id>", methods=["DELETE"])
def api_delete_payment(payment_id):
    def run(conn):
        deleted = delete_payment(conn, payment_id)
        if not deleted:
            return jsonify({"error": "Payment record not found."}), 404
        return jsonify({"message": f"Payment #{payment_id} deleted."})

    return with_db(run)


# =============================================================================
# 7. SUMMARY & AGGREGATE REPORTS ENDPOINT (COUNT, SUM, AVG + GROUP BY)
# =============================================================================
@app.route("/api/reports", methods=["GET"])
def api_get_reports():
    def run(conn):
        stats = get_overview_stats(conn)
        by_type = get_revenue_by_room_type(conn)
        by_method = get_payments_by_method(conn)
        by_status = get_reservations_by_status(conn)

        return jsonify(
            {
                "overview": {
                    "total_customers": stats["total_customers"],
                    "available_rooms": stats["available_rooms"],
                    "active_reservations": stats["active_reservations"],
                    "total_revenue": to_float(stats["total_revenue"]),
                    "avg_payment": to_float(stats["avg_payment"]),
                },
                "revenue_by_room_type": [
                    {
                        "type_name": r[0],
                        "price_per_night": to_float(r[1]),
                        "total_bookings": r[2],
                        "total_revenue": to_float(r[3]),
                        "avg_payment": to_float(r[4]),
                    }
                    for r in by_type
                ],
                "payments_by_method": [
                    {
                        "payment_method": r[0],
                        "payment_count": r[1],
                        "total_collected": to_float(r[2]),
                        "average_amount": to_float(r[3]),
                    }
                    for r in by_method
                ],
                "reservations_by_status": [
                    {"status": r[0], "reservation_count": r[1]} for r in by_status
                ],
            }
        )

    return with_db(run)


def launch_desktop_window(url="http://127.0.0.1:5050"):
    """Open the HTML/CSS/JS GUI inside a chromeless native desktop window (Edge --app mode)."""
    edge_paths = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    ]
    for browser_exe in edge_paths:
        if os.path.exists(browser_exe):
            subprocess.Popen(
                [browser_exe, f"--app={url}", "--window-size=1360,860"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            return
    webbrowser.open(url)


if __name__ == "__main__":
    test_conn = get_connection()
    if test_conn:
        print("Database connected successfully! (PostgreSQL: hotel_management)")
        test_conn.close()
    port = 5050
    url = f"http://127.0.0.1:{port}"
    print(f"Starting Blue Ocean Hotel Desktop Application at {url} ...")
    if os.environ.get("NO_DESKTOP_WINDOW") != "1":
        threading.Timer(0.9, launch_desktop_window, args=(url,)).start()
    app.run(host="127.0.0.1", port=port, debug=False)
>>>>>>> 07c5025ce5bf5b10cd768b540c16ebe0370c86e9
