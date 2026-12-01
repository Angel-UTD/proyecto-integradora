"""Conexión a la base de datos del Sistema CADI.

Este módulo es el único que importa los conectores (``sqlite3``/``mysql``).
Entrega conexiones y crea el esquema: MySQL con ``bd.sql`` y SQLite local con
el mismo conjunto de columnas en sintaxis compatible.
"""

import os
import sqlite3

import mysql.connector as mysql_connector
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CODE_DIR = os.path.join(BASE_DIR, "code_integradora")
SQL_PATH = os.path.join(CODE_DIR, "bd.sql")
DB_PATH = os.path.join(CODE_DIR, "views", "assets", "datos", "local.db")

load_dotenv(os.path.join(BASE_DIR, ".env"))

_CONFIG = None
_READY = False
_WARNED = False
_ULTIMO_ERROR = ""


# --- SQLite (respaldo local) -------------------------------------------------
def get_conn():
    """Abre la base SQLite local (la carpeta se crea si no existe)."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def inicializar_sqlite():
    """Crea las tablas locales y el usuario admin si la base está vacía."""
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("""CREATE TABLE IF NOT EXISTS Personal(
        numero_empleado INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre1 TEXT, nombre2 TEXT, apellido1 TEXT, apellido2 TEXT,
        correo TEXT, cp TEXT, calle TEXT, colonia TEXT,
        estatus TEXT, telefono TEXT, puesto TEXT, area TEXT, fecha_ingreso TEXT,
        password TEXT DEFAULT '1234')""")
    cursor.execute("""CREATE TABLE IF NOT EXISTS Checados(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        numero_empleado INTEGER, nombre TEXT, fecha TEXT, hora TEXT,
        tipo TEXT, observacion TEXT, estado TEXT DEFAULT 'vigente')""")
    cursor.execute("SELECT COUNT(*) as n FROM Personal")
    if cursor.fetchone()["n"] == 0:
        cursor.execute(
            "INSERT INTO Personal(nombre1,apellido1,estatus,puesto,area,password) "
            "VALUES(?,?,?,?,?,?)",
            ("Admin", "Sistema", "Matutino", "Administrativo", "General", "admin"),
        )
    conn.commit()
    conn.close()


# --- MySQL / MariaDB ---------------------------------------------------------
def _configuraciones():
    host = os.getenv("DB_HOST", "127.0.0.1")
    port = int(os.getenv("DB_PORT", "3307") or 3307)
    user = os.getenv("DB_USER", "root")
    password = os.getenv("MYSQL_ROOT_PASSWORD", "")
    dbname = os.getenv("MYSQL_DATABASE", "control_asistencias")

    configs = [(host, port, user, password, dbname)]
    # Si el contenedor no está levantado, permite usar un MariaDB local.
    for alternativa in (
        ("127.0.0.1", 3306, user, "", dbname),
        ("127.0.0.1", 3306, user, password, dbname),
    ):
        if alternativa not in configs:
            configs.append(alternativa)
    return configs


def _conectar(cfg):
    host, port, user, password, dbname = cfg
    # Primero sin base: así se puede crear si todavía no existe.
    conn = mysql_connector.connect(
        host=host, port=port, user=user, password=password, connection_timeout=2
    )
    nombre_seguro = dbname.replace("`", "``")
    cursor = conn.cursor()
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{nombre_seguro}`")
    cursor.close()
    conn.commit()
    conn.close()

    return mysql_connector.connect(
        host=host,
        port=port,
        user=user,
        password=password,
        database=dbname,
        connection_timeout=2,
    )


def _ejecutar_bd_sql(conn):
    """Crea las tablas desde bd.sql solo cuando no existen."""
    cursor = conn.cursor()
    cursor.execute(
        "SELECT 1 FROM information_schema.tables "
        "WHERE table_schema=DATABASE() AND table_name='Personal' LIMIT 1"
    )
    existe = cursor.fetchone()
    cursor.close()
    if existe:
        return

    with open(SQL_PATH, encoding="utf-8") as archivo:
        sentencias = [
            s.strip()
            for s in archivo.read().split(";")
            if s.strip() and not s.strip().startswith("--")
        ]
    cursor = conn.cursor()
    for sentencia in sentencias:
        # Se omite el comentario que precede a cada CREATE.
        sql = "\n".join(
            linea
            for linea in sentencia.splitlines()
            if not linea.strip().startswith("--")
        ).strip()
        if sql:
            cursor.execute(sql)
    cursor.close()
    conn.commit()


def conectar_mysql():
    """Entrega una conexión MySQL; si no hay servidor, devuelve None."""
    global _CONFIG, _READY, _WARNED, _ULTIMO_ERROR
    try:
        configs = [_CONFIG] if _CONFIG else _configuraciones()
    except Exception as exc:
        _ULTIMO_ERROR = str(exc)
        configs = []

    errores = []
    for cfg in configs:
        conn = None
        try:
            conn = _conectar(cfg)
            if not _READY:
                _ejecutar_bd_sql(conn)
                cursor = conn.cursor()
                try:
                    # El historial local tiene correos repetidos.
                    cursor.execute("ALTER TABLE Personal DROP INDEX correo")
                except Exception:
                    pass
                cursor.close()
                conn.commit()
                _READY = True
            _CONFIG = cfg
            return conn
        except Exception as exc:
            errores.append(f"{cfg[0]}:{cfg[1]} -> {exc}")
            if conn is not None:
                try:
                    conn.close()
                except Exception:
                    pass

    _ULTIMO_ERROR = " | ".join(errores)
    if not _WARNED:
        _WARNED = True
        print("Aviso: MySQL no disponible; se usa SQLite local. " + _ULTIMO_ERROR)
    return None


def consultar(conn, sql, params=None, fetch=False, one=False, commit=False):
    """Ejecuta una sentencia y devuelve filas o el último id insertado."""
    cursor = conn.cursor(dictionary=True)
    cursor.execute(sql, params or ())
    if commit:
        conn.commit()
        ultimo = cursor.lastrowid
        cursor.close()
        return ultimo
    if fetch:
        filas = cursor.fetchone() if one else cursor.fetchall()
        cursor.close()
        return filas
    cursor.close()
    return None
