-- Ejecutar como administrador de MySQL.

CREATE USER IF NOT EXISTS 'asistencia_app'@'localhost'
IDENTIFIED BY 'Cambiar_Clave_Segura_2026!';

-- Permisos para Personal.
GRANT SELECT, INSERT, UPDATE
ON asistencia_db.Personal
TO 'asistencia_app'@'localhost';

-- Permisos para Rostros.
GRANT SELECT, INSERT, UPDATE
ON asistencia_db.Rostros
TO 'asistencia_app'@'localhost';

-- Permisos para Checados.
GRANT SELECT, INSERT, UPDATE, DELETE
ON asistencia_db.Checados
TO 'asistencia_app'@'localhost';

-- Permisos para Usuarios.
GRANT SELECT, INSERT
ON asistencia_db.Usuarios
TO 'asistencia_app'@'localhost';

-- Permisos para Modificaciones.
GRANT SELECT, INSERT
ON asistencia_db.Modificaciones
TO 'asistencia_app'@'localhost';

FLUSH PRIVILEGES;

-- Verificar permisos.
SHOW GRANTS FOR 'asistencia_app'@'localhost';


-- EJEMPLO DE CONSULTA VULNERABLE:
-- No utilizar concatenación de texto recibido del usuario.
--
-- SELECT * FROM Personal
-- WHERE correo = ' " + correo + " ';


-- EJEMPLO DE CONSULTA SEGURA EN PYTHON:
--
-- cursor.execute(
--     "SELECT numero_empleado, nombre FROM Personal WHERE correo = %s",
--     (correo,)
-- )
