-- 03_consultas.sql


SELECT
    Personal.numero_empleado,
    Personal.nombre1,
    Personal.nombre2,
    Personal.apellido1,
    Personal.apellido2,
    Personal.area,
    Personal.tipo
FROM Personal
WHERE Personal.estatus = 'activo'
AND NOT EXISTS (
    SELECT 1
    FROM Checados
    WHERE Checados.numero_empleado = Personal.numero_empleado
    AND Checados.estado = 'vigente'
);