-- Base de datos única del Sistema CADI (MySQL/MariaDB).
-- Importar con phpMyAdmin o: mysql -u root < bd.sql
-- Es idempotente: se puede volver a ejecutar sin borrar información.

CREATE DATABASE IF NOT EXISTS control_asistencias
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_general_ci;

USE control_asistencias;

-- Tabla 1: personal
CREATE TABLE IF NOT EXISTS personal (
    numero_empleado INT AUTO_INCREMENT PRIMARY KEY,
    nombre1 VARCHAR(25) NOT NULL DEFAULT '',
    nombre2 VARCHAR(25) NULL,
    apellido1 VARCHAR(25) NOT NULL DEFAULT '',
    apellido2 VARCHAR(25) NOT NULL DEFAULT '',
    CP CHAR(5) NULL,
    calle VARCHAR(40) NULL,
    colonia VARCHAR(40) NULL,
    estatus CHAR(10) NOT NULL DEFAULT 'activo',
    telefono CHAR(10) NOT NULL DEFAULT '',
    correo VARCHAR(60) NOT NULL DEFAULT '',
    tipo ENUM('docente', 'administrativo') NOT NULL DEFAULT 'docente',
    area VARCHAR(30) NOT NULL DEFAULT '',
    fecha_ingreso DATE NULL,
    especialidad VARCHAR(30) NULL
) ENGINE=InnoDB;

-- Tabla 2: checados (la baja es lógica con estado = 'eliminado')
CREATE TABLE IF NOT EXISTS checados (
    id_checados INT AUTO_INCREMENT PRIMARY KEY,
    fecha DATE NOT NULL,
    hora TIME NOT NULL,
    tipo ENUM('entrada', 'salida') NOT NULL,
    numero_empleado INT NOT NULL,
    registro_facial MEDIUMBLOB NULL,
    observacion VARCHAR(100) NULL,
    estado ENUM('vigente', 'eliminado') NOT NULL DEFAULT 'vigente',
    INDEX idx_checados_fecha (fecha),
    INDEX idx_checados_estado (estado),
    CONSTRAINT fk_checados_personal
        FOREIGN KEY (numero_empleado)
        REFERENCES personal (numero_empleado)
        ON UPDATE CASCADE
        ON DELETE CASCADE
) ENGINE=InnoDB;

-- Tabla 3: usuarios (contraseña PBKDF2-HMAC-SHA256: sal 32 hex + hash 64 hex)
CREATE TABLE IF NOT EXISTS usuarios (
    numero_empleado INT PRIMARY KEY,
    contrasena CHAR(96) NOT NULL,
    CONSTRAINT fk_usuarios_personal
        FOREIGN KEY (numero_empleado)
        REFERENCES personal (numero_empleado)
        ON UPDATE CASCADE
        ON DELETE CASCADE
) ENGINE=InnoDB;

-- Usuario de prueba: No. 1 / contraseña "admin".
INSERT INTO personal (
    numero_empleado, nombre1, apellido1, estatus, telefono, correo, tipo, area
)
SELECT 1, 'Admin', 'Sistema', 'activo', '', 'admin@local', 'administrativo', 'General'
WHERE NOT EXISTS (
    SELECT 1 FROM personal WHERE numero_empleado = 1
);

INSERT INTO usuarios (numero_empleado, contrasena)
SELECT 1,
    '74e6c11a083a4670b09d359db2f5f5f5784177b08d18811bc6341f4bba8988d6968d9803723eb55d69e6575c5ace8cc4'
WHERE NOT EXISTS (
    SELECT 1 FROM usuarios WHERE numero_empleado = 1
);
