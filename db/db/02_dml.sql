USE asistencia_db;

INSERT INTO Personal
(numero_empleado, nombre1, nombre2, apellido1, apellido2, CP, calle, colonia, estatus, telefono, correo, tipo, area, especialidad)
VALUES
(1, 'Juan', 'Carlos', 'Perez', 'Lopez', '34000', 'Calle Hidalgo', 'Centro', 'activo', '6181000001', 'juan.perez@example.test', 'docente', 'Matematicas', 'Algebra'),

(2, 'Maria', 'Fernanda', 'Garcia', 'Sanchez', '34010', 'Calle Juarez', 'Esperanza', 'activo', '6181000002', 'maria.garcia@example.test', 'docente', 'Ciencias', 'Biologia'),

(3, 'Luis', 'Alberto', 'Rodriguez', 'Torres', '34020', 'Calle Morelos', 'Insurgentes', 'activo', '6181000003', 'luis.rodriguez@example.test', 'docente', 'Español', 'Literatura'),

(4, 'Ana', 'Sofia', 'Hernandez', 'Diaz', '34030', 'Calle Reforma', 'Guadalupe', 'activo', '6181000004', 'ana.hernandez@example.test', 'docente', 'Historia', 'Historia universal'),

(5, 'Carlos', 'Eduardo', 'Martinez', 'Ruiz', '34040', 'Calle Allende', 'Jardines', 'activo', '6181000005', 'carlos.martinez@example.test', 'docente', 'Ingles', 'Idioma ingles'),

(6, 'Laura', 'Isabel', 'Ramirez', 'Flores', '34050', 'Calle Victoria', 'Las Flores', 'activo', '6181000006', 'laura.ramirez@example.test', 'administrativo', 'Control escolar', NULL),

(7, 'Pedro', 'Antonio', 'Sanchez', 'Cruz', '34060', 'Calle Libertad', 'San Jose', 'activo', '6181000007', 'pedro.sanchez@example.test', 'docente', 'Fisica', 'Fisica general'),

(8, 'Sofia', 'Alejandra', 'Torres', 'Mendoza', '34070', 'Calle Independencia', 'Los Pinos', 'inactivo', '6181000008', 'sofia.torres@example.test', 'docente', 'Quimica', 'Quimica general'),

(9, 'Diego', 'Fernando', 'Flores', 'Morales', '34080', 'Calle 5 de Mayo', 'Centro', 'activo', '6181000009', 'diego.flores@example.test', 'administrativo', 'Direccion', NULL),

(10, 'Elena', 'Patricia', 'Castillo', 'Reyes', '34090', 'Calle Zaragoza', 'El Refugio', 'activo', '6181000010', 'elena.castillo@example.test', 'docente', 'Educacion fisica', 'Deportes');

INSERT INTO Checados
(fecha, hora, tipo, numero_empleado, registro_facial, observacion, estado)
VALUES
('2026-10-01', '07:50:00', 'entrada', 1, UNHEX('01020304'), NULL, 'vigente'),

('2026-10-01', '14:00:00', 'salida', 1, UNHEX('01020304'), NULL, 'vigente'),

('2026-10-01', '08:00:00', 'entrada', 2, UNHEX('02030405'), NULL, 'vigente'),

('2026-10-01', '14:10:00', 'salida', 2, UNHEX('02030405'), NULL, 'vigente'),

('2026-10-01', '07:55:00', 'entrada', 3, UNHEX('03040506'), NULL, 'vigente'),

('2026-10-01', '08:15:00', 'entrada', 4, UNHEX('04050607'), 'Retardo de prueba', 'vigente'),

('2026-10-01', '07:45:00', 'entrada', 5, UNHEX('05060708'), NULL, 'vigente'),

('2026-10-01', '08:05:00', 'entrada', 6, UNHEX('06070809'), NULL, 'vigente'),

('2026-10-01', '07:58:00', 'entrada', 7, UNHEX('0708090A'), NULL, 'vigente'),

('2026-10-01', '08:10:00', 'entrada', 10, UNHEX('08090A0B'), NULL, 'vigente');