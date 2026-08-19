-- WorkForce360 — Database Schema
-- Mini Attendance Management System (Twite AI Technical Assessment)
--
-- This script is provided for review and manual setup if needed.
-- The Flask app also creates these tables automatically on first run
-- via SQLAlchemy (db.create_all()), so this file is not required to
-- run the app — it documents the schema explicitly for the submission
-- requirement and for the database design review.

CREATE DATABASE IF NOT EXISTS attendance_db;
USE attendance_db;

-- ------------------------------------------------------------
-- Users: admin accounts that can log in and manage the system
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    username        VARCHAR(80)  NOT NULL UNIQUE,
    password_hash   VARCHAR(255) NOT NULL,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- ------------------------------------------------------------
-- Employees
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS employees (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    employee_code   VARCHAR(20)  NOT NULL UNIQUE,
    name            VARCHAR(120) NOT NULL,
    email           VARCHAR(120) NOT NULL UNIQUE,
    mobile_number   VARCHAR(15)  NOT NULL,
    department      VARCHAR(80)  NOT NULL,
    designation     VARCHAR(80)  NOT NULL,
    status          VARCHAR(10)  NOT NULL DEFAULT 'Active',  -- Active / Inactive
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    INDEX idx_employee_department (department),
    CONSTRAINT ck_employee_mobile_number CHECK (mobile_number REGEXP '^[6-9][0-9]{9}$')
);

-- ------------------------------------------------------------
-- Attendance
-- One row per employee per date (enforced by the unique
-- constraint below), so marking attendance twice for the same
-- day updates the existing record instead of duplicating it.
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS attendance (
    id                INT AUTO_INCREMENT PRIMARY KEY,
    employee_id       INT NOT NULL,
    attendance_date   DATE NOT NULL,
    check_in_time     TIME NULL,
    check_out_time    TIME NULL,
    status            VARCHAR(10) NOT NULL DEFAULT 'Present',  -- Present / Absent / Half-Day / Leave
    created_at        DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at        DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    CONSTRAINT fk_attendance_employee
        FOREIGN KEY (employee_id) REFERENCES employees(id)
        ON DELETE CASCADE,

    CONSTRAINT uq_employee_date UNIQUE (employee_id, attendance_date),

    INDEX idx_attendance_date (attendance_date),
    INDEX idx_attendance_employee (employee_id)
);
