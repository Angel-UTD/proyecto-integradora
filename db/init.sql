CREATE TABLE Personal(
    matricula_principal VARCHAR(20) PRIMARY KEY,
    nombre VARCHAR(50) NOT NULL,
    apellido VARCHAR(50) NOT NULL,
    domicilio VARCHAR(100) NOT NULL,
    estatus ENUM('activo', 'inactivo') NOT NULL DEFAULT 'activo',
    telefono VARCHAR(20) NOT NULL,
    tiempo_instancia INT NOT NULL,
    tipo ENUM('docente', 'administrativo') NOT NULL,
    materia VARCHAR(50) NULL,
    area VARCHAR(50) NULL,
    CONSTRAINT tipock CHECK(
        (tipo = 'docente' AND materia IS NOT NULL AND area IS NULL) OR
        (tipo = 'administrativo' AND area IS NOT NULL AND materia IS NULL)
        )
);

-- CREATE TABLE Docentes(
--     matricula VARCHAR(20) PRIMARY KEY,
--     materia VARCHAR(50) NOT NULL,
--     FOREIGN KEY (matricula) REFERENCES Personal(matricula_principal)
-- );

-- CREATE TABLE Administrativos(
--     matricula VARCHAR(20) PRIMARY KEY,
--     area VARCHAR(50) NOT NULL,
--     FOREIGN KEY (matricula) REFERENCES Personal(matricula_principal)
-- );

CREATE TABLE Checados(
    id_checados INT AUTO_INCREMENT PRIMARY KEY,
    matricula_personal VARCHAR(20) NOT NULL,
    fecha DATE NOT NULL,
    hora_entrada TIME NOT NULL,
    hora_salida TIME NULL,
    FOREIGN KEY (matricula_personal) REFERENCES Personal(matricula_principal),
    UNIQUE (matricula_personal, fecha)
);

CREATE TABLE Asistencias(
    folio INT AUTO_INCREMENT PRIMARY KEY,
    matricula_personal2 varchar(20) NOT NULL,
    fecha DATE not null,
    id_checados INT NULL,
    asistencia ENUM('asistio', 'retardo', 'falta') NOT NULL,
    FOREIGN KEY (matricula_personal2) REFERENCES Personal(matricula_principal),
    FOREIGN KEY (id_checados) REFERENCES Checados(id_checados),
    UNIQUE (matricula_personal2, fecha)
);