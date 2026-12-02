"""Lógica de negocio: validar al empleado y registrar entrada o salida.

No sabe nada de Tk ni de la cámara. Recibe el número de empleado que salió del
reconocimiento facial y el tipo elegido en la pantalla 1.
"""

from datetime import datetime

from conexionBD import ErrorBD
from models.checado_model import ChecadoModel
from models.empleado_model import EmpleadoModel

TIPOS = ("entrada", "salida")

MSG_NO_EXISTE = "No encontramos a ese empleado. Avisa al administrador."
MSG_INACTIVO = "Tu registro está inactivo. Avisa al administrador."
MSG_DUPLICADO_ENTRADA = "Ya registraste tu entrada hoy."
MSG_DUPLICADO_SALIDA = "Ya registraste tu salida hoy."
MSG_DUPLICADO = MSG_DUPLICADO_ENTRADA  # compatibilidad con código anterior
MSG_SIN_ENTRADA = "No tienes una entrada registrada hoy"
MSG_SIN_CONEXION = "Sin conexión con el servidor, avisa al administrador."
MSG_ERROR = "No se pudo guardar el registro. Intenta de nuevo."

MENSAJES_DUPLICADO = {
    "entrada": MSG_DUPLICADO_ENTRADA,
    "salida": MSG_DUPLICADO_SALIDA,
}


def hora_12h(instante):
    """Hora amigable tipo ``08:45 a. m.`` a partir de un ``datetime``."""
    sufijo = "a. m." if instante.hour < 12 else "p. m."
    return f"{instante.strftime('%I:%M')} {sufijo}"


class RegistroController:
    """Registra una entrada o salida si el empleado existe y está activo."""

    def __init__(self, empleados=None, checados=None):
        self.empleados = empleados or EmpleadoModel()
        self.checados = checados or ChecadoModel()

    def registrar(self, tipo, numero, ahora=None):
        """Registra ``tipo`` ('entrada' o 'salida') para ``numero``.

        Devuelve ``(estado, datos)``. ``estado`` es uno de: ``ok``,
        ``no_existe``, ``inactivo``, ``duplicado``, ``sin_entrada``,
        ``sin_conexion`` o ``error``.

        En ``ok``, ``datos`` incluye el ``tipo`` guardado, nombre, fecha, hora,
        hora_texto e id. En los demás casos, ``datos`` es el mensaje a mostrar.
        """
        tipo = str(tipo or "").strip().lower()
        if tipo not in TIPOS:
            return "error", MSG_ERROR

        ahora = ahora or datetime.now()
        fecha = ahora.strftime("%Y-%m-%d")
        hora = ahora.strftime("%H:%M:%S")
        try:
            empleado = self.empleados.obtener(numero)
            if not empleado:
                return "no_existe", MSG_NO_EXISTE
            if not empleado.get("activo"):
                return "inactivo", MSG_INACTIVO
            num = empleado.get("numero_empleado")

            if tipo == "salida" and not self.checados.existe_tipo_hoy(
                num, fecha, "entrada"
            ):
                return "sin_entrada", MSG_SIN_ENTRADA
            if self.checados.existe_tipo_hoy(num, fecha, tipo):
                return "duplicado", MENSAJES_DUPLICADO[tipo]

            nuevo_id = self.checados.registrar(tipo, num, fecha, hora)
            return "ok", {
                "numero_empleado": num,
                "nombre": empleado.get("nombre") or str(num),
                "fecha": fecha,
                "hora": hora,
                "hora_texto": hora_12h(ahora),
                "tipo": tipo,
                "id": nuevo_id,
            }
        except ErrorBD as exc:
            if getattr(exc, "es_conexion", False):
                return "sin_conexion", MSG_SIN_CONEXION
            return "error", str(exc) or MSG_ERROR
        except Exception:
            return "error", MSG_ERROR

    def registrar_entrada(self, numero, ahora=None):
        """Compatibilidad: registrar una entrada."""
        return self.registrar("entrada", numero, ahora)

    def registrar_salida(self, numero, ahora=None):
        """Registrar una salida (requiere entrada del mismo día)."""
        return self.registrar("salida", numero, ahora)
