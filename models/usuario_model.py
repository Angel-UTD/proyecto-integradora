"""Modelo de usuarios: login con contraseñas PBKDF2-HMAC-SHA256."""

import hashlib
import hmac
import os

from conexionBD import ErrorBD, conexion
from models.empleado_model import personal_a_ui

ITERACIONES = 260_000
LONGITUD_SAL = 16
LONGITUD_HASH = 32


def hash_contrasena(contrasena):
    """Devuelve sal (32 hex) + hash (64 hex) usando PBKDF2-HMAC-SHA256."""
    sal = os.urandom(LONGITUD_SAL)
    derivada = hashlib.pbkdf2_hmac(
        "sha256",
        str(contrasena).encode("utf-8"),
        sal,
        ITERACIONES,
        dklen=LONGITUD_HASH,
    )
    return sal.hex() + derivada.hex()


def verificar_contrasena(contrasena, almacenada):
    """Compara una contraseña contra el valor sal+hash guardado en MySQL."""
    texto = str(almacenada or "").strip()
    if len(texto) != (LONGITUD_SAL + LONGITUD_HASH) * 2:
        return False
    try:
        sal = bytes.fromhex(texto[: LONGITUD_SAL * 2])
        esperado = texto[LONGITUD_SAL * 2 :]
    except ValueError:
        return False
    derivada = hashlib.pbkdf2_hmac(
        "sha256",
        str(contrasena).encode("utf-8"),
        sal,
        ITERACIONES,
        dklen=LONGITUD_HASH,
    ).hex()
    return hmac.compare_digest(derivada, esperado)


class UsuarioModel:
    """Consulta de usuarios para el inicio de sesión."""

    def verificar(self, numero, password):
        with conexion() as conn:
            cur = conn.cursor(dictionary=True)
            try:
                cur.execute(
                    "SELECT p.numero_empleado, p.nombre1, p.nombre2, "
                    "p.apellido1, p.apellido2, p.CP, p.calle, p.colonia, "
                    "p.estatus, p.telefono, p.correo, p.tipo, p.area, "
                    "p.fecha_ingreso, u.contrasena "
                    "FROM personal p "
                    "INNER JOIN usuarios u "
                    "ON u.numero_empleado = p.numero_empleado "
                    "WHERE p.numero_empleado = %s",
                    (numero,),
                )
                fila = cur.fetchone()
            finally:
                cur.close()
        if not fila:
            return None
        if not verificar_contrasena(password, fila.get("contrasena")):
            return None
        return personal_a_ui(fila)

    def obtener(self, numero):
        with conexion() as conn:
            cur = conn.cursor(dictionary=True)
            try:
                cur.execute(
                    "SELECT numero_empleado, nombre1, nombre2, apellido1, "
                    "apellido2, CP, calle, colonia, estatus, telefono, correo, "
                    "tipo, area, fecha_ingreso FROM personal "
                    "WHERE numero_empleado = %s",
                    (numero,),
                )
                return personal_a_ui(cur.fetchone())
            finally:
                cur.close()

    def cambiar_contrasena(self, numero, password):
        clave = str(password or "")
        if not clave.strip():
            raise ErrorBD(
                "Ingresa una contraseña válida antes de guardar.",
                "Contraseña vacía en cambiar_contrasena",
            )
        try:
            valor = hash_contrasena(clave)
        except Exception as exc:
            raise ErrorBD(
                "No se pudo procesar la contraseña. Intenta de nuevo.",
                str(exc),
            ) from exc

        with conexion() as conn:
            cur = conn.cursor()
            try:
                cur.execute(
                    "INSERT INTO usuarios (numero_empleado, contrasena) "
                    "VALUES (%s, %s) "
                    "ON DUPLICATE KEY UPDATE contrasena = VALUES(contrasena)",
                    (numero, valor),
                )
                return True
            finally:
                cur.close()