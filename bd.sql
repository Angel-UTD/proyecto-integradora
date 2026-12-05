-- phpMyAdmin SQL Dump
-- version 5.2.3
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Dec 05, 2026 at 01:09 AM
-- Server version: 10.11.16-MariaDB
-- PHP Version: 8.5.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `control_asistencias`
--

-- --------------------------------------------------------

--
-- Table structure for table `areas`
--

CREATE TABLE `areas` (
  `id` int(11) NOT NULL,
  `nombre` varchar(100) NOT NULL,
  `activo` tinyint(1) NOT NULL DEFAULT 1
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `areas`
--

INSERT INTO `areas` (`id`, `nombre`, `activo`) VALUES
(1, 'Académica', 1),
(2, 'Administración', 1),
(3, 'Dirección', 1),
(4, 'Servicios generales', 1);

-- --------------------------------------------------------

--
-- Table structure for table `checados`
--

CREATE TABLE `checados` (
  `id_checados` int(5) NOT NULL,
  `fecha` date NOT NULL,
  `hora` time NOT NULL,
  `tipo` enum('entrada','salida') NOT NULL,
  `numero_empleado` int(11) NOT NULL,
  `registro_facial` mediumblob DEFAULT NULL,
  `observacion` varchar(100) DEFAULT NULL,
  `estado` enum('vigente','eliminado') NOT NULL DEFAULT 'vigente'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `checados`
--

INSERT INTO `checados` (`id_checados`, `fecha`, `hora`, `tipo`, `numero_empleado`, `registro_facial`, `observacion`, `estado`) VALUES
(1, '2026-12-03', '19:27:00', 'salida', 2, NULL, NULL, 'vigente'),
(2, '2026-12-03', '21:15:00', 'salida', 4, NULL, NULL, 'vigente'),
(3, '2026-12-03', '21:31:27', 'entrada', 1, NULL, NULL, 'vigente'),
(4, '2026-12-04', '08:13:41', 'entrada', 6, NULL, NULL, 'vigente'),
(5, '2026-12-04', '08:13:54', 'salida', 6, NULL, NULL, 'vigente'),
(6, '2026-12-04', '13:28:34', 'entrada', 1, NULL, NULL, 'vigente'),
(7, '2026-12-04', '13:28:55', 'salida', 1, NULL, NULL, 'vigente'),
(8, '2026-12-04', '13:37:00', 'entrada', 1, NULL, NULL, 'eliminado'),
(9, '2026-12-04', '13:42:00', 'entrada', 1, NULL, NULL, 'eliminado'),
(10, '2026-12-04', '16:01:00', 'salida', 1, NULL, NULL, 'vigente'),
(11, '2026-12-04', '16:31:00', 'entrada', 6, NULL, NULL, 'vigente'),
(12, '2026-12-04', '16:37:00', 'entrada', 1, NULL, NULL, 'vigente'),
(13, '2026-12-04', '16:50:00', 'entrada', 10, NULL, NULL, 'vigente');

-- --------------------------------------------------------

--
-- Table structure for table `personal`
--

CREATE TABLE `personal` (
  `numero_empleado` int(5) NOT NULL,
  `nombre1` text NOT NULL,
  `nombre2` text DEFAULT NULL,
  `apellido1` text NOT NULL,
  `apellido2` text NOT NULL,
  `CP` char(5) DEFAULT NULL,
  `calle` varchar(40) DEFAULT NULL,
  `colonia` varchar(40) DEFAULT NULL,
  `estatus` char(10) NOT NULL DEFAULT 'activo',
  `telefono` char(10) NOT NULL DEFAULT '',
  `correo` varchar(60) NOT NULL DEFAULT '',
  `tipo` enum('docente','administrativo') NOT NULL DEFAULT 'docente',
  `area` enum('Académica','Administración','Dirección','Servicios generales') NOT NULL,
  `fecha_ingreso` date DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `personal`
--

INSERT INTO `personal` (`numero_empleado`, `nombre1`, `nombre2`, `apellido1`, `apellido2`, `CP`, `calle`, `colonia`, `estatus`, `telefono`, `correo`, `tipo`, `area`, `fecha_ingreso`) VALUES
(1, 'Admin', NULL, 'Sistema', '', NULL, NULL, NULL, 'activo', '', 'admin@local', 'administrativo', '', NULL),
(2, 'Eliza', 'Samantha', 'Simental', 'Muñoz', '34150', 'General', 'Juan', 'activo', '6183022113', 'eliza@cadi.mx', 'docente', '', '2026-12-01'),
(3, 'Eliza', '', 'Simental', 'Muñoz', '34150', 'General', 'Juan', 'activo', '6183022113', 'emliza@cadi.mx', 'docente', 'Servicios generales', '2026-12-01'),
(4, 'Mar', 'Ana', 'Corral', 'Perez', '34567', 'Churubusco', 'Juan', 'inactivo', '6183333337', 'ana@cadi.mx', 'docente', 'Dirección', '2026-12-01'),
(5, 'Dal', 'Sio', 'Moran', 'Parral', '32457', 'Granadas', 'Peces', 'inactivo', '6180221123', 'dial@cadi.mx', 'administrativo', 'Académica', '2026-12-01'),
(6, 'Carlangas', '', 'Patas', 'Guangas', '12345', 'Siempre Viva Xd', 'Jajajan\'t', 'activo', '1234569270', 'xarlos_xd@xd.com', 'administrativo', 'Administración', '2026-12-04'),
(8, 'Alid', '', 'Trejo', 'Ramos', '30101', 'Emma', 'Cesar', 'inactivo', '6183456787', 'max@gmail.com', 'docente', 'Servicios generales', '2026-12-02'),
(9, 'Alondra', 'Mariela', 'Tomillo', 'Muñoz', '34150', 'General Leon', '5 de Febrero', 'Activo', '6181004154', 'alondra@gmail.com', 'docente', 'Dirección', '2026-12-02'),
(10, 'Erick', 'Sebastian', 'Gallegos', 'Meza', '34139', 'Aldama', 'Barrio Tierra Blanca', 'Inactivo', '6182618386', 'sebas16518@gmail.com', 'administrativo', 'Dirección', '2026-11-02');

-- --------------------------------------------------------

--
-- Table structure for table `usuarios`
--

CREATE TABLE `usuarios` (
  `numero_empleado` int(5) NOT NULL,
  `contrasena` char(96) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `usuarios`
--

INSERT INTO `usuarios` (`numero_empleado`, `contrasena`) VALUES
(1, '74e6c11a083a4670b09d359db2f5f5f5784177b08d18811bc6341f4bba8988d6968d9803723eb55d69e6575c5ace8cc4');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `areas`
--
ALTER TABLE `areas`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `nombre` (`nombre`);

--
-- Indexes for table `checados`
--
ALTER TABLE `checados`
  ADD PRIMARY KEY (`id_checados`),
  ADD KEY `idx_checados_fecha` (`fecha`),
  ADD KEY `idx_checados_estado` (`estado`),
  ADD KEY `fk_checados_personal` (`numero_empleado`);

--
-- Indexes for table `personal`
--
ALTER TABLE `personal`
  ADD PRIMARY KEY (`numero_empleado`);

--
-- Indexes for table `usuarios`
--
ALTER TABLE `usuarios`
  ADD PRIMARY KEY (`numero_empleado`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `areas`
--
ALTER TABLE `areas`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT for table `checados`
--
ALTER TABLE `checados`
  MODIFY `id_checados` int(5) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=14;

--
-- AUTO_INCREMENT for table `personal`
--
ALTER TABLE `personal`
  MODIFY `numero_empleado` int(5) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=11;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `checados`
--
ALTER TABLE `checados`
  ADD CONSTRAINT `fk_checados_personal` FOREIGN KEY (`numero_empleado`) REFERENCES `personal` (`numero_empleado`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `usuarios`
--
ALTER TABLE `usuarios`
  ADD CONSTRAINT `fk_usuarios_personal` FOREIGN KEY (`numero_empleado`) REFERENCES `personal` (`numero_empleado`) ON DELETE CASCADE ON UPDATE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
