"""Prepara la base de datos sola, sin importar ``bd.sql`` a mano.

Al arrancar la aplicación se asegura de que exista lo mínimo para trabajar:

* la base de datos ``control_asistencias`` y sus cuatro tablas;
* las columnas que usan las consultas actuales (por ejemplo
  ``personal.fecha_ingreso`` en bases creadas con una versión anterior);
* los datos registrados que viajan en el repositorio (``datos_iniciales.json``),
  para que cualquier compañero que haga ``git pull`` vea lo mismo.

Nunca borra ni sobrescribe registros: solo crea lo que falta y usa
``INSERT IGNORE`` para las filas iniciales. Si la base ya está completa, el
arranque no cambia nada.
"""

import json
import os

import mysql.connector

from conexionBD import ErrorBD, configuracion, mensaje_error

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATOS_INICIALES = os.path.join(BASE_DIR, "datos_iniciales.json")

# Definición tolerante para bases nuevas. En bases existentes no se toca el
# esquema salvo las columnas que falten.
TABLAS = {
    "areas": """
        CREATE TABLE IF NOT EXISTS `areas` (
            `id` int(11) NOT NULL AUTO_INCREMENT,
            `nombre` varchar(100) NOT NULL,
            `activo` tinyint(1) NOT NULL DEFAULT 1,
            PRIMARY KEY (`id`),
            UNIQUE KEY `nombre` (`nombre`)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci
    """,
    "personal": """
        CREATE TABLE IF NOT EXISTS `personal` (
            `numero_empleado` int(11) NOT NULL AUTO_INCREMENT,
            `nombre1` varchar(25) NOT NULL DEFAULT '',
            `nombre2` varchar(25) DEFAULT NULL,
            `apellido1` varchar(25) NOT NULL DEFAULT '',
            `apellido2` varchar(25) NOT NULL DEFAULT '',
            `CP` char(5) DEFAULT NULL,
            `calle` varchar(40) DEFAULT NULL,
            `colonia` varchar(40) DEFAULT NULL,
            `estatus` char(10) NOT NULL DEFAULT 'activo',
            `telefono` char(10) NOT NULL DEFAULT '',
            `correo` varchar(60) NOT NULL DEFAULT '',
            `tipo` enum('docente','administrativo') NOT NULL DEFAULT 'docente',
            `area` varchar(30) NOT NULL DEFAULT '',
            `fecha_ingreso` date DEFAULT NULL,
            `especialidad` varchar(30) DEFAULT NULL,
            PRIMARY KEY (`numero_empleado`)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci
    """,
    "checados": """
        CREATE TABLE IF NOT EXISTS `checados` (
            `id_checados` int(11) NOT NULL AUTO_INCREMENT,
            `fecha` date NOT NULL,
            `hora` time NOT NULL,
            `tipo` enum('entrada','salida') NOT NULL,
            `numero_empleado` int(11) NOT NULL,
            `registro_facial` mediumblob DEFAULT NULL,
            `observacion` varchar(100) DEFAULT NULL,
            `estado` enum('vigente','eliminado') NOT NULL DEFAULT 'vigente',
            PRIMARY KEY (`id_checados`),
            KEY `idx_checados_fecha` (`fecha`),
            KEY `idx_checados_estado` (`estado`)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci
    """,
    "usuarios": """
        CREATE TABLE IF NOT EXISTS `usuarios` (
            `numero_empleado` int(11) NOT NULL,
            `contrasena` char(96) NOT NULL,
            PRIMARY KEY (`numero_empleado`)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci
    """,
}

# Columnas que agregaron versiones posteriores del sistema. Si la base viene de
# un ``bd.sql`` viejo, las consultas fallan hasta agregarlas.
COLUMNAS = {
    "personal": {
        "fecha_ingreso": "DATE NULL",
        "especialidad": "VARCHAR(30) NULL",
    },
}


def _datos_iniciales():
    try:
        with open(DATOS_INICIALES, "r", encoding="utf-8") as archivo:
            return json.load(archivo)
    except (OSError, ValueError):
        return {}


def _conectar(con_base=True):
    cfg = configuracion()
    parametros = dict(cfg)
    if con_base:
        parametros["database"] = cfg["database"]
    else:
        parametros.pop("database", None)
    return mysql.connector.connect(**parametros)


def _crear_base():
    cfg = configuracion()
    nombre = (cfg.get("database") or "control_asistencias").strip()
    seguro = "".join(c for c in nombre if c.isalnum() or c == "_")
    if seguro != nombre or not nombre:
        raise ErrorBD(f"Nombre de base de datos no válido: {nombre!r}")
    conn = _conectar(con_base=False)
    try:
        cur = conn.cursor()
        cur.execute(
            f"CREATE DATABASE IF NOT EXISTS `{nombre}` "
            "CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci"
        )
        conn.commit()
    finally:
        conn.close()


def _columnas(conn, tabla):
    cur = conn.cursor()
    cur.execute(f"SHOW COLUMNS FROM `{tabla}`")
    return {fila[0] for fila in cur.fetchall()}


def _asegurar_esquema(conn):
    cur = conn.cursor()
    for sql in TABLAS.values():
        cur.execute(sql)
    conn.commit()

    for tabla, faltantes in COLUMNAS.items():
        existentes = _columnas(conn, tabla)
        for columna, definicion in faltantes.items():
            if columna not in existentes:
                cur.execute(
                    f"ALTER TABLE `{tabla}` ADD COLUMN `{columna}` {definicion}"
                )
    conn.commit()

    # Bases viejas guardaban la fecha de ingreso dentro de ``especialidad``.
    if "especialidad" in _columnas(conn, "personal"):
        cur.execute(
            """
            UPDATE personal
            SET fecha_ingreso = STR_TO_DATE(especialidad, '%Y/%m/%d')
            WHERE fecha_ingreso IS NULL
              AND especialidad REGEXP '^[0-9]{4}/[0-9]{2}/[0-9]{2}$'
            """
        )
    conn.commit()


def _contar(conn, tabla):
    cur = conn.cursor()
    cur.execute(f"SELECT COUNT(*) FROM `{tabla}`")
    fila = cur.fetchone()
    return int(fila[0]) if fila else 0


def _sembrar(conn, datos):
    """Inserta lo que falte. Devuelve un resumen de lo agregado."""
    cur = conn.cursor()
    # Las bases creadas con bd.sql usan ENUM para ``area`` y no aceptan los
    # valores propios en modo estricto. En esta sesión se permite guardarlos
    # como cadena vacía en lugar de abortar la carga.
    cur.execute("SET SESSION sql_mode = ''")
    agregados = {"areas": 0, "personal": 0, "usuarios": 0, "checados": 0}

    for area in datos.get("areas", []):
        cur.execute(
            "INSERT IGNORE INTO areas (id, nombre, activo) VALUES (%s, %s, %s)",
            (area.get("id"), area.get("nombre"), area.get("activo", 1)),
        )
        agregados["areas"] += cur.rowcount

    columnas_personal = _columnas(conn, "personal")
    campos_personal = [
        "numero_empleado",
        "nombre1",
        "nombre2",
        "apellido1",
        "apellido2",
        "CP",
        "calle",
        "colonia",
        "estatus",
        "telefono",
        "correo",
        "tipo",
        "area",
        "fecha_ingreso",
    ]
    campos_personal = [c for c in campos_personal if c in columnas_personal]
    sql_personal = (
        "INSERT IGNORE INTO personal ("
        + ", ".join(campos_personal)
        + ") VALUES ("
        + ", ".join(["%s"] * len(campos_personal))
        + ")"
    )
    for empleado in datos.get("personal", []):
        cur.execute(
            sql_personal, tuple(empleado.get(c) for c in campos_personal)
        )
        agregados["personal"] += cur.rowcount

    for usuario in datos.get("usuarios", []):
        cur.execute(
            "INSERT IGNORE INTO usuarios (numero_empleado, contrasena) "
            "VALUES (%s, %s)",
            (usuario.get("numero_empleado"), usuario.get("contrasena")),
        )
        agregados["usuarios"] += cur.rowcount

    # Los checados solo se siembran si la tabla está vacía: así nunca se
    # duplican los que el compañero ya haya registrado.
    if _contar(conn, "checados") == 0:
        for checado in datos.get("checados", []):
            cur.execute(
                """
                INSERT IGNORE INTO checados
                    (id_checados, fecha, hora, tipo, numero_empleado,
                     observacion, estado)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    checado.get("id_checados"),
                    checado.get("fecha"),
                    checado.get("hora"),
                    checado.get("tipo"),
                    checado.get("numero_empleado"),
                    checado.get("observacion"),
                    checado.get("estado", "vigente"),
                ),
            )
            agregados["checados"] += cur.rowcount
    conn.commit()
    return agregados


def _conectar_o_crear():
    """Conecta a la base del .env; solo la crea si todavía no existe.

    Se evita pedir el privilegio ``CREATE DATABASE`` cuando la base ya está,
    porque algunos equipos usan un usuario restringido solo para la app.
    """
    try:
        return _conectar()
    except mysql.connector.Error as exc:
        texto = str(exc).lower()
        if getattr(exc, "errno", None) == 1049 or "unknown database" in texto:
            _crear_base()
            return _conectar()
        raise


def inicializar_base():
    """Deja la base lista para usarse. Es seguro llamarla en cada arranque."""
    datos = _datos_iniciales()
    try:
        conn = _conectar_o_crear()
    except Exception as exc:
        raise ErrorBD(mensaje_error(exc), str(exc)) from exc

    try:
        _asegurar_esquema(conn)
        return _sembrar(conn, datos)
    except Exception as exc:
        raise ErrorBD(mensaje_error(exc), str(exc)) from exc
    finally:
        try:
            conn.close()
        except Exception:
            pass


if __name__ == "__main__":
    print(inicializar_base())
