-- ============================================================================
-- Usuario MySQL de permisos mínimos para Empleados Checador.
--
-- Ejecútalo en phpMyAdmin (pestaña "SQL") o con:
--   mysql -u root -p < docs/usuario_empleados_checador.sql
--
-- CAMBIA 'CAMBIA_ESTA_CLAVE' por una contraseña fuerte ANTES de ejecutar y
-- usa la misma en el archivo .env de Empleados Checador.
--
-- Permisos:
--   * SELECT en personal  -> verificar que el empleado existe y está activo.
--   * SELECT en checados  -> no duplicar la entrada del día.
--   * INSERT en checados  -> registrar la entrada.
-- El reconocimiento facial NO usa MySQL: lee los archivos locales del sistema
-- actual (lbph_model.yml, id_map.json, labels.json), por lo que no necesita
-- permisos adicionales.
-- ============================================================================

CREATE USER IF NOT EXISTS 'empleados_checador'@'127.0.0.1' IDENTIFIED BY 'CAMBIA_ESTA_CLAVE';
CREATE USER IF NOT EXISTS 'empleados_checador'@'localhost' IDENTIFIED BY 'CAMBIA_ESTA_CLAVE';

GRANT SELECT ON control_asistencias.personal TO 'empleados_checador'@'127.0.0.1';
GRANT SELECT, INSERT ON control_asistencias.checados TO 'empleados_checador'@'127.0.0.1';

GRANT SELECT ON control_asistencias.personal TO 'empleados_checador'@'localhost';
GRANT SELECT, INSERT ON control_asistencias.checados TO 'empleados_checador'@'localhost';

FLUSH PRIVILEGES;

-- Comprobación (opcional): debe mostrar solo los permisos otorgados.
SHOW GRANTS FOR 'empleados_checador'@'127.0.0.1';
