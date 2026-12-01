-- Esquema actual de MySQL/MariaDB del Sistema CADI.
CREATE TABLE Personal(
    numero_empleado INT AUTO_INCREMENT PRIMARY KEY,
    nombre1 VARCHAR(50) NOT NULL DEFAULT '',
    nombre2 VARCHAR(50),
    apellido1 VARCHAR(50) NOT NULL DEFAULT '',
    apellido2 VARCHAR(50) NOT NULL DEFAULT '',
    CP VARCHAR(10),
    calle VARCHAR(50),
    colonia VARCHAR(50),
    estatus ENUM('activo', 'inactivo') NOT NULL DEFAULT 'activo',
    telefono VARCHAR(20) NOT NULL DEFAULT '',
    correo VARCHAR(100) NOT NULL DEFAULT '',
    tipo ENUM('docente', 'administrativo') NOT NULL DEFAULT 'docente',
    area VARCHAR(50) NOT NULL DEFAULT '',
    especialidad VARCHAR(50)
);

CREATE TABLE Checados(
    id_checados INT AUTO_INCREMENT PRIMARY KEY,
    fecha DATE NOT NULL,
    hora TIME NOT NULL,
    tipo ENUM('entrada', 'salida') NOT NULL,
    numero_empleado INT NOT NULL,
    registro_facial LONGBLOB,
    observacion VARCHAR(200),
    estado ENUM('vigente', 'eliminado') NOT NULL DEFAULT 'vigente',
    FOREIGN KEY (numero_empleado)
        REFERENCES Personal(numero_empleado)
);

-- Usuario de prueba que ya existe en el sistema (No. 1 / admin o 1234).
INSERT INTO Personal(
    numero_empleado, nombre1, apellido1, estatus, telefono, correo, tipo, area
)
SELECT 1, 'Admin', 'Sistema', 'activo', '', 'admin@local', 'administrativo', 'General'
WHERE NOT EXISTS (SELECT 1 FROM Personal WHERE numero_empleado = 1);
