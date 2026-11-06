-- 04_seguridad.sql
-- Ejecutar como administrador de MySQL. Sustituir la contraseña antes de ejecutar.
USE bd_asistencias;

CREATE USER IF NOT EXISTS 'asistencia_app'@'%'
IDENTIFIED BY 'CAMBIAR_POR_UNA_CLAVE_LARGA_Y_UNICA';

GRANT SELECT, INSERT, UPDATE
ON bd_asistencias.* TO 'asistencia_app'@'%';

-- No se concede DELETE: la baja debe conservar el historial y marcar estatus='inactivo'.
-- No se concede DROP, ALTER, CREATE ni privilegios administrativos.
SHOW GRANTS FOR 'asistencia_app'@'%';

-- Las contraseñas de acceso administrativo, si se implementan, deben almacenarse
-- como hash Argon2id o bcrypt desde Python; nunca en texto plano ni en esta tabla.
-- Para evitar SQL injection, utilizar parámetros del conector:
-- cursor.execute("SELECT ... WHERE numero_empleado = %s", (numero_empleado,))
