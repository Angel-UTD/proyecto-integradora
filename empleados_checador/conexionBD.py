"""Conexión a la base de datos MySQL de Empleados Checador.

Comparte la base con el Sistema CADI actual, sin modificar su estructura.

Este es el único módulo de Empleados Checador que importa el conector de MySQL. Los
modelos piden aquí su conexión y ejecutan consultas parametrizadas. Las vistas
y los controladores nunca importan el conector.

La configuración se lee del archivo ``.env`` que está junto a este archivo:

    DB_HOST=127.0.0.1
    DB_PORT=3306
    DB_NAME=control_asistencias
    DB_USER=empleados_checador
    DB_PASSWORD=...
"""

import os
from contextlib import contextmanager

import mysql.connector as mysql_connector
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

# Mensaje único para cualquier fallo de conexión (lo pide el flujo de Empleados Checador).
MSG_SIN_CONEXION = "Sin conexión con el servidor, avisa al administrador."

# Códigos de error de MySQL que significan "no se pudo conectar".
_ERRNOS_CONEXION = {2002, 2003, 2005, 2006, 2013}


class ErrorBD(Exception):
    """Error de base de datos con un mensaje pensado para el usuario."""

    def __init__(self, mensaje, detalle=None, es_conexion=False):
        super().__init__(mensaje)
        self.mensaje = mensaje
        self.detalle = detalle
        self.es_conexion = es_conexion


def configuracion():
    """Devuelve los parámetros de conexión tomados de ``.env``."""
    try:
        puerto = int(os.getenv("DB_PORT", "3306") or 3306)
    except ValueError:
        puerto = 3306
    return {
        "host": (os.getenv("DB_HOST") or "127.0.0.1").strip(),
        "port": puerto,
        "user": (os.getenv("DB_USER") or "root").strip(),
        "password": os.getenv("DB_PASSWORD") or "",
        "database": (os.getenv("DB_NAME") or "control_asistencias").strip(),
        "connection_timeout": 5,
        "charset": "utf8mb4",
        "use_pure": True,
    }


def _es_conexion(exc):
    return getattr(exc, "errno", None) in _ERRNOS_CONEXION


def mensaje_error(exc):
    """Traduce un error de MySQL a un mensaje entendible para la interfaz."""
    errno = getattr(exc, "errno", None)
    if errno in _ERRNOS_CONEXION:
        return MSG_SIN_CONEXION
    if errno == 1045:
        return "Sin conexión: revisa DB_USER y DB_PASSWORD en el archivo .env."
    if errno == 1049:
        return "La base de datos 'control_asistencias' no existe. Avisa al administrador."
    if errno == 1146:
        return "Faltan tablas en la base de datos. Avisa al administrador."
    return "Ocurrió un error al acceder a la base de datos."


def obtener_conexion():
    """Abre una conexión nueva a MySQL o lanza ``ErrorBD`` con un mensaje claro."""
    try:
        return mysql_connector.connect(**configuracion())
    except mysql_connector.Error as exc:
        raise ErrorBD(mensaje_error(exc), str(exc), _es_conexion(exc)) from exc


@contextmanager
def conexion():
    """Conexión transaccional: confirma al salir o revierte si algo falla."""
    conn = obtener_conexion()
    try:
        yield conn
    except ErrorBD:
        try:
            conn.rollback()
        except Exception:
            pass
        raise
    except Exception as exc:
        try:
            conn.rollback()
        except Exception:
            pass
        raise ErrorBD(mensaje_error(exc), str(exc), _es_conexion(exc)) from exc
    else:
        try:
            conn.commit()
        except Exception as exc:
            try:
                conn.rollback()
            except Exception:
                pass
            raise ErrorBD(mensaje_error(exc), str(exc), _es_conexion(exc)) from exc
    finally:
        try:
            conn.close()
        except Exception:
            pass
