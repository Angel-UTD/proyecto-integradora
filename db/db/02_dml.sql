-- 02_dml.sql
USE bd_asistencias;

-- Datos ficticios de prueba. No usar información real del personal.
INSERT INTO Personal
(nombre, apellido1, apellido2, CP, calle, colonia, estatus, telefono, tipo, area, especialidad)
VALUES
('DocentePrueba01','ApellidoA','ApellidoB','34000','Calle Ficticia 100','Colonia Prueba','activo','0000000001','docente','Tecnologías','Programación'),
('AdminPrueba01','ApellidoC','ApellidoD','34000','Calle Ficticia 200','Colonia Prueba','activo','0000000002','administrativo','Control Escolar',NULL),
('DocentePrueba02','ApellidoE','ApellidoF','34000','Calle Ficticia 300','Colonia Prueba','inactivo','0000000003','docente','Matemáticas','Álgebra');

-- Se obtienen los identificadores por datos de prueba para evitar asumir IDs autogenerados.
SET @emp1 = (SELECT numero_empleado FROM Personal WHERE telefono='0000000001' LIMIT 1);
SET @emp2 = (SELECT numero_empleado FROM Personal WHERE telefono='0000000002' LIMIT 1);

INSERT INTO Checados (fecha, hora, tipo, numero_empleado, registro_facial)
VALUES
(CURDATE(),'07:00:00','entrada',@emp1,NULL),
(CURDATE(),'14:00:00','salida',@emp1,NULL),
(CURDATE(),'08:00:00','entrada',@emp2,NULL);
