-- Migración: agregar la fecha de ingreso a la tabla personal.
-- Solo agrega una columna; no borra ni modifica datos existentes.
--
-- Ejecutar una sola vez sobre una base que ya tenga la tabla personal:
--   mysql -h 127.0.0.1 -u root control_asistencias < docs/migracion_fecha_ingreso.sql
--
-- Si la columna ya existe, MySQL/MariaDB marcará el error 1060 y no hay
-- nada más que hacer.

USE control_asistencias;

ALTER TABLE personal
    ADD COLUMN fecha_ingreso DATE NULL AFTER area;

-- Conserva la fecha que antes se guardaba en ``especialidad`` (si tenía el
-- formato aaaa/mm/dd). La obligatoriedad se exige en la aplicación, no aquí.
UPDATE personal
SET fecha_ingreso = STR_TO_DATE(especialidad, '%Y/%m/%d')
WHERE fecha_ingreso IS NULL
  AND especialidad REGEXP '^[0-9]{4}/[0-9]{2}/[0-9]{2}$';
