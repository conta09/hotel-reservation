// ============================================================
// Hotel Management System — script.js (Reports removed)
// ============================================================

const $ = (id) => document.getElementById(id);

// ============================================================
// CUSTOMERS
// ============================================================

async function loadCustomers(search = "") {
    const table = $("customerTable");
    if (!table) return;

    try {
        const response = await fetch(
            `/api/customers?search=${encodeURIComponent(search)}`
        );
        const customers = await response.json();
        if (!response.ok) throw new Error(customers.error || "Failed to load customers");

        table.innerHTML = "";

        customers.forEach((customer) => {
            const row = document.createElement("tr");

            let values;
            if (Array.isArray(customer)) {
                values = customer;
            } else {
                values = [
                    customer.id ?? customer.customer_id ?? "",
                    customer.first_name ?? "",
                    customer.last_name ?? "",
                    customer.email ?? "",
                    customer.phone ?? ""
                ];
            }

            values.forEach((value) => {
                const cell = document.createElement("td");
                cell.textContent = value ?? "";
                row.appendChild(cell);
            });

            const actions = document.createElement("td");

            const editButton = document.createElement("button");
            editButton.textContent = "Edit";
            editButton.className = "btn-edit";
            editButton.onclick = () => editCustomer(values);
            actions.appendChild(editButton);

            const deleteButton = document.createElement("button");
            deleteButton.textContent = "Delete";
            deleteButton.className = "btn-delete";
            deleteButton.onclick = () => removeCustomer(values[0]);
            actions.appendChild(deleteButton);

            row.appendChild(actions);
            table.appendChild(row);
        });
    } catch (error) {
        console.error("loadCustomers:", error);
        alert(error.message);
    }
}

// ADD CUSTOMER
function initCustomerForm() {
    const form = $("customerForm");
    if (!form) return;

    form.addEventListener("submit", async function (event) {
        event.preventDefault();

        const customer = {
            first_name: $("first_name").value.trim(),
            last_name: $("last_name").value.trim(),
            email: $("email").value.trim(),
            phone: $("phone").value.trim()
        };

        try {
            const response = await fetch("/api/customers", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(customer)
            });

            const result = await response.json();
            if (!response.ok) throw new Error(result.error || "Failed to add customer");

            alert(result.message || "Customer added");
            form.reset();
            loadCustomers();
            loadCustomerCount();
        } catch (error) {
            console.error("addCustomer:", error);
            alert(error.message);
        }
    });
}

// UPDATE CUSTOMER
async function editCustomer(customer) {
    const first_name = prompt("First name:", customer[1]);
    if (first_name === null) return;
    const last_name = prompt("Last name:", customer[2]);
    if (last_name === null) return;
    const email = prompt("Email:", customer[3]);
    if (email === null) return;
    const phone = prompt("Phone:", customer[4]);
    if (phone === null) return;

    const updatedCustomer = { first_name, last_name, email, phone };

    try {
        const response = await fetch(`/api/customers/${customer[0]}`, {
            method: "PUT",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(updatedCustomer)
        });

        const result = await response.json();
        if (!response.ok) throw new Error(result.error || "Failed to update customer");

        alert(result.message || "Customer updated");
        loadCustomers();
    } catch (error) {
        console.error("editCustomer:", error);
        alert(error.message);
    }
}

// DELETE CUSTOMER
async function removeCustomer(customerId) {
    if (!confirm("Are you sure you want to delete this customer?")) return;

    try {
        const response = await fetch(`/api/customers/${customerId}`, {
            method: "DELETE"
        });

        const result = await response.json();
        if (!response.ok) throw new Error(result.error || "Failed to delete customer");

        alert(result.message || "Customer deleted");
        loadCustomers();
        loadCustomerCount();
    } catch (error) {
        console.error("removeCustomer:", error);
        alert(error.message);
    }
}

// DASHBOARD CUSTOMER COUNT
async function loadCustomerCount() {
    try {
        const response = await fetch("/api/reports/customer-count");
        const result = await response.json();
        if (!response.ok) throw new Error(result.error || "Failed to load count");

        const el = $("customerCount");
        if (el) el.textContent = result.total_customers ?? 0;
    } catch (error) {
        console.error("loadCustomerCount:", error);
    }
}

// ============================================================
// ROOMS
// ============================================================

async function loadRooms() {
    const table = $("roomTable");
    if (!table) return;

    const search = $("roomSearch")?.value || "";

    try {
        const response = await fetch(
            `/api/rooms?search=${encodeURIComponent(search)}`
        );
        const rooms = await response.json();
        if (!response.ok) throw new Error(rooms.error || "Failed to load rooms");

        table.innerHTML = "";
        rooms.forEach((room) => {
            const row = document.createElement("tr");

            const values = Array.isArray(room)
                ? room
                : [
                      room.id ?? room.room_id ?? "",
                      room.room_number ?? "",
                      room.room_type ?? "",
                      room.price ?? "",
                      room.status ?? room.room_status ?? ""
                  ];

            values.forEach((v) => {
                const td = document.createElement("td");
                td.textContent = v ?? "";
                row.appendChild(td);
            });

            const actions = document.createElement("td");
            const del = document.createElement("button");
            del.textContent = "Delete";
            del.className = "btn-delete";
            del.onclick = () => removeRoom(values[0]);
            actions.appendChild(del);
            row.appendChild(actions);

            table.appendChild(row);
        });
    } catch (error) {
        console.error("loadRooms:", error);
    }
}

function initRoomForm() {
    const form = $("roomForm");
    if (!form) return;

    form.addEventListener("submit", async function (event) {
        event.preventDefault();

        const room = {
            room_number: $("room_number").value.trim(),
            room_type: $("room_type").value,
            price: parseFloat($("room_price").value),
            status: $("room_status").value
        };

        try {
            const response = await fetch("/api/rooms", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(room)
            });
            const result = await response.json();
            if (!response.ok) throw new Error(result.error || "Failed to add room");

            alert(result.message || "Room added");
            form.reset();
            loadRooms();
            loadRoomCount();
        } catch (error) {
            console.error("addRoom:", error);
            alert(error.message);
        }
    });
}

async function removeRoom(roomId) {
    if (!confirm("Delete this room?")) return;
    try {
        const response = await fetch(`/api/rooms/${roomId}`, { method: "DELETE" });
        const result = await response.json();
        if (!response.ok) throw new Error(result.error || "Failed to delete room");
        alert(result.message || "Room deleted");
        loadRooms();
        loadRoomCount();
    } catch (error) {
        console.error("removeRoom:", error);
        alert(error.message);
    }
}

async function loadRoomCount() {
    try {
        const response = await fetch("/api/reports/room-count");
        const result = await response.json();
        if (!response.ok) throw new Error(result.error);

        const el = $("roomCount");
        if (el) el.textContent = result.total_rooms ?? 0;
    } catch (error) {
        console.error("loadRoomCount:", error);
    }
}

// ============================================================
// RESERVATIONS
// ============================================================

async function loadReservations() {
    const table = $("reservationTable");
    if (!table) return;

    const search = $("reservationSearch")?.value || "";

    try {
        const response = await fetch(
            `/api/reservations?search=${encodeURIComponent(search)}`
        );
        const reservations = await response.json();
        if (!response.ok) throw new Error(reservations.error || "Failed to load reservations");

        table.innerHTML = "";
        reservations.forEach((r) => {
            const row = document.createElement("tr");

            const values = Array.isArray(r)
                ? r
                : [
                      r.id ?? r.reservation_id ?? "",
                      r.customer ?? r.customer_name ?? r.customer_id ?? "",
                      r.room ?? r.room_number ?? r.room_id ?? "",
                      r.check_in ?? "",
                      r.check_out ?? ""
                  ];

            values.forEach((v) => {
                const td = document.createElement("td");
                td.textContent = v ?? "";
                row.appendChild(td);
            });

            const actions = document.createElement("td");
            const del = document.createElement("button");
            del.textContent = "Delete";
            del.className = "btn-delete";
            del.onclick = () => removeReservation(values[0]);
            actions.appendChild(del);
            row.appendChild(actions);

            table.appendChild(row);
        });
    } catch (error) {
        console.error("loadReservations:", error);
    }
}

function initReservationForm() {
    const form = $("reservationForm");
    if (!form) return;

    form.addEventListener("submit", async function (event) {
        event.preventDefault();

        const reservation = {
            customer_id: parseInt($("reservation_customer").value, 10),
            room_id: parseInt($("reservation_room").value, 10),
            check_in: $("check_in").value,
            check_out: $("check_out").value
        };

        try {
            const response = await fetch("/api/reservations", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(reservation)
            });
            const result = await response.json();
            if (!response.ok) throw new Error(result.error || "Failed to create reservation");

            alert(result.message || "Reservation created");
            form.reset();
            loadReservations();
            loadReservationCount();
        } catch (error) {
            console.error("createReservation:", error);
            alert(error.message);
        }
    });
}

async function removeReservation(id) {
    if (!confirm("Delete this reservation?")) return;
    try {
        const response = await fetch(`/api/reservations/${id}`, { method: "DELETE" });
        const result = await response.json();
        if (!response.ok) throw new Error(result.error || "Failed to delete reservation");
        alert(result.message || "Reservation deleted");
        loadReservations();
        loadReservationCount();
    } catch (error) {
        console.error("removeReservation:", error);
        alert(error.message);
    }
}

async function loadReservationCount() {
    try {
        const response = await fetch("/api/reports/reservation-count");
        const result = await response.json();
        if (!response.ok) throw new Error(result.error);

        const el = $("reservationCount");
        if (el) el.textContent = result.total_reservations ?? 0;
    } catch (error) {
        console.error("loadReservationCount:", error);
    }
}

// ============================================================
// SECTION SWITCHING (nav)
// ============================================================

function showSection(sectionId) {
    const sections = document.querySelectorAll("main section");
    sections.forEach((s) => {
        s.hidden = s.id !== sectionId;
    });

    if (sectionId === "customers") loadCustomers();
    if (sectionId === "rooms") loadRooms();
    if (sectionId === "reservations") loadReservations();
}

// ============================================================
// INIT
// ============================================================

document.addEventListener("DOMContentLoaded", function () {
    initCustomerForm();
    initRoomForm();
    initReservationForm();

    const searchInput = $("searchInput");
    if (searchInput) {
        searchInput.addEventListener("input", function () {
            loadCustomers(this.value);
        });
    }

    loadCustomers();
    loadCustomerCount();
});