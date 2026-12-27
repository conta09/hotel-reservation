-- COMP337 Term Project Part 2: Hotel Reservation Management System
-- Database Creation Script (PostgreSQL)

DROP TABLE IF EXISTS Payments CASCADE;
DROP TABLE IF EXISTS Reservations CASCADE;
DROP TABLE IF EXISTS Rooms CASCADE;
DROP TABLE IF EXISTS Employees CASCADE;
DROP TABLE IF EXISTS Room_Types CASCADE;
DROP TABLE IF EXISTS Customers CASCADE;

CREATE TABLE Customers (
    customer_id SERIAL PRIMARY KEY,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(20)
);

CREATE TABLE Room_Types (
    room_type_id SERIAL PRIMARY KEY,
    type_name VARCHAR(50) UNIQUE NOT NULL,
    price_per_night NUMERIC(10,2) NOT NULL CHECK (price_per_night > 0),
    description TEXT
);

CREATE TABLE Employees (
    employee_id SERIAL PRIMARY KEY,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    position VARCHAR(50) NOT NULL
);

CREATE TABLE Rooms (
    room_id SERIAL PRIMARY KEY,
    room_number VARCHAR(10) UNIQUE NOT NULL,
    room_type_id INT NOT NULL,
    floor_number INT NOT NULL CHECK (floor_number >= 0),
    status VARCHAR(20) DEFAULT 'Available'
        CHECK (status IN ('Available', 'Maintenance')),
    FOREIGN KEY (room_type_id) REFERENCES Room_Types(room_type_id)
);

CREATE TABLE Reservations (
    reservation_id SERIAL PRIMARY KEY,
    customer_id INT NOT NULL,
    room_id INT NOT NULL,
    employee_id INT,
    check_in DATE NOT NULL,
    check_out DATE NOT NULL,
    booking_date DATE DEFAULT CURRENT_DATE,
    status VARCHAR(20) DEFAULT 'Confirmed'
        CHECK (status IN ('Pending', 'Confirmed', 'Cancelled', 'Completed')),
    FOREIGN KEY (customer_id) REFERENCES Customers(customer_id),
    FOREIGN KEY (room_id) REFERENCES Rooms(room_id),
    FOREIGN KEY (employee_id) REFERENCES Employees(employee_id),
    CHECK (check_out > check_in)
);

CREATE TABLE Payments (
    payment_id SERIAL PRIMARY KEY,
    reservation_id INT NOT NULL,
    amount NUMERIC(10,2) NOT NULL CHECK (amount > 0),
    payment_date DATE DEFAULT CURRENT_DATE,
    payment_method VARCHAR(30) NOT NULL
        CHECK (payment_method IN ('Cash', 'Card', 'Bank Transfer')),
    FOREIGN KEY (reservation_id) REFERENCES Reservations(reservation_id)
);
