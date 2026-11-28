-- MediBook - clinic_system schema
-- Run once before starting any service:
--   mysql -u clinic_user -p clinic_system < database/schema.sql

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
-- Database user  (run as root, once)
-- ----------------------------------------------------------------

CREATE USER IF NOT EXISTS 'clinic_user'@'localhost' IDENTIFIED BY 'User2005';
GRANT SELECT, INSERT, UPDATE ON clinic_system.* TO 'clinic_user'@'localhost';
FLUSH PRIVILEGES;
