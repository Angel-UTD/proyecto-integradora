CREATE TABLE Personal(
    numero_empleado INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(50) NOT NULL,
    apellido1 VARCHAR(50) NOT NULL,
    apellido2 VARCHAR(50) NOT NULL,
    CP VARCHAR(10) NOT NULL,
    calle VARCHAR(50) NOT NULL,
    colonia VARCHAR(50) NOT NULL,
    estatus ENUM('activo', 'inactivo') NOT NULL DEFAULT 'activo',
    telefono VARCHAR(20) NOT NULL,
    tipo ENUM('docente', 'administrativo') NOT NULL,
    area VARCHAR(50) NOT NULL,
    especialidad VARCHAR(50)
);

CREATE TABLE Checados(
    id_checados INT AUTO_INCREMENT PRIMARY KEY,
    fecha DATE NOT NULL,
    hora TIME NOT NULL,
    tipo ENUM('entrada', 'salida') NOT NULL,
    numero_empleado INT NOT NULL,
    registro_facial blob,
    FOREIGN KEY (numero_empleado) REFERENCES Personal(numero_empleado)
);