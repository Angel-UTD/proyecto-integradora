-- Ejecutar como administrador de MySQL.

USE asistencia_db;

SELECT
    Personal.numero_empleado,
    Personal.nombre1,
    Personal.nombre2,
    Personal.apellido1,
    Personal.apellido2,
    Checados.fecha,
    MIN(CASE WHEN Checados.tipo = 'entrada'
        THEN Checados.hora END) AS hora_entrada,
    MAX(CASE WHEN Checados.tipo = 'salida'
        THEN Checados.hora END) AS hora_salida,
    CASE
        WHEN MAX(CASE WHEN Checados.tipo = 'salida'
            THEN Checados.hora END) IS NULL
        THEN 'Sin salida'
        ELSE 'Completo'
    END AS estado_asistencia
FROM Personal
INNER JOIN Checados
    ON Personal.numero_empleado = Checados.numero_empleado
WHERE Checados.estado = 'vigente'
GROUP BY
    Personal.numero_empleado,
    Personal.nombre1,
    Personal.nombre2,
    Personal.apellido1,
    Personal.apellido2,
    Checados.fecha;



SELECT
    Checados.id_checados,
    Personal.numero_empleado,
    Personal.nombre1,
    Personal.nombre2,
    Personal.apellido1,
    Personal.apellido2,
    Checados.fecha,
    Checados.hora,
    Checados.tipo,
    CASE
        WHEN Checados.registro_facial IS NOT NULL
        THEN 'Registro facial disponible'
        ELSE 'Sin registro facial'
    END AS registro_facial
FROM Personal
INNER JOIN Checados
    ON Personal.numero_empleado = Checados.numero_empleado
WHERE Checados.estado = 'vigente'
ORDER BY Checados.fecha DESC, Checados.hora DESC;