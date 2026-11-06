-- 01_ddl.sql
-- Modelo actual descrito en el Informe Técnico Parcial 2.
-- Motor: MySQL 8.0. Ejecutar dentro de la base bd_asistencias.
CREATE DATABASE IF NOT EXISTS bd_asistencias
  CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
USE bd_asistencias;

CREATE TABLE IF NOT EXISTS Personal (
    numero_empleado INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(50) NOT NULL,
    apellido1 VARCHAR(50) NOT NULL,
    apellido2 VARCHAR(50) NOT NULL,
    CP VARCHAR(10) NOT NULL,
    calle VARCHAR(50) NOT NULL,
    colonia VARCHAR(50) NOT NULL,
    estatus ENUM('activo','inactivo') NOT NULL DEFAULT 'activo',
    telefono VARCHAR(20) NOT NULL,
    tipo ENUM('docente','administrativo') NOT NULL,
    area VARCHAR(50) NOT NULL,
    especialidad VARCHAR(50) NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS Checados (
    id_checados INT AUTO_INCREMENT PRIMARY KEY,
    fecha DATE NOT NULL,
    hora TIME NOT NULL,
    tipo ENUM('entrada','salida') NOT NULL,
    numero_empleado INT NOT NULL,
    registro_facial BLOB NULL,
    CONSTRAINT fk_checados_personal
      FOREIGN KEY (numero_empleado)
      REFERENCES Personal(numero_empleado)
      ON UPDATE CASCADE
      ON DELETE RESTRICT,
    INDEX idx_checados_empleado_fecha (numero_empleado, fecha),
    INDEX idx_checados_fecha_tipo (fecha, tipo)
) ENGINE=InnoDB;

-- Nota: el informe de clases menciona el atributo correo, pero init.sql no lo define.
-- Se omite hasta que el equipo confirme si será un dato requerido.
