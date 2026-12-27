-- COMP337 Term Project Part 2: Hotel Reservation Management System
-- Sample Data Script (PostgreSQL)

INSERT INTO Customers (first_name, last_name, email, phone)
VALUES
    ('John', 'Smith', 'john@gmail.com', '0711111111'),
    ('Mary', 'Johnson', 'mary@gmail.com', '0722222222'),
    ('David', 'Brown', 'david@gmail.com', '0733333333'),
    ('Sarah', 'Wilson', 'sarah@gmail.com', '0744444444'),
    ('Frank', 'Castle', 'frank.castle@gmail.com', '0755555555'),
    ('Peter', 'Parker', 'peter.parker@gmail.com', '0766666666'),
    ('Elena', 'Gilbert', 'elena.gilbert@gmail.com', '0777777777'),
    ('Lucas', 'Scott', 'lucas.scott@gmail.com', '0788888888');

INSERT INTO Room_Types (type_name, price_per_night, description)
VALUES
    ('Single', 50.00, 'Standard room for one guest'),
    ('Double', 80.00, 'Comfortable room for two guests'),
    ('Suite', 150.00, 'Luxury suite with extra facilities'),
    ('Family', 120.00, 'Spacious room for families up to four guests');

INSERT INTO Employees (first_name, last_name, email, position)
VALUES
    ('James', 'Taylor', 'james@blueocean.com', 'Receptionist'),
    ('Anna', 'Davis', 'anna@blueocean.com', 'Manager'),
    ('Michael', 'Clark', 'michael@blueocean.com', 'Receptionist'),
    ('Sophia', 'Lee', 'sophia@blueocean.com', 'Concierge');

INSERT INTO Rooms (room_number, room_type_id, floor_number, status)
VALUES
    ('101', 1, 1, 'Available'),
    ('102', 2, 1, 'Available'),
    ('103', 3, 1, 'Available'),
    ('104', 4, 1, 'Available'),
    ('201', 2, 2, 'Available'),
    ('202', 1, 2, 'Maintenance'),
    ('203', 3, 2, 'Available'),
    ('204', 4, 2, 'Available'),
    ('301', 1, 3, 'Available'),
    ('302', 3, 3, 'Available');

INSERT INTO Reservations (customer_id, room_id, employee_id, check_in, check_out, booking_date, status)
VALUES
    (1, 1, 1, '2026-12-10', '2026-12-13', '2026-12-05', 'Completed'),
    (2, 2, 1, '2026-12-15', '2026-12-18', '2026-12-10', 'Completed'),
    (3, 3, 2, '2026-12-20', '2026-12-23', '2026-12-14', 'Confirmed'),
    (4, 5, 1, '2026-12-25', '2026-12-27', '2026-12-18', 'Pending'),
    (5, 4, 3, '2026-12-27', '2026-12-30', '2026-12-20', 'Confirmed'),
    (6, 7, 3, '2026-12-28', '2026-12-31', '2026-12-21', 'Confirmed'),
    (7, 8, 2, '2027-01-02', '2027-01-05', '2026-12-22', 'Pending'),
    (1, 10, 1, '2027-01-10', '2027-01-12', '2026-12-24', 'Cancelled');

INSERT INTO Payments (reservation_id, amount, payment_date, payment_method)
VALUES
    (1, 150.00, '2026-12-10', 'Cash'),
    (2, 240.00, '2026-12-15', 'Card'),
    (3, 450.00, '2026-12-20', 'Bank Transfer'),
    (5, 360.00, '2026-12-22', 'Card'),
    (6, 450.00, '2026-12-23', 'Bank Transfer');
