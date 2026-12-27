# Blue Ocean Hotel — Front Desk & Reservation Ledger (COMP337 Part 2)

**Course:** COMP337 Database Management Systems  
**Team Members:** Conta Mucyo (24146637) & Tugume Timothy (24146253)  
**Technologies:** Python 3, Flask, Vanilla HTML5 / CSS3 / JavaScript (`fetch`), PostgreSQL, `psycopg` (v3)

---

## 1. Project Overview
This desktop database application manages reservations, rooms, tariffs, guests, payments, and management audit reports for **Blue Ocean Hotel**.

When you run `python main.py`, Python starts a local Flask bridge to PostgreSQL and automatically opens the **HTML/CSS/JS GUI inside a standalone native desktop window** (chromeless app mode — no browser tabs or URL bar).

---

## 2. Project File Structure (Easy to Explain & Defend)

```text
hotel-reservation/
├── database.sql          # Creates all 6 related tables & integrity constraints
├── sample_data.sql       # Inserts realistic sample data across all 6 tables
├── db_connection.py      # PostgreSQL connection helper (psycopg)
├── customers.py          # Customers CRUD + parameterized ILIKE search
├── rooms.py              # Room_Types & Rooms CRUD + JOIN + status/type filters
├── employees.py          # Employees CRUD + parameterized search
├── reservations.py       # 5-table JOIN, double-booking overlap check, CRUD
├── payments.py           # 4-table JOIN, payment method filter, CRUD
├── reports.py            # SQL COUNT, SUM, AVG + GROUP BY audit queries
├── main.py               # Flask JSON API + standalone desktop window launcher
├── templates/
│   └── index.html        # Semantic HTML layout (7 operational panels)
└── static/
    ├── style.css         # Custom Coastal Concierge Ledger design system
    └── app.js            # Plain vanilla JS (fetch, DOM updates, form handling)
```

---

## 3. How to Set Up and Run

### Step 1: Ensure Required Python Packages Are Installed
```powershell
pip install psycopg[binary] flask
```

### Step 2: Create Tables & Load Sample Data (if resetting DB)
Verify your PostgreSQL credentials in `db_connection.py`, then run `database.sql` followed by `sample_data.sql` in **pgAdmin** or via `psql`:
```powershell
psql -U postgres -d hotel_management -f database.sql
psql -U postgres -d hotel_management -f sample_data.sql
```

### Step 3: Launch the Desktop Application
```powershell
cd D:\Course\hotel_reversation_project\hotel-reservation
python main.py
```
This opens the **Blue Ocean Front Desk** desktop window automatically (and is also accessible at `http://127.0.0.1:5050`).

---

## 4. How Every COMP337 Part 2 Requirement Is Satisfied

1. **Desktop GUI & Navigation (Task 1):** Standalone desktop window (`Edge --app`) with a clear 7-section left navigation rail, live KPI ledger strip, interactive **Room Key Rack**, data tables, and side-by-side record forms.
2. **Full CRUD (Task 2):** `INSERT` (`POST`), `SELECT` (`GET`), `UPDATE` (`PUT`), and `DELETE` (`DELETE`) work across all 6 tables (`Reservations`, `Rooms`, `Customers`, `Payments`, `Room_Types`, `Employees`) and commit directly to PostgreSQL.
3. **Parameterized Search & Filtering (Task 3):** Every SQL statement in `customers.py`, `rooms.py`, `employees.py`, `reservations.py`, and `payments.py` uses `%s` placeholders to prevent SQL injection.
4. **Multi-Table JOINs (Task 4):**
   - `Reservations`: 5-table `JOIN` (`Reservations` + `Customers` + `Rooms` + `Room_Types` + `Employees`) computing `(check_out - check_in) * price_per_night`.
   - `Room Rack`: 2-table `JOIN` (`Rooms` + `Room_Types`).
   - `Folio Payments`: 4-table `JOIN` (`Payments` + `Reservations` + `Customers` + `Rooms`).
5. **Aggregate & `GROUP BY` Reports (Task 5):** `07 Audit Reports` displays `SUM`, `AVG`, and `COUNT` tiles plus 3 `GROUP BY` tables (Revenue by Room Category, Settlement Breakdown by Payment Method, and Stay Pipeline by Status).
6. **Input Validation, Error Handling & Resource Cleanup (Task 6):**
   - Validates required fields, email format, positive amounts, `check_out > check_in`, room maintenance status, and overlapping booking dates.
   - Catches `psycopg.errors.UniqueViolation`, `ForeignKeyViolation`, and `CheckViolation`, calls `connection.rollback()`, and displays a clear red alert banner in the UI.
   - `with_db()` in `main.py` guarantees `conn.close()` in a `finally:` block after every request, and `with connection.cursor() as cursor:` closes every cursor automatically.
