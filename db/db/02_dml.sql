USE asistencia_db;

-- 10 REGISTROS DE PERSONAL
INSERT INTO Personal VALUES
(1001,'Ana','Lopez','Perez','ana1@example.test','6181000001','docente','Matematicas','Algebra','activo'),
(1002,'Luis','Garcia','Mora','luis2@example.test','6181000002','docente','Ciencias','Biologia','activo'),
(1003,'Marta','Sanchez','Ruiz','marta3@example.test','6181000003','docente','Español','Literatura','activo'),
(1004,'Carlos','Hernandez','Diaz','carlos4@example.test','6181000004','docente','Historia','Historia universal','activo'),
(1005,'Elena','Torres','Vega','elena5@example.test','6181000005','docente','Ingles','Idioma ingles','activo'),
(1006,'Pedro','Ramirez','Cruz','pedro6@example.test','6181000006','administrativo','Control escolar',NULL,'activo'),
(1007,'Sofia','Flores','Luna','sofia7@example.test','6181000007','docente','Fisica','Fisica','activo'),
(1008,'Jorge','Morales','Reyes','jorge8@example.test','6181000008','docente','Quimica','Quimica','inactivo'),
(1009,'Laura','Castillo','Neri','laura9@example.test','6181000009','administrativo','Direccion',NULL,'activo'),
(1010,'Diego','Mendez','Rios','diego10@example.test','6181000010','docente','Deportes','Educacion fisica','activo');

-- 10 REGISTROS DE ROSTROS
-- Son bytes ficticios de prueba, no fotografías ni datos biométricos reales.
INSERT INTO Rostros (numero_empleado, plantilla_facial) VALUES
(1001,UNHEX('01020304')),
(1002,UNHEX('02030405')),
(1003,UNHEX('03040506')),
(1004,UNHEX('04050607')),
(1005,UNHEX('05060708')),
(1006,UNHEX('06070809')),
(1007,UNHEX('0708090A')),
(1008,UNHEX('08090A0B')),
(1009,UNHEX('090A0B0C')),
(1010,UNHEX('0A0B0C0D'));

-- 10 REGISTROS DE USUARIOS
-- Los textos son marcadores, no contraseñas ni hashes válidos.
INSERT INTO Usuarios (usuario,password_hash) VALUES
('admin01','REEMPLAZAR_POR_HASH_01'),
('admin02','REEMPLAZAR_POR_HASH_02'),
('admin03','REEMPLAZAR_POR_HASH_03'),
('admin04','REEMPLAZAR_POR_HASH_04'),
('admin05','REEMPLAZAR_POR_HASH_05'),
('admin06','REEMPLAZAR_POR_HASH_06'),
('admin07','REEMPLAZAR_POR_HASH_07'),
('admin08','REEMPLAZAR_POR_HASH_08'),
('admin09','REEMPLAZAR_POR_HASH_09'),
('admin10','REEMPLAZAR_POR_HASH_10');

-- 10 REGISTROS DE CHECADOS
INSERT INTO Checados
(numero_empleado,fecha,hora,tipo,observacion) VALUES
(1001,'2026-10-01','07:55:00','entrada',NULL),
(1001,'2026-10-01','14:05:00','salida',NULL),
(1002,'2026-10-01','08:02:00','entrada',NULL),
(1002,'2026-10-01','14:00:00','salida',NULL),
(1003,'2026-10-01','07:58:00','entrada',NULL),
(1004,'2026-10-01','08:10:00','entrada','Retardo de prueba'),
(1005,'2026-10-01','07:50:00','entrada',NULL),
(1006,'2026-10-01','08:00:00','entrada',NULL),
(1007,'2026-10-01','08:04:00','entrada',NULL),
(1010,'2026-10-01','08:01:00','entrada',NULL);

-- 10 REGISTROS DE MODIFICACIONES
INSERT INTO Modificaciones
(id_checado,id_usuario,accion,motivo,valores_anteriores,valores_nuevos)
VALUES
(1,1,'MODIFICACION','Correccion de prueba',
JSON_OBJECT('hora','08:05:00'),JSON_OBJECT('hora','07:55:00')),
(2,1,'MODIFICACION','Validacion de salida',
JSON_OBJECT('tipo','salida'),JSON_OBJECT('tipo','salida')),
(3,2,'MODIFICACION','Correccion autorizada',
JSON_OBJECT('hora','08:12:00'),JSON_OBJECT('hora','08:02:00')),
(4,2,'MODIFICACION','Validacion de registro',
JSON_OBJECT('tipo','entrada'),JSON_OBJECT('tipo','salida')),
(5,3,'MODIFICACION','Ajuste de prueba',
JSON_OBJECT('hora','08:08:00'),JSON_OBJECT('hora','07:58:00')),
(6,3,'MODIFICACION','Revision administrativa',
JSON_OBJECT('observacion',NULL),JSON_OBJECT('observacion','Retardo confirmado')),
(7,4,'MODIFICACION','Validacion de checada',
JSON_OBJECT('hora','08:00:00'),JSON_OBJECT('hora','07:50:00')),
(8,4,'MODIFICACION','Correccion de observacion',
JSON_OBJECT('observacion',NULL),JSON_OBJECT('observacion','Registro revisado')),
(9,5,'MODIFICACION','Ajuste de demostracion',
JSON_OBJECT('hora','08:14:00'),JSON_OBJECT('hora','08:04:00')),
(10,5,'MODIFICACION','Validacion de asistencia',
JSON_OBJECT('hora','08:11:00'),JSON_OBJECT('hora','08:01:00'));