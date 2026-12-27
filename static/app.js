/* ==========================================================================
   Blue Ocean Hotel — Front Desk Frontend Logic (Plain Vanilla JavaScript)
   Connects HTML forms & tables to Python Flask + PostgreSQL API endpoints.
   ========================================================================== */

const PAGE_TITLES = {
  reservations: {
    kicker: "01 / FIVE-TABLE RELATIONAL JOIN",
    title: "Reservation Ledger",
  },
  rooms: {
    kicker: "02 / ROOMS JOIN ROOM_TYPES",
    title: "Room Key Rack & Inventory",
  },
  customers: {
    kicker: "03 / PARAMETERIZED ILIKE SEARCH",
    title: "Guest Directory",
  },
  payments: {
    kicker: "04 / FOUR-TABLE FOLIO JOIN",
    title: "Folio Payments & Receipts",
  },
  "room-types": {
    kicker: "05 / TARIFF SCHEDULE",
    title: "Room Categories & Nightly Rates",
  },
  employees: {
    kicker: "06 / HOTEL PERSONNEL",
    title: "Front Desk & Staff Roster",
  },
  reports: {
    kicker: "07 / SQL AGGREGATES (COUNT, SUM, AVG + GROUP BY)",
    title: "Management Audit Reports",
  },
};

// Cached dropdown lists so forms stay synchronized across tabs
let cachedCustomers = [];
let cachedRooms = [];
let cachedRoomTypes = [];
let cachedEmployees = [];
let cachedReservations = [];

// ============================================================================
// HELPER FUNCTIONS
// ============================================================================
function $(id) {
  return document.getElementById(id);
}

function escapeHtml(value) {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function formatMoney(amount) {
  return "$" + Number(amount || 0).toFixed(2);
}

function statusBadge(status) {
  const cls = "badge-" + String(status || "").toLowerCase().replace(/\s+/g, "-");
  return `<span class="badge ${cls}">${escapeHtml(status)}</span>`;
}

function todayIso(offsetDays = 0) {
  const d = new Date();
  d.setDate(d.getDate() + offsetDays);
  return d.toISOString().slice(0, 10);
}

function showNotice(message, isError = false) {
  const banner = $("notice-banner");
  $("notice-title").textContent = isError ? "Action Rejected —" : "Database Updated —";
  $("notice-message").textContent = message;
  banner.className = "notice-banner " + (isError ? "is-error" : "is-success");
  banner.hidden = false;
}

function hideNotice() {
  $("notice-banner").hidden = true;
}

async function apiRequest(url, method = "GET", payload = null) {
  const options = { method, headers: {} };
  if (payload !== null) {
    options.headers["Content-Type"] = "application/json";
    options.body = JSON.stringify(payload);
  }

  const response = await fetch(url, options);
  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.error || "Database request failed.");
  }
  return data;
}

// ============================================================================
// NAVIGATION TABS
// ============================================================================
function setupTabs() {
  const buttons = document.querySelectorAll(".nav-btn");
  buttons.forEach((btn) => {
    btn.addEventListener("click", () => {
      const tab = btn.dataset.tab;
      buttons.forEach((b) => b.classList.toggle("active", b === btn));
      document.querySelectorAll(".tab-panel").forEach((panel) => {
        panel.classList.toggle("active", panel.id === `panel-${tab}`);
      });

      const meta = PAGE_TITLES[tab];
      if (meta) {
        $("page-kicker").textContent = meta.kicker;
        $("page-title").textContent = meta.title;
      }
      hideNotice();
    });
  });

  $("notice-close").addEventListener("click", hideNotice);
}

// ============================================================================
// REFRESH ALL DATA
// ============================================================================
async function refreshAllData() {
  await Promise.all([
    loadRoomTypes(),
    loadCustomers(),
    loadEmployees(),
  ]);
  await loadRooms();
  await loadReservations();
  await loadPayments();
  await loadReports();
}

// ============================================================================
// 1. CUSTOMERS (GUEST DIRECTORY)
// ============================================================================
async function loadCustomers() {
  const search = $("cust-search").value.trim();
  const rows = await apiRequest(`/api/customers?search=${encodeURIComponent(search)}`);
  if (!search) {
    cachedCustomers = rows;
    populateCustomerDropdown();
  }

  $("cust-count").textContent = `${rows.length} guest${rows.length === 1 ? "" : "s"}`;
  const tbody = $("cust-tbody");

  if (rows.length === 0) {
    tbody.innerHTML = `<tr><td colspan="4" class="empty-state">No guests match your filter.</td></tr>`;
    return;
  }

  tbody.innerHTML = rows
    .map(
      (c) => `
      <tr data-id="${c.customer_id}">
        <td class="folio-id">#G-${c.customer_id}</td>
        <td class="cell-primary">${escapeHtml(c.first_name)} ${escapeHtml(c.last_name)}</td>
        <td>${escapeHtml(c.email)}</td>
        <td class="mono">${escapeHtml(c.phone || "—")}</td>
      </tr>`
    )
    .join("");

  tbody.querySelectorAll("tr[data-id]").forEach((tr) => {
    tr.addEventListener("click", () => {
      const guest = rows.find((item) => item.customer_id === Number(tr.dataset.id));
      if (!guest) return;
      tbody.querySelectorAll("tr").forEach((r) => r.classList.remove("selected"));
      tr.classList.add("selected");

      $("cust-id").value = guest.customer_id;
      $("cust-first").value = guest.first_name;
      $("cust-last").value = guest.last_name;
      $("cust-email").value = guest.email;
      $("cust-phone").value = guest.phone || "";

      $("cust-form-mode").textContent = `EDITING GUEST #G-${guest.customer_id}`;
      $("cust-save-btn").textContent = "Update Guest";
      $("cust-delete-btn").hidden = false;
    });
  });
}

function resetCustomerForm() {
  $("cust-form").reset();
  $("cust-id").value = "";
  $("cust-form-mode").textContent = "NEW GUEST";
  $("cust-save-btn").textContent = "Register Guest";
  $("cust-delete-btn").hidden = true;
  $("cust-tbody").querySelectorAll("tr").forEach((r) => r.classList.remove("selected"));
}

function bindCustomerEvents() {
  $("cust-search-btn").addEventListener("click", () => loadCustomers());
  $("cust-search").addEventListener("keydown", (e) => {
    if (e.key === "Enter") loadCustomers();
  });
  $("cust-reset-btn").addEventListener("click", () => {
    $("cust-search").value = "";
    loadCustomers();
  });
  $("cust-clear-btn").addEventListener("click", resetCustomerForm);

  $("cust-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const id = $("cust-id").value;
    const payload = {
      first_name: $("cust-first").value.trim(),
      last_name: $("cust-last").value.trim(),
      email: $("cust-email").value.trim(),
      phone: $("cust-phone").value.trim(),
    };

    try {
      const res = id
        ? await apiRequest(`/api/customers/${id}`, "PUT", payload)
        : await apiRequest("/api/customers", "POST", payload);
      showNotice(res.message, false);
      resetCustomerForm();
      await refreshAllData();
    } catch (err) {
      showNotice(err.message, true);
    }
  });

  $("cust-delete-btn").addEventListener("click", async () => {
    const id = $("cust-id").value;
    if (!id || !confirm("Delete this guest from PostgreSQL?")) return;
    try {
      const res = await apiRequest(`/api/customers/${id}`, "DELETE");
      showNotice(res.message, false);
      resetCustomerForm();
      await refreshAllData();
    } catch (err) {
      showNotice(err.message, true);
    }
  });
}

// ============================================================================
// 2. ROOM TYPES (TARIFFS & SUITES)
// ============================================================================
async function loadRoomTypes() {
  const rows = await apiRequest("/api/room-types");
  cachedRoomTypes = rows;
  populateRoomTypeDropdowns();

  $("rt-count").textContent = `${rows.length} categor${rows.length === 1 ? "y" : "ies"}`;
  const tbody = $("rt-tbody");

  tbody.innerHTML = rows
    .map(
      (rt) => `
      <tr data-id="${rt.room_type_id}">
        <td class="folio-id">#T-${rt.room_type_id}</td>
        <td class="cell-primary">${escapeHtml(rt.type_name)}</td>
        <td class="num">${formatMoney(rt.price_per_night)}</td>
        <td>${escapeHtml(rt.description || "—")}</td>
      </tr>`
    )
    .join("");

  tbody.querySelectorAll("tr[data-id]").forEach((tr) => {
    tr.addEventListener("click", () => {
      const rt = rows.find((item) => item.room_type_id === Number(tr.dataset.id));
      if (!rt) return;
      tbody.querySelectorAll("tr").forEach((r) => r.classList.remove("selected"));
      tr.classList.add("selected");

      $("rt-id").value = rt.room_type_id;
      $("rt-name").value = rt.type_name;
      $("rt-price").value = rt.price_per_night;
      $("rt-desc").value = rt.description;

      $("rt-form-mode").textContent = `EDITING CATEGORY #T-${rt.room_type_id}`;
      $("rt-save-btn").textContent = "Update Category";
      $("rt-delete-btn").hidden = false;
    });
  });
}

function resetRoomTypeForm() {
  $("rt-form").reset();
  $("rt-id").value = "";
  $("rt-form-mode").textContent = "NEW CATEGORY";
  $("rt-save-btn").textContent = "Save Category";
  $("rt-delete-btn").hidden = true;
  $("rt-tbody").querySelectorAll("tr").forEach((r) => r.classList.remove("selected"));
}

function bindRoomTypeEvents() {
  $("rt-clear-btn").addEventListener("click", resetRoomTypeForm);

  $("rt-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const id = $("rt-id").value;
    const payload = {
      type_name: $("rt-name").value.trim(),
      price_per_night: $("rt-price").value,
      description: $("rt-desc").value.trim(),
    };

    try {
      const res = id
        ? await apiRequest(`/api/room-types/${id}`, "PUT", payload)
        : await apiRequest("/api/room-types", "POST", payload);
      showNotice(res.message, false);
      resetRoomTypeForm();
      await refreshAllData();
    } catch (err) {
      showNotice(err.message, true);
    }
  });

  $("rt-delete-btn").addEventListener("click", async () => {
    const id = $("rt-id").value;
    if (!id || !confirm("Delete this room category?")) return;
    try {
      const res = await apiRequest(`/api/room-types/${id}`, "DELETE");
      showNotice(res.message, false);
      resetRoomTypeForm();
      await refreshAllData();
    } catch (err) {
      showNotice(err.message, true);
    }
  });
}

// ============================================================================
// 3. ROOMS (VISUAL KEY RACK + ROOM TABLE)
// ============================================================================
async function loadRooms() {
  const status = $("room-filter-status").value;
  const type = $("room-filter-type").value;
  const search = $("room-search").value.trim();

  const url = `/api/rooms?status=${encodeURIComponent(status)}&type=${encodeURIComponent(type)}&search=${encodeURIComponent(search)}`;
  const rows = await apiRequest(url);

  if (status === "All" && type === "All" && !search) {
    cachedRooms = rows;
    populateRoomDropdown();
  }

  $("room-count").textContent = `${rows.length} room${rows.length === 1 ? "" : "s"}`;

  // Render visual key fobs
  const rack = $("room-key-rack");
  rack.innerHTML = rows
    .map(
      (r) => `
      <div class="key-fob ${r.status === "Maintenance" ? "is-maintenance" : ""}" data-id="${r.room_id}">
        <div class="key-fob-top">
          <span class="key-fob-num">Key ${escapeHtml(r.room_number)}</span>
          <span class="key-fob-rate">${formatMoney(r.price_per_night)}</span>
        </div>
        <div class="key-fob-type">Fl. ${r.floor_number} &middot; ${escapeHtml(r.type_name)}</div>
      </div>`
    )
    .join("");

  // Render ledger table
  const tbody = $("room-tbody");
  if (rows.length === 0) {
    tbody.innerHTML = `<tr><td colspan="6" class="empty-state">No rooms match your filter criteria.</td></tr>`;
    return;
  }

  tbody.innerHTML = rows
    .map(
      (r) => `
      <tr data-id="${r.room_id}">
        <td class="folio-id">#R-${r.room_id}</td>
        <td class="cell-primary mono">Room ${escapeHtml(r.room_number)}</td>
        <td>${escapeHtml(r.type_name)}</td>
        <td class="num">${formatMoney(r.price_per_night)}</td>
        <td>Floor ${r.floor_number}</td>
        <td>${statusBadge(r.status)}</td>
      </tr>`
    )
    .join("");

  function selectRoomById(roomId) {
    const room = rows.find((item) => item.room_id === roomId);
    if (!room) return;

    tbody.querySelectorAll("tr").forEach((tr) => tr.classList.toggle("selected", Number(tr.dataset.id) === roomId));
    rack.querySelectorAll(".key-fob").forEach((fob) => fob.classList.toggle("selected", Number(fob.dataset.id) === roomId));

    $("room-id").value = room.room_id;
    $("room-number").value = room.room_number;
    $("room-floor").value = room.floor_number;
    $("room-type-select").value = room.room_type_id;
    $("room-status").value = room.status;

    $("room-form-mode").textContent = `EDITING ROOM ${room.room_number}`;
    $("room-save-btn").textContent = "Update Room";
    $("room-delete-btn").hidden = false;
  }

  tbody.querySelectorAll("tr[data-id]").forEach((tr) => {
    tr.addEventListener("click", () => selectRoomById(Number(tr.dataset.id)));
  });
  rack.querySelectorAll(".key-fob[data-id]").forEach((fob) => {
    fob.addEventListener("click", () => selectRoomById(Number(fob.dataset.id)));
  });
}

function resetRoomForm() {
  $("room-form").reset();
  $("room-id").value = "";
  $("room-form-mode").textContent = "NEW KEY";
  $("room-save-btn").textContent = "Add Room";
  $("room-delete-btn").hidden = true;
  $("room-tbody").querySelectorAll("tr").forEach((r) => r.classList.remove("selected"));
  $("room-key-rack").querySelectorAll(".key-fob").forEach((f) => f.classList.remove("selected"));
}

function bindRoomEvents() {
  $("room-filter-btn").addEventListener("click", () => loadRooms());
  $("room-reset-btn").addEventListener("click", () => {
    $("room-search").value = "";
    $("room-filter-status").value = "All";
    $("room-filter-type").value = "All";
    loadRooms();
  });
  $("room-clear-btn").addEventListener("click", resetRoomForm);

  $("room-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const id = $("room-id").value;
    const payload = {
      room_number: $("room-number").value.trim(),
      floor_number: $("room-floor").value,
      room_type_id: $("room-type-select").value,
      status: $("room-status").value,
    };

    try {
      const res = id
        ? await apiRequest(`/api/rooms/${id}`, "PUT", payload)
        : await apiRequest("/api/rooms", "POST", payload);
      showNotice(res.message, false);
      resetRoomForm();
      await refreshAllData();
    } catch (err) {
      showNotice(err.message, true);
    }
  });

  $("room-delete-btn").addEventListener("click", async () => {
    const id = $("room-id").value;
    if (!id || !confirm("Delete this room from inventory?")) return;
    try {
      const res = await apiRequest(`/api/rooms/${id}`, "DELETE");
      showNotice(res.message, false);
      resetRoomForm();
      await refreshAllData();
    } catch (err) {
      showNotice(err.message, true);
    }
  });
}

// ============================================================================
// 4. EMPLOYEES (STAFF ROSTER)
// ============================================================================
async function loadEmployees() {
  const search = $("emp-search").value.trim();
  const rows = await apiRequest(`/api/employees?search=${encodeURIComponent(search)}`);
  if (!search) {
    cachedEmployees = rows;
    populateEmployeeDropdown();
  }

  $("emp-count").textContent = `${rows.length} staff`;
  const tbody = $("emp-tbody");

  if (rows.length === 0) {
    tbody.innerHTML = `<tr><td colspan="4" class="empty-state">No staff members found.</td></tr>`;
    return;
  }

  tbody.innerHTML = rows
    .map(
      (emp) => `
      <tr data-id="${emp.employee_id}">
        <td class="folio-id">#S-${emp.employee_id}</td>
        <td class="cell-primary">${escapeHtml(emp.first_name)} ${escapeHtml(emp.last_name)}</td>
        <td>${escapeHtml(emp.email)}</td>
        <td>${escapeHtml(emp.position)}</td>
      </tr>`
    )
    .join("");

  tbody.querySelectorAll("tr[data-id]").forEach((tr) => {
    tr.addEventListener("click", () => {
      const emp = rows.find((item) => item.employee_id === Number(tr.dataset.id));
      if (!emp) return;
      tbody.querySelectorAll("tr").forEach((r) => r.classList.remove("selected"));
      tr.classList.add("selected");

      $("emp-id").value = emp.employee_id;
      $("emp-first").value = emp.first_name;
      $("emp-last").value = emp.last_name;
      $("emp-email").value = emp.email;
      $("emp-position").value = emp.position;

      $("emp-form-mode").textContent = `EDITING STAFF #S-${emp.employee_id}`;
      $("emp-save-btn").textContent = "Update Staff";
      $("emp-delete-btn").hidden = false;
    });
  });
}

function resetEmployeeForm() {
  $("emp-form").reset();
  $("emp-id").value = "";
  $("emp-form-mode").textContent = "NEW STAFF";
  $("emp-save-btn").textContent = "Add Staff";
  $("emp-delete-btn").hidden = true;
  $("emp-tbody").querySelectorAll("tr").forEach((r) => r.classList.remove("selected"));
}

function bindEmployeeEvents() {
  $("emp-search-btn").addEventListener("click", () => loadEmployees());
  $("emp-reset-btn").addEventListener("click", () => {
    $("emp-search").value = "";
    loadEmployees();
  });
  $("emp-clear-btn").addEventListener("click", resetEmployeeForm);

  $("emp-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const id = $("emp-id").value;
    const payload = {
      first_name: $("emp-first").value.trim(),
      last_name: $("emp-last").value.trim(),
      email: $("emp-email").value.trim(),
      position: $("emp-position").value,
    };

    try {
      const res = id
        ? await apiRequest(`/api/employees/${id}`, "PUT", payload)
        : await apiRequest("/api/employees", "POST", payload);
      showNotice(res.message, false);
      resetEmployeeForm();
      await refreshAllData();
    } catch (err) {
      showNotice(err.message, true);
    }
  });

  $("emp-delete-btn").addEventListener("click", async () => {
    const id = $("emp-id").value;
    if (!id || !confirm("Delete this staff record?")) return;
    try {
      const res = await apiRequest(`/api/employees/${id}`, "DELETE");
      showNotice(res.message, false);
      resetEmployeeForm();
      await refreshAllData();
    } catch (err) {
      showNotice(err.message, true);
    }
  });
}

// ============================================================================
// 5. RESERVATIONS (5-TABLE JOIN + OVERLAP PROTECTION)
// ============================================================================
async function loadReservations() {
  const status = $("res-filter-status").value;
  const search = $("res-search").value.trim();

  const url = `/api/reservations?status=${encodeURIComponent(status)}&search=${encodeURIComponent(search)}`;
  const rows = await apiRequest(url);

  if (status === "All" && !search) {
    cachedReservations = rows;
    populateReservationDropdown();
  }

  $("res-count").textContent = `${rows.length} stay${rows.length === 1 ? "" : "s"}`;
  const tbody = $("res-tbody");

  if (rows.length === 0) {
    tbody.innerHTML = `<tr><td colspan="7" class="empty-state">No reservations match your filter.</td></tr>`;
    return;
  }

  tbody.innerHTML = rows
    .map(
      (r) => `
      <tr data-id="${r.reservation_id}">
        <td class="folio-id">#F-${r.reservation_id}</td>
        <td class="cell-primary">${escapeHtml(r.customer_name)}</td>
        <td>
          <span class="cell-primary mono">Key ${escapeHtml(r.room_number)}</span>
          <span class="cell-sub">${escapeHtml(r.type_name)}</span>
        </td>
        <td class="mono">${escapeHtml(r.check_in)} &rarr; ${escapeHtml(r.check_out)}</td>
        <td class="num">${formatMoney(r.total_price)}</td>
        <td>${escapeHtml(r.employee_name)}</td>
        <td>${statusBadge(r.status)}</td>
      </tr>`
    )
    .join("");

  tbody.querySelectorAll("tr[data-id]").forEach((tr) => {
    tr.addEventListener("click", () => {
      const res = rows.find((item) => item.reservation_id === Number(tr.dataset.id));
      if (!res) return;
      tbody.querySelectorAll("tr").forEach((r) => r.classList.remove("selected"));
      tr.classList.add("selected");

      $("res-id").value = res.reservation_id;
      $("res-customer").value = res.customer_id;
      $("res-room").value = res.room_id;
      if (res.employee_id) $("res-employee").value = res.employee_id;
      $("res-checkin").value = res.check_in;
      $("res-checkout").value = res.check_out;
      $("res-status").value = res.status;

      $("res-form-mode").textContent = `EDITING FOLIO #F-${res.reservation_id}`;
      $("res-save-btn").textContent = "Update Reservation";
      $("res-delete-btn").hidden = false;
    });
  });
}

function resetReservationForm() {
  $("res-id").value = "";
  $("res-checkin").value = todayIso(0);
  $("res-checkout").value = todayIso(2);
  $("res-status").value = "Confirmed";
  $("res-form-mode").textContent = "NEW BOOKING";
  $("res-save-btn").textContent = "Book Reservation";
  $("res-delete-btn").hidden = true;
  $("res-tbody").querySelectorAll("tr").forEach((r) => r.classList.remove("selected"));
}

function bindReservationEvents() {
  $("res-checkin").value = todayIso(0);
  $("res-checkout").value = todayIso(2);

  $("res-filter-btn").addEventListener("click", () => loadReservations());
  $("res-search").addEventListener("keydown", (e) => {
    if (e.key === "Enter") loadReservations();
  });
  $("res-reset-btn").addEventListener("click", () => {
    $("res-search").value = "";
    $("res-filter-status").value = "All";
    loadReservations();
  });
  $("res-clear-btn").addEventListener("click", resetReservationForm);

  $("res-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const id = $("res-id").value;
    const payload = {
      customer_id: $("res-customer").value,
      room_id: $("res-room").value,
      employee_id: $("res-employee").value,
      check_in: $("res-checkin").value,
      check_out: $("res-checkout").value,
      status: $("res-status").value,
    };

    try {
      const res = id
        ? await apiRequest(`/api/reservations/${id}`, "PUT", payload)
        : await apiRequest("/api/reservations", "POST", payload);
      showNotice(res.message, false);
      resetReservationForm();
      await refreshAllData();
    } catch (err) {
      showNotice(err.message, true);
    }
  });

  $("res-delete-btn").addEventListener("click", async () => {
    const id = $("res-id").value;
    if (!id || !confirm("Delete this reservation?")) return;
    try {
      const res = await apiRequest(`/api/reservations/${id}`, "DELETE");
      showNotice(res.message, false);
      resetReservationForm();
      await refreshAllData();
    } catch (err) {
      showNotice(err.message, true);
    }
  });
}

// ============================================================================
// 6. PAYMENTS (FOLIO RECEIPTS)
// ============================================================================
async function loadPayments() {
  const method = $("pay-filter-method").value;
  const rows = await apiRequest(`/api/payments?method=${encodeURIComponent(method)}`);

  $("pay-count").textContent = `${rows.length} receipt${rows.length === 1 ? "" : "s"}`;
  const tbody = $("pay-tbody");

  if (rows.length === 0) {
    tbody.innerHTML = `<tr><td colspan="7" class="empty-state">No payment receipts found.</td></tr>`;
    return;
  }

  tbody.innerHTML = rows
    .map(
      (p) => `
      <tr data-id="${p.payment_id}">
        <td class="folio-id">#P-${p.payment_id}</td>
        <td class="mono">Folio #F-${p.reservation_id}</td>
        <td class="cell-primary">${escapeHtml(p.customer_name)}</td>
        <td class="mono">Key ${escapeHtml(p.room_number)}</td>
        <td class="num">${formatMoney(p.amount)}</td>
        <td class="mono">${escapeHtml(p.payment_date)}</td>
        <td>${escapeHtml(p.payment_method)}</td>
      </tr>`
    )
    .join("");

  tbody.querySelectorAll("tr[data-id]").forEach((tr) => {
    tr.addEventListener("click", () => {
      const pay = rows.find((item) => item.payment_id === Number(tr.dataset.id));
      if (!pay) return;
      tbody.querySelectorAll("tr").forEach((r) => r.classList.remove("selected"));
      tr.classList.add("selected");

      $("pay-id").value = pay.payment_id;
      $("pay-reservation").value = pay.reservation_id;
      $("pay-amount").value = pay.amount;
      $("pay-date").value = pay.payment_date;
      $("pay-method").value = pay.payment_method;

      $("pay-form-mode").textContent = `EDITING RECEIPT #P-${pay.payment_id}`;
      $("pay-save-btn").textContent = "Update Receipt";
      $("pay-delete-btn").hidden = false;
    });
  });
}

function resetPaymentForm() {
  $("pay-id").value = "";
  $("pay-amount").value = "";
  $("pay-date").value = todayIso(0);
  $("pay-method").value = "Card";
  $("pay-form-mode").textContent = "POST RECEIPT";
  $("pay-save-btn").textContent = "Post Payment";
  $("pay-delete-btn").hidden = true;
  $("pay-tbody").querySelectorAll("tr").forEach((r) => r.classList.remove("selected"));
}

function bindPaymentEvents() {
  $("pay-date").value = todayIso(0);

  $("pay-filter-btn").addEventListener("click", () => loadPayments());
  $("pay-reset-btn").addEventListener("click", () => {
    $("pay-filter-method").value = "All";
    loadPayments();
  });
  $("pay-clear-btn").addEventListener("click", resetPaymentForm);

  $("pay-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const id = $("pay-id").value;
    const payload = {
      reservation_id: $("pay-reservation").value,
      amount: $("pay-amount").value,
      payment_date: $("pay-date").value,
      payment_method: $("pay-method").value,
    };

    try {
      const res = id
        ? await apiRequest(`/api/payments/${id}`, "PUT", payload)
        : await apiRequest("/api/payments", "POST", payload);
      showNotice(res.message, false);
      resetPaymentForm();
      await refreshAllData();
    } catch (err) {
      showNotice(err.message, true);
    }
  });

  $("pay-delete-btn").addEventListener("click", async () => {
    const id = $("pay-id").value;
    if (!id || !confirm("Delete this payment receipt?")) return;
    try {
      const res = await apiRequest(`/api/payments/${id}`, "DELETE");
      showNotice(res.message, false);
      resetPaymentForm();
      await refreshAllData();
    } catch (err) {
      showNotice(err.message, true);
    }
  });
}

// ============================================================================
// 7. REPORTS & TOP KPI STRIP (AGGREGATES + GROUP BY)
// ============================================================================
async function loadReports() {
  const data = await apiRequest("/api/reports");
  const ov = data.overview;

  // Top live KPI bar
  $("top-customers").textContent = ov.total_customers;
  $("top-rooms").textContent = ov.available_rooms;
  $("top-bookings").textContent = ov.active_reservations;
  $("top-revenue").textContent = formatMoney(ov.total_revenue);

  // Audit Report Summary Tiles
  $("rep-total-rev").textContent = formatMoney(ov.total_revenue);
  $("rep-avg-pay").textContent = formatMoney(ov.avg_payment);
  $("rep-active-stays").textContent = ov.active_reservations;

  const maxRev = Math.max(1, ...data.revenue_by_room_type.map((r) => r.total_revenue));
  const totalRev = Math.max(1, ov.total_revenue);

  $("rep-type-tbody").innerHTML = data.revenue_by_room_type
    .map((r) => {
      const sharePct = ov.total_revenue > 0 ? Math.round((r.total_revenue / totalRev) * 100) : 0;
      const barWidth = Math.round((r.total_revenue / maxRev) * 100);
      return `
        <tr>
          <td class="cell-primary">${escapeHtml(r.type_name)}</td>
          <td class="num">${formatMoney(r.price_per_night)}</td>
          <td class="num">${r.total_bookings}</td>
          <td class="num">${formatMoney(r.total_revenue)}</td>
          <td class="num">${formatMoney(r.avg_payment)}</td>
          <td>
            <div class="share-bar-wrap">
              <div class="share-track"><div class="share-fill" style="width:${barWidth}%"></div></div>
              <span class="share-pct">${sharePct}%</span>
            </div>
          </td>
        </tr>`;
    })
    .join("");

  $("rep-method-tbody").innerHTML = data.payments_by_method
    .map(
      (m) => `
      <tr>
        <td class="cell-primary">${escapeHtml(m.payment_method)}</td>
        <td class="num">${m.payment_count}</td>
        <td class="num">${formatMoney(m.total_collected)}</td>
        <td class="num">${formatMoney(m.average_amount)}</td>
      </tr>`
    )
    .join("");

  const totalResCount = Math.max(
    1,
    data.reservations_by_status.reduce((acc, s) => acc + s.reservation_count, 0)
  );
  $("rep-status-tbody").innerHTML = data.reservations_by_status
    .map((s) => {
      const pct = Math.round((s.reservation_count / totalResCount) * 100);
      return `
        <tr>
          <td>${statusBadge(s.status)}</td>
          <td class="num">${s.reservation_count}</td>
          <td>
            <div class="share-bar-wrap">
              <div class="share-track"><div class="share-fill" style="width:${pct}%"></div></div>
              <span class="share-pct">${pct}%</span>
            </div>
          </td>
        </tr>`;
    })
    .join("");
}

// ============================================================================
// POPULATE SELECT DROPDOWNS
// ============================================================================
function populateCustomerDropdown() {
  $("res-customer").innerHTML = cachedCustomers
    .map((c) => `<option value="${c.customer_id}">${escapeHtml(c.first_name)} ${escapeHtml(c.last_name)} (#G-${c.customer_id})</option>`)
    .join("");
}

function populateRoomTypeDropdowns() {
  $("room-type-select").innerHTML = cachedRoomTypes
    .map((rt) => `<option value="${rt.room_type_id}">${escapeHtml(rt.type_name)} (${formatMoney(rt.price_per_night)}/night)</option>`)
    .join("");

  const currentFilter = $("room-filter-type").value || "All";
  $("room-filter-type").innerHTML =
    `<option value="All">All Categories</option>` +
    cachedRoomTypes
      .map((rt) => `<option value="${escapeHtml(rt.type_name)}">${escapeHtml(rt.type_name)}</option>`)
      .join("");
  $("room-filter-type").value = currentFilter;
}

function populateRoomDropdown() {
  $("res-room").innerHTML = cachedRooms
    .map(
      (r) =>
        `<option value="${r.room_id}">Room ${escapeHtml(r.room_number)} — ${escapeHtml(r.type_name)} (${formatMoney(
          r.price_per_night
        )}/n) [${escapeHtml(r.status)}]</option>`
    )
    .join("");
}

function populateEmployeeDropdown() {
  $("res-employee").innerHTML = cachedEmployees
    .map((e) => `<option value="${e.employee_id}">${escapeHtml(e.first_name)} ${escapeHtml(e.last_name)} (${escapeHtml(e.position)})</option>`)
    .join("");
}

function populateReservationDropdown() {
  $("pay-reservation").innerHTML = cachedReservations
    .map(
      (r) =>
        `<option value="${r.reservation_id}">Folio #F-${r.reservation_id} — ${escapeHtml(r.customer_name)} (Room ${escapeHtml(
          r.room_number
        )}, Est. ${formatMoney(r.total_price)})</option>`
    )
    .join("");
}

// ============================================================================
// BOOTSTRAP ON PAGE LOAD
// ============================================================================
document.addEventListener("DOMContentLoaded", async () => {
  setupTabs();
  bindReservationEvents();
  bindRoomEvents();
  bindCustomerEvents();
  bindPaymentEvents();
  bindRoomTypeEvents();
  bindEmployeeEvents();
  $("refresh-reports-btn").addEventListener("click", () => loadReports());

  try {
    await refreshAllData();
  } catch (err) {
    showNotice(err.message, true);
  }
});
