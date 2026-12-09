"""Lógica del Checador CADI: entrada y salida por reconocimiento facial.

No conoce Tk ni la cámara: recibe el número de empleado que reconoció la vista
y el tipo elegido por la persona. Todo se guarda en las mismas tablas que usa
la administración, mediante los modelos compartidos.
"""

from datetime import datetime

from conexionBD import ErrorBD, es_conexion
from models.checado_model import ChecadoModel
from models.empleado_model import EmpleadoModel

TIPOS = ("entrada", "salida")

MSG_NO_EXISTE = "No encontramos a ese empleado. Avisa al administrador."
MSG_INACTIVO = "Tu registro está inactivo. Avisa al administrador."
MSG_DUPLICADO_ENTRADA = "Ya registraste tu entrada hoy."
MSG_DUPLICADO_SALIDA = "Ya registraste tu salida hoy."
MSG_SIN_ENTRADA = "No tienes una entrada registrada hoy."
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


def _nombre_empleado(empleado):
    """Nombre completo, tanto para el modelo actual como para fakes de prueba."""
    if empleado.get("nombre_completo"):
        return str(empleado["nombre_completo"]).strip()
    partes = [
        str(empleado.get(campo) or "").strip()
        for campo in ("nombre1", "nombre2", "apellido1", "apellido2")
    ]
    if any(partes):
        return " ".join(p for p in partes if p)
    return str(empleado.get("nombre") or "").strip()


def _activo(empleado):
    """Acepta ``activo`` (modelo anterior) o ``estatus`` (modelo actual)."""
    if "activo" in empleado:
        return bool(empleado.get("activo"))
    return str(empleado.get("estatus") or "").strip().lower() in (
        "activo",
        "activa",
        "1",
        "true",
    )
def _primer_nombre(empleado):
    nombre_completo = _nombre_empleado(empleado)
    if not nombre_completo:
        return ""
    return nombre_completo.split()[0]

def _mensaje_duplicado(empleado, tipo):
    nombre = _primer_nombre(empleado)
    saludo = f"¡Hola {nombre}! " if nombre else "¡Hola! "
    if tipo == "entrada":
        return f"{saludo}Ya registraste tu entrada hoy, no es necesario volver a checarla."
    return f"{saludo}Ya registraste tu salida hoy, no es necesario volver a checarla."

class ChecadorController:
    """Registra una entrada o salida si el empleado existe y está activo."""

    def __init__(self, empleados=None, checados=None):
        self.empleados = empleados or EmpleadoModel()
        self.checados = checados or ChecadoModel()

    def registrar(self, tipo, numero, ahora=None):
        """Registra ``tipo`` ('entrada' o 'salida') para ``numero``.

        Devuelve ``(estado, datos)``. ``estado`` es uno de: ``ok``,
        ``no_existe``, ``inactivo``, ``duplicado``, ``sin_entrada``,
        ``sin_conexion`` o ``error``.

        En ``ok``, ``datos`` incluye el tipo guardado, nombre, fecha, hora,
        hora_texto e id. En los demás casos, ``datos`` es el mensaje visible.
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
            if not _activo(empleado):
                return "inactivo", MSG_INACTIVO
            num = empleado.get("numero_empleado") or numero

            if tipo == "salida" and not self.checados.existe_tipo_en_fecha(
                num, fecha, "entrada"
            ):
                nombre = _primer_nombre(empleado)
                prefijo = f"¡Hola {nombre}! " if nombre else "¡Hola! "
                return "sin_entrada", f"{prefijo}aún no tienes una entrada registrada hoy."

            if self.checados.existe_tipo_en_fecha(num, fecha, tipo):
                return "duplicado", _mensaje_duplicado(empleado, tipo)

            nuevo_id = self.checados.registrar_tipo(num, fecha, hora, tipo)
            return "ok", {
                "numero_empleado": num,
                "nombre": _nombre_empleado(empleado) or str(num),
                "fecha": fecha,
                "hora": hora,
                "hora_texto": hora_12h(ahora),
                "tipo": tipo,
                "id": nuevo_id,
            }
        except ErrorBD as exc:
            if es_conexion(exc) or getattr(exc, "es_conexion", False):
                return "sin_conexion", MSG_SIN_CONEXION
            return "error", str(exc) or MSG_ERROR
        except Exception:
            return "error", MSG_ERROR

    def registrar_entrada(self, numero, ahora=None):
        """Compatibilidad: registrar una entrada."""
        return self.registrar("entrada", numero, ahora)

    def registrar_salida(self, numero, ahora=None):
        """Compatibilidad: registrar una salida (requiere entrada del día)."""
        return self.registrar("salida", numero, ahora)


# Alias conservado para quienes sigan importando el nombre anterior.
RegistroController = ChecadorController