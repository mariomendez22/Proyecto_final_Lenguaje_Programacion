-- phpMyAdmin SQL Dump
-- version 5.1.1deb5ubuntu1
-- https://www.phpmyadmin.net/
--
-- Servidor: localhost:3306
-- Tiempo de generación: 13-12-2026 a las 21:48:55
-- Versión del servidor: 8.0.41-0ubuntu0.22.04.1
-- Versión de PHP: 8.1.2-1ubuntu2.20

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Base de datos: `pruebas_inventario`
--

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `Categoria`
--

CREATE TABLE `Categoria` (
  `id_categoria` int NOT NULL,
  `nombre` varchar(100) NOT NULL,
  `descripcion` varchar(250) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;

--
-- Volcado de datos para la tabla `Categoria`
--

INSERT INTO `Categoria` (`id_categoria`, `nombre`, `descripcion`) VALUES
(1, 'Computadoras', 'Equipos de computo'),
(2, 'Accesorios', 'Perifericos y accesorios'),
(3, 'Redes', 'Equipos de conectividad'),
(4, 'Almacenamiento', 'Dispositivos de almacenamiento'),
(5, 'Tablets', '');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `MovimientoInventario`
--

CREATE TABLE `MovimientoInventario` (
  `id_movimiento` bigint UNSIGNED NOT NULL,
  `id_producto` int NOT NULL,
  `tipo` enum('ENTRADA','SALIDA') NOT NULL,
  `cantidad` int UNSIGNED NOT NULL,
  `motivo` varchar(120) NOT NULL,
  `observaciones` varchar(500) DEFAULT NULL,
  `usuario` varchar(100) NOT NULL,
  `fecha` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Volcado de datos para la tabla `MovimientoInventario`
--

INSERT INTO `MovimientoInventario` (`id_movimiento`, `id_producto`, `tipo`, `cantidad`, `motivo`, `observaciones`, `usuario`, `fecha`) VALUES
(1, 1, 'SALIDA', 1, 'Venta', NULL, 'mario', '2026-12-13 15:03:14'),
(2, 4, 'SALIDA', 4, 'Consumo interno', NULL, 'mario', '2026-12-13 15:55:56');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `Producto`
--

CREATE TABLE `Producto` (
  `id_producto` int NOT NULL,
  `nombre` varchar(100) NOT NULL,
  `precio` decimal(10,2) NOT NULL,
  `precio_original` decimal(12,2) DEFAULT NULL,
  `moneda_original` char(3) NOT NULL DEFAULT 'MXN',
  `tipo_cambio` decimal(18,6) NOT NULL DEFAULT '1.000000',
  `fecha_conversion` datetime DEFAULT NULL,
  `existencia` int NOT NULL,
  `id_categoria` int NOT NULL,
  `id_proveedor` int NOT NULL,
  `stock_minimo` int NOT NULL DEFAULT '5'
) ;

--
-- Volcado de datos para la tabla `Producto`
--

INSERT INTO `Producto` (`id_producto`, `nombre`, `precio`, `precio_original`, `moneda_original`, `tipo_cambio`, `fecha_conversion`, `existencia`, `id_categoria`, `id_proveedor`, `stock_minimo`) VALUES
(1, 'Laptop Lenovo', '9500.00', '9500.00', 'MXN', '1.000000', '2026-12-13 14:21:57', 9, 1, 1, 5),
(2, 'Mouse inalambrico', '250.00', '250.00', 'MXN', '1.000000', '2026-12-13 14:21:57', 30, 2, 2, 5),
(3, 'Teclado mecanico', '850.00', '850.00', 'MXN', '1.000000', '2026-12-13 14:21:57', 15, 2, 1, 5),
(4, 'Router WiFi', '1200.00', '1200.00', 'MXN', '1.000000', '2026-12-13 14:21:57', 4, 3, 3, 5),
(5, 'Switch de red', '750.00', '750.00', 'MXN', '1.000000', '2026-12-13 14:21:57', 12, 3, 3, 5),
(6, 'SSD 500 GB', '650.00', '650.00', 'MXN', '1.000000', '2026-12-13 14:21:57', 20, 4, 2, 5);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `Proveedor`
--

CREATE TABLE `Proveedor` (
  `id_proveedor` int NOT NULL,
  `nombre` varchar(100) NOT NULL,
  `telefono` varchar(20) DEFAULT NULL,
  `correo` varchar(100) DEFAULT NULL,
  `direccion` varchar(250) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;

--
-- Volcado de datos para la tabla `Proveedor`
--

INSERT INTO `Proveedor` (`id_proveedor`, `nombre`, `telefono`, `correo`, `direccion`) VALUES
(1, 'Proveedor A', NULL, NULL, NULL),
(2, 'Proveedor B', NULL, NULL, NULL),
(3, 'Proveedor C', NULL, NULL, NULL);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `Usuario`
--

CREATE TABLE `Usuario` (
  `id_usuario` int NOT NULL,
  `nombre` varchar(100) NOT NULL,
  `usuario` varchar(50) NOT NULL,
  `contrasena_hash` binary(32) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;

--
-- Volcado de datos para la tabla `Usuario`
--

INSERT INTO `Usuario` (`id_usuario`, `nombre`, `usuario`, `contrasena_hash`) VALUES
(1, 'Mario', 'mario', 0x240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9),
(2, 'Gabriel', 'gabriel', 0x240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9);

--
-- Índices para tablas volcadas
--

--
-- Indices de la tabla `Categoria`
--
ALTER TABLE `Categoria`
  ADD PRIMARY KEY (`id_categoria`),
  ADD UNIQUE KEY `nombre` (`nombre`);

--
-- Indices de la tabla `MovimientoInventario`
--
ALTER TABLE `MovimientoInventario`
  ADD PRIMARY KEY (`id_movimiento`),
  ADD KEY `idx_movimiento_producto` (`id_producto`),
  ADD KEY `idx_movimiento_fecha` (`fecha`);

--
-- Indices de la tabla `Producto`
--
ALTER TABLE `Producto`
  ADD PRIMARY KEY (`id_producto`),
  ADD KEY `fk_producto_categoria` (`id_categoria`),
  ADD KEY `fk_producto_proveedor` (`id_proveedor`);

--
-- Indices de la tabla `Proveedor`
--
ALTER TABLE `Proveedor`
  ADD PRIMARY KEY (`id_proveedor`);

--
-- Indices de la tabla `Usuario`
--
ALTER TABLE `Usuario`
  ADD PRIMARY KEY (`id_usuario`),
  ADD UNIQUE KEY `usuario` (`usuario`);

--
-- AUTO_INCREMENT de las tablas volcadas
--

--
-- AUTO_INCREMENT de la tabla `Categoria`
--
ALTER TABLE `Categoria`
  MODIFY `id_categoria` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- AUTO_INCREMENT de la tabla `MovimientoInventario`
--
ALTER TABLE `MovimientoInventario`
  MODIFY `id_movimiento` bigint UNSIGNED NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT de la tabla `Producto`
--
ALTER TABLE `Producto`
  MODIFY `id_producto` int NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `Proveedor`
--
ALTER TABLE `Proveedor`
  MODIFY `id_proveedor` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- AUTO_INCREMENT de la tabla `Usuario`
--
ALTER TABLE `Usuario`
  MODIFY `id_usuario` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- Restricciones para tablas volcadas
--

--
-- Filtros para la tabla `MovimientoInventario`
--
ALTER TABLE `MovimientoInventario`
  ADD CONSTRAINT `fk_movimiento_producto` FOREIGN KEY (`id_producto`) REFERENCES `Producto` (`id_producto`) ON DELETE RESTRICT ON UPDATE CASCADE;

--
-- Filtros para la tabla `Producto`
--
ALTER TABLE `Producto`
  ADD CONSTRAINT `fk_producto_categoria` FOREIGN KEY (`id_categoria`) REFERENCES `Categoria` (`id_categoria`),
  ADD CONSTRAINT `fk_producto_proveedor` FOREIGN KEY (`id_proveedor`) REFERENCES `Proveedor` (`id_proveedor`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
