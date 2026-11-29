-- MediBook - clinic_system full schema (Phase 1)
-- Run as root:
--   mysql -u root -p < database/schema.sql

CREATE DATABASE IF NOT EXISTS clinic_system;
USE clinic_system;

-- ----------------------------------------------------------------
-- Doctor & Schedule Service (port 5002)
-- ----------------------------------------------------------------

CREATE TABLE IF NOT EXISTS doctors (
    doctor_id        INT           PRIMARY KEY AUTO_INCREMENT,
    name             VARCHAR(100)  NOT NULL,
    specialty        VARCHAR(50)   NOT NULL,
    consultation_fee DECIMAL(10,2) NOT NULL,
    room             VARCHAR(20)
);

CREATE TABLE IF NOT EXISTS slots (
    slot_id    INT  PRIMARY KEY AUTO_INCREMENT,
    doctor_id  INT  NOT NULL,
    slot_date  DATE NOT NULL,
    start_time TIME NOT NULL,
    status     ENUM('AVAILABLE', 'BOOKED') NOT NULL DEFAULT 'AVAILABLE',
    FOREIGN KEY (doctor_id) REFERENCES doctors(doctor_id),
    UNIQUE (doctor_id, slot_date, start_time)
);

-- ----------------------------------------------------------------
-- Patient Service (port 5004)
-- ----------------------------------------------------------------

CREATE TABLE IF NOT EXISTS patients (
    patient_id       INT          PRIMARY KEY AUTO_INCREMENT,
    name             VARCHAR(100) NOT NULL,
    email            VARCHAR(100) NOT NULL UNIQUE,
    password_hash    VARCHAR(255) NOT NULL,
    phone            VARCHAR(20),
    insurance_plan   VARCHAR(50),
    created_at       DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- ----------------------------------------------------------------
-- Billing Service (port 5003)
-- ----------------------------------------------------------------

CREATE TABLE IF NOT EXISTS insurance_plans (
    plan_id      INT          PRIMARY KEY AUTO_INCREMENT,
    name         VARCHAR(100) NOT NULL,
    coverage_pct DECIMAL(5,2) NOT NULL
);

CREATE TABLE IF NOT EXISTS invoices (
    invoice_id       INT           PRIMARY KEY AUTO_INCREMENT,
    appointment_id   INT           NOT NULL,
    patient_id       INT           NOT NULL,
    consultation_fee DECIMAL(10,2) NOT NULL,
    booking_fee      DECIMAL(10,2) NOT NULL,
    discount_amount  DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    total_amount     DECIMAL(10,2) NOT NULL,
    created_at       DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- ----------------------------------------------------------------
-- Appointment Service (port 5001)
-- ----------------------------------------------------------------

CREATE TABLE IF NOT EXISTS appointments (
    appointment_id INT      PRIMARY KEY AUTO_INCREMENT,
    patient_id     INT      NOT NULL,
    slot_id        INT      NOT NULL,
    status         ENUM('BOOKED', 'CANCELLED') NOT NULL DEFAULT 'BOOKED',
    created_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(patient_id),
    FOREIGN KEY (slot_id)    REFERENCES slots(slot_id)
);

-- ----------------------------------------------------------------
-- Notification Service (port 5005)
-- ----------------------------------------------------------------

CREATE TABLE IF NOT EXISTS notification_log (
    log_id         INT          PRIMARY KEY AUTO_INCREMENT,
    appointment_id INT          NOT NULL,
    patient_id     INT          NOT NULL,
    type           ENUM('EMAIL', 'SMS') NOT NULL,
    message        VARCHAR(500) NOT NULL,
    sent_at        DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- ----------------------------------------------------------------
-- Database user (run as root, once)
-- ----------------------------------------------------------------

CREATE USER IF NOT EXISTS 'clinic_user'@'localhost' IDENTIFIED BY 'User2005';
GRANT SELECT, INSERT, UPDATE ON clinic_system.* TO 'clinic_user'@'localhost';
FLUSH PRIVILEGES;
