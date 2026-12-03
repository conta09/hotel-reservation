
INSERT INTO Customers
(first_name, last_name, email, phone)
VALUES
('John', 'Smith', 'john@gmail.com', '0711111111'),
('Mary', 'Johnson', 'mary@gmail.com', '0722222222'),
('David', 'Brown', 'david@gmail.com', '0733333333'),
('Sarah', 'Wilson', 'sarah@gmail.com', '0744444444');


INSERT INTO Room_Types
(type_name, price_per_night, description)
VALUES
('Single', 50.00, 'Room for one guest'),
('Double', 80.00, 'Room for two guests'),
('Suite', 150.00, 'Luxury room with extra facilities');

INSERT INTO Employees
(first_name, last_name, email, position)
VALUES
('James', 'Taylor', 'james@blueocean.com', 'Receptionist'),
('Anna', 'Davis', 'anna@blueocean.com', 'Manager');


INSERT INTO Rooms
(room_number, room_type_id, floor_number, status)
VALUES
('101', 1, 1, 'Available'),
('102', 2, 1, 'Available'),
('103', 3, 1, 'Available'),
('201', 2, 2, 'Available'),
('202', 1, 2, 'Maintenance'),
('203', 3, 2, 'Available');


INSERT INTO Reservations
(customer_id, room_id, employee_id,
 check_in, check_out, status)
VALUES
(1, 1, 1, '2026-12-10', '2026-12-13', 'Confirmed'),
(2, 2, 1, '2026-12-15', '2026-12-18', 'Confirmed'),
(3, 3, 2, '2026-12-20', '2026-12-23', 'Confirmed'),
(4, 4, 1, '2026-12-25', '2026-12-27', 'Pending');

INSERT INTO Payments
(reservation_id, amount, payment_method)
VALUES
(1, 150.00, 'Cash'),
(2, 240.00, 'Card'),
(3, 450.00, 'Bank Transfer');
