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

-- TABLA 2: CHECADOS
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