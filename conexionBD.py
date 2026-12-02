"""Conexión única a la base de datos MySQL del Sistema CADI.

Este es el único módulo que importa el conector de MySQL. Los modelos piden
aquí su conexión y ejecutan sus consultas parametrizadas. Las vistas y los
controladores nunca importan el conector.

La configuración se lee de ``.env`` en la raíz del repositorio:

    DB_HOST=127.0.0.1
    DB_PORT=3306
    DB_NAME=control_asistencias
    DB_USER=root
    DB_PASSWORD=
"""

import os
from contextlib import contextmanager

import mysql.connector as mysql_connector
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))


class ErrorBD(Exception):
    """Error de base de datos con un mensaje pensado para el usuario."""

    def __init__(self, mensaje, detalle=None):
        super().__init__(mensaje)
        self.mensaje = mensaje
        self.detalle = detalle


def es_conexion(exc):
    """True si la excepción proviene de un problema de conexión con MySQL.

    Los modelos envuelven el error original en ``ErrorBD``; aquí se revisa la
    causa para que el Checador muestre el aviso de «sin conexión» correcto.
    """
    if isinstance(exc, ErrorBD):
        causa = exc.__cause__
        if causa is not None and causa is not exc:
            return es_conexion(causa)
        texto = f"{exc.detalle or ''} {exc.mensaje or ''}".lower()
    else:
        texto = str(exc).lower()

    codigo = getattr(exc, "errno", None)
    if codigo is None:
        codigo = getattr(getattr(exc, "__cause__", None), "errno", None)
    if codigo in {2002, 2003, 2005, 2006, 2013, 2055}:
        return True
    return any(
        s in texto
        for s in (
            "can't connect",
            "connection refused",
            "lost connection",
            "server has gone away",
            "not connected",
            "no se pudo conectar",
            "no se pudo conectar a la base de datos",
        )
    )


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


def mensaje_error(exc):
    """Traduce un error de MySQL a un mensaje entendible para la interfaz."""
    errno = getattr(exc, "errno", None)
    if errno in (2002, 2003, 2005, 2006, 2013):
        return (
            "No se pudo conectar a la base de datos. "
            "Verifica que MySQL esté encendido en XAMPP (puerto 3306)."
        )
    if errno == 1045:
        return (
            "No se pudo conectar a la base de datos: "
            "revisa DB_USER y DB_PASSWORD en el archivo .env."
        )
    if errno == 1049:
        return (
            "La base de datos 'control_asistencias' no existe. "
            "Impórtala con code_integradora/bd.sql desde phpMyAdmin."
        )
    if errno == 1146:
        return (
            "Faltan tablas en la base de datos. "
            "Importa code_integradora/bd.sql desde phpMyAdmin."
        )
    if errno == 1062:
        return "Ya existe un registro con esos datos (valor duplicado)."
    if errno == 1451:
        return "No se puede eliminar: el registro tiene datos relacionados."
    if errno == 1452:
        return "El número de empleado no existe en la tabla personal."
    if errno == 1406:
        return "Un dato excede el tamaño permitido para su columna."
    if errno == 1264:
        return "Un valor numérico está fuera del rango permitido."
    if errno == 1366:
        return "Un dato contiene caracteres que la base de datos no acepta."
    return "Ocurrió un error al acceder a la base de datos."


def obtener_conexion():
    """Abre una conexión nueva a MySQL o lanza ``ErrorBD`` con un mensaje claro."""
    try:
        return mysql_connector.connect(**configuracion())
    except mysql_connector.Error as exc:
        raise ErrorBD(mensaje_error(exc), str(exc)) from exc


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
        raise ErrorBD(mensaje_error(exc), str(exc)) from exc
    else:
        try:
            conn.commit()
        except Exception as exc:
            try:
                conn.rollback()
            except Exception:
                pass
            raise ErrorBD(mensaje_error(exc), str(exc)) from exc
    finally:
        try:
            conn.close()
        except Exception:
            pass
