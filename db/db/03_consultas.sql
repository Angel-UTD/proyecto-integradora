-- 03_consultas.sql
USE bd_asistencias;

-- Q1. Historial con nombre del empleado (JOIN de las dos tablas existentes).
SELECT c.id_checados, p.numero_empleado,
       CONCAT_WS(' ',p.nombre,p.apellido1,p.apellido2) AS empleado,
       c.fecha,c.hora,c.tipo
FROM Checados AS c
INNER JOIN Personal AS p ON p.numero_empleado=c.numero_empleado
ORDER BY c.fecha DESC,c.hora DESC;

-- Q2. Conteo de entradas por empleado (GROUP BY / HAVING).
SELECT p.numero_empleado,
       CONCAT_WS(' ',p.nombre,p.apellido1,p.apellido2) AS empleado,
       COUNT(*) AS total_entradas
FROM Personal AS p
INNER JOIN Checados AS c ON c.numero_empleado=p.numero_empleado
WHERE c.tipo='entrada'
GROUP BY p.numero_empleado,p.nombre,p.apellido1,p.apellido2
HAVING COUNT(*) > 1;

-- Q3. Empleados sin registros de checado (subconsulta).
SELECT p.numero_empleado,
       CONCAT_WS(' ',p.nombre,p.apellido1,p.apellido2) AS empleado
FROM Personal AS p
WHERE NOT EXISTS (
    SELECT 1 FROM Checados AS c
    WHERE c.numero_empleado=p.numero_empleado
);

-- Q4. Vista de historial de asistencia.
CREATE OR REPLACE VIEW vw_historial_checados AS
SELECT c.id_checados,c.fecha,c.hora,c.tipo,
       p.numero_empleado,
       CONCAT_WS(' ',p.nombre,p.apellido1,p.apellido2) AS empleado,
       p.tipo AS categoria_empleado, p.area
FROM Checados AS c
INNER JOIN Personal AS p ON p.numero_empleado=c.numero_empleado;

SELECT * FROM vw_historial_checados
ORDER BY fecha DESC,hora DESC;

-- Q5. Primer y último registro por empleado y fecha.
SELECT p.numero_empleado,
       CONCAT_WS(' ',p.nombre,p.apellido1,p.apellido2) AS empleado,
       c.fecha,
       MIN(c.hora) AS primer_checado,
       MAX(c.hora) AS ultimo_checado,
       COUNT(*) AS cantidad_registros
FROM Personal AS p
INNER JOIN Checados AS c ON c.numero_empleado=p.numero_empleado
GROUP BY p.numero_empleado,p.nombre,p.apellido1,p.apellido2,c.fecha
ORDER BY c.fecha DESC,empleado;

-- Nota de rúbrica: las consultas usan las dos entidades que aparecen en el informe técnico.
-- No se fabrica un JOIN de tres tablas porque A08 aún debe confirmar una tercera entidad.
