CREATE DATABASE IF NOT EXISTS bd_asistencia;
USE bd_asistencia;

-- TABLA 1: PERSONAL
CREATE TABLE Personal (
    numero_empleado INT PRIMARY KEY,
    nombre VARCHAR(60) NOT NULL,
    apellido1 VARCHAR(60) NOT NULL,
    apellido2 VARCHAR(60),
    correo VARCHAR(120) NOT NULL UNIQUE,
    telefono CHAR(10),
    tipo ENUM('docente','administrativo') NOT NULL,
    area VARCHAR(80),
    especialidad VARCHAR(80),
    estatus ENUM('activo','inactivo') DEFAULT 'activo'
);

-- TABLA 2: ROSTROS
CREATE TABLE Rostros (
    id_rostro INT AUTO_INCREMENT PRIMARY KEY,
    numero_empleado INT NOT NULL UNIQUE,
    plantilla_facial LONGBLOB NOT NULL,
    fecha_registro DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (numero_empleado)
        REFERENCES Personal(numero_empleado)
);

-- TABLA 3: USUARIOS
CREATE TABLE Usuarios (
    id_usuario INT AUTO_INCREMENT PRIMARY KEY,
    usuario VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    intentos_fallidos TINYINT DEFAULT 0,
    bloqueado_hasta DATETIME,
    activo BOOLEAN DEFAULT TRUE
);

-- TABLA 4: CHECADOS
CREATE TABLE Checados (
    id_checado BIGINT AUTO_INCREMENT PRIMARY KEY,
    numero_empleado INT NOT NULL,
    fecha DATE NOT NULL,
    hora TIME NOT NULL,
    tipo ENUM('entrada','salida') NOT NULL,
    observacion VARCHAR(200),
    estado ENUM('vigente','eliminado') DEFAULT 'vigente',
    FOREIGN KEY (numero_empleado)
        REFERENCES Personal(numero_empleado)
);

-- TABLA 5: MODIFICACIONES
CREATE TABLE Modificaciones (
    id_modificacion BIGINT AUTO_INCREMENT PRIMARY KEY,
    id_checado BIGINT NOT NULL,
    id_usuario INT NOT NULL,
    accion ENUM('MODIFICACION','ELIMINACION') NOT NULL,
    motivo VARCHAR(250) NOT NULL,
    valores_anteriores JSON,
    valores_nuevos JSON,
    fecha_modificacion DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_checado)
        REFERENCES Checados(id_checado),
    FOREIGN KEY (id_usuario)
        REFERENCES Usuarios(id_usuario)
);