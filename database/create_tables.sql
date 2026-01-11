CREATE DATABASE IF NOT EXISTS chest_xray_ai_db
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

USE chest_xray_ai_db;

-- =========================
-- TABLE: users
-- =========================
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    is_admin BOOLEAN NOT NULL DEFAULT FALSE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- =========================
-- TABLE: analysis_records
-- =========================
CREATE TABLE IF NOT EXISTS analysis_records (
    id INT AUTO_INCREMENT PRIMARY KEY,
    tanggal DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    nama_pasien VARCHAR(255) NOT NULL,
    usia INT NOT NULL,
    jenis_kelamin VARCHAR(20) NOT NULL,
    predicted_class VARCHAR(100) NOT NULL,
    probability FLOAT NOT NULL,
    filename_pdf VARCHAR(255) NOT NULL,
    INDEX idx_tanggal (tanggal),
    INDEX idx_predicted_class (predicted_class)
) ENGINE=InnoDB;
