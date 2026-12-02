-- Migración del esquema anterior al esquema definitivo del Sistema CADI.
-- Ejecutar DESPUÉS de bd.sql (raíz del proyecto) y antes de abrir la app.
-- No borra tablas ni filas: solo ajusta columnas y agrega la tabla usuarios.
--
-- Uso:
--   mysql -h 127.0.0.1 -u root < docs/migracion_varchar.sql

USE control_asistencias;

-- 1) Validar longitudes antes de alterar. Si alguna columna excede el nuevo
--    límite, corrige esos datos y vuelve a ejecutar este archivo.
SELECT
    'personal' AS tabla,
    MAX(CHAR_LENGTH(nombre1)) AS max_nombre1,
    MAX(CHAR_LENGTH(nombre2)) AS max_nombre2,
    MAX(CHAR_LENGTH(apellido1)) AS max_apellido1,
    MAX(CHAR_LENGTH(apellido2)) AS max_apellido2,
    MAX(CHAR_LENGTH(CP)) AS max_cp,
    MAX(CHAR_LENGTH(calle)) AS max_calle,
    MAX(CHAR_LENGTH(colonia)) AS max_colonia,
    MAX(CHAR_LENGTH(telefono)) AS max_telefono,
    MAX(CHAR_LENGTH(correo)) AS max_correo,
    MAX(CHAR_LENGTH(area)) AS max_area,
    MAX(CHAR_LENGTH(especialidad)) AS max_especialidad
FROM personal;

SELECT
    'checados' AS tabla,
    MAX(CHAR_LENGTH(observacion)) AS max_observacion
FROM checados;

-- 2) Personal: límites definitivos.
ALTER TABLE personal
    MODIFY nombre1 VARCHAR(25) NOT NULL DEFAULT '',
    MODIFY nombre2 VARCHAR(25) NULL,
    MODIFY apellido1 VARCHAR(25) NOT NULL DEFAULT '',
    MODIFY apellido2 VARCHAR(25) NOT NULL DEFAULT '',
    MODIFY CP CHAR(5) NULL,
    MODIFY calle VARCHAR(40) NULL,
    MODIFY colonia VARCHAR(40) NULL,
    MODIFY estatus CHAR(10) NOT NULL DEFAULT 'activo',
    MODIFY telefono CHAR(10) NOT NULL DEFAULT '',
    MODIFY correo VARCHAR(60) NOT NULL DEFAULT '',
    MODIFY tipo ENUM('docente', 'administrativo') NOT NULL DEFAULT 'docente',
    MODIFY area VARCHAR(30) NOT NULL DEFAULT '',
    MODIFY especialidad VARCHAR(30) NULL;

-- 3) Checados: observación de 100 y foto en MEDIUMBLOB.
ALTER TABLE checados
    MODIFY registro_facial MEDIUMBLOB NULL,
    MODIFY observacion VARCHAR(100) NULL;

-- 4) Usuarios: contraseña PBKDF2 (sal 32 hex + hash 64 hex).
CREATE TABLE IF NOT EXISTS usuarios (
    numero_empleado INT PRIMARY KEY,
    contrasena CHAR(96) NOT NULL,
    CONSTRAINT fk_usuarios_personal
        FOREIGN KEY (numero_empleado)
        REFERENCES personal (numero_empleado)
        ON UPDATE CASCADE
        ON DELETE CASCADE
) ENGINE=InnoDB;

-- 5) Usuario de prueba: No. 1 / contraseña "admin".
INSERT INTO usuarios (numero_empleado, contrasena)
SELECT 1,
    '74e6c11a083a4670b09d359db2f5f5f5784177b08d18811bc6341f4bba8988d6968d9803723eb55d69e6575c5ace8cc4'
WHERE NOT EXISTS (
    SELECT 1 FROM usuarios WHERE numero_empleado = 1
);
