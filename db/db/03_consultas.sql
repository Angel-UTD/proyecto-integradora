-- 03_consultas.sql
USE bd_asistencia;

-- Q1 | CU-04
-- Consultar checadas por empleado y periodo.

SELECT
    p.numero_empleado,
    p.nombre,
    p.apellido1,
    c.fecha,
    c.hora,
    c.tipo
FROM Personal p
INNER JOIN Checados c
ON p.numero_empleado = c.numero_empleado
WHERE c.fecha BETWEEN '2026-10-01' AND '2026-10-31'
AND c.estado = 'vigente';


-- Q2 | CU-04
-- Empleados con tres o más checadas.

SELECT
    p.numero_empleado,
    p.nombre,
    COUNT(c.id_checado) AS total_checadas
FROM Personal p
INNER JOIN Checados c
ON p.numero_empleado = c.numero_empleado
WHERE c.estado = 'vigente'
GROUP BY p.numero_empleado, p.nombre
HAVING COUNT(c.id_checado) >= 3;


-- Q3 | CU-06
-- Empleados activos sin checadas.

SELECT
    p.numero_empleado,
    p.nombre,
    p.apellido1
FROM Personal p
WHERE p.estatus = 'activo'
AND NOT EXISTS (
    SELECT 1
    FROM Checados c
    WHERE c.numero_empleado = p.numero_empleado
    AND c.estado = 'vigente'
);


-- Q4 | CU-05
-- Reporte de asistencia y horas trabajadas.

SELECT
    p.numero_empleado,
    p.nombre,
    c.fecha,
    MIN(CASE WHEN c.tipo='entrada' THEN c.hora END) AS entrada,
    MAX(CASE WHEN c.tipo='salida' THEN c.hora END) AS salida,
    CASE
        WHEN MAX(CASE WHEN c.tipo='salida' THEN c.hora END) IS NULL
        THEN 0
        ELSE ROUND(
            TIME_TO_SEC(
                TIMEDIFF(
                    MAX(CASE WHEN c.tipo='salida' THEN c.hora END),
                    MIN(CASE WHEN c.tipo='entrada' THEN c.hora END)
                )
            ) / 3600, 2
        )
    END AS horas_trabajadas
FROM Personal p
INNER JOIN Checados c
ON p.numero_empleado = c.numero_empleado
WHERE c.estado = 'vigente'
GROUP BY p.numero_empleado, p.nombre, c.fecha;


-- Q5 | CU-02
-- Consultar modificaciones y usuario responsable.

SELECT
    c.id_checado,
    p.numero_empleado,
    p.nombre,
    c.fecha,
    c.hora,
    m.accion,
    m.motivo,
    u.usuario AS usuario_responsable,
    m.fecha_modificacion
FROM Personal p
INNER JOIN Checados c
ON p.numero_empleado = c.numero_empleado
INNER JOIN Modificaciones m
ON c.id_checado = m.id_checado
INNER JOIN Usuarios u
ON m.id_usuario = u.id_usuario;