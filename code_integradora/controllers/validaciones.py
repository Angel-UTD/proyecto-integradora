"""Validaciones de negocio: fechas, horas y campos de los formularios.

No dependen de CustomTkinter ni de la base de datos; los controladores las
usan antes de llamar a los modelos.
"""

import re
from datetime import datetime

FORMATOS_FECHA = ("%Y/%m/%d", "%d/%m/%Y", "%Y-%m-%d")

# Límites de las columnas de la base de datos (un solo lugar para cambiarlos).
MAX_NOMBRE = 25
MAX_APELLIDO = 25
LONGITUD_CP = 5
MAX_CALLE = 40
MAX_COLONIA = 40
LONGITUD_TELEFONO = 10
MAX_CORREO = 60
MAX_AREA = 30
MAX_ESPECIALIDAD = 30
MAX_OBSERVACION = 100


def fecha_valida(texto, obligatoria=False):
    """True si la fecha usa uno de los formatos que ya acepta la app."""
    valor = str(texto or "").strip()
    if not valor:
        return not obligatoria
    for formato in FORMATOS_FECHA:
        try:
            datetime.strptime(valor, formato)
            return True
        except (TypeError, ValueError):
            continue
    return False


def fecha_como_date(texto):
    """Devuelve date o None, sin importar el formato usado en la vista."""
    valor = str(texto or "").strip()
    for formato in FORMATOS_FECHA:
        try:
            return datetime.strptime(valor, formato).date()
        except (TypeError, ValueError):
            continue
    return None


def hora_valida(texto, obligatoria=False):
    """Acepta 07:02 a. m., 2:03 p. m., 14:00 y 14:00:00.

    Se comprueba a mano para no depender del idioma del sistema: ``%p`` de
    ``strptime`` deja de reconocer "am"/"pm" cuando Tk cambia el locale.
    """
    valor = str(texto or "").strip().lower()
    if not valor:
        return not obligatoria
    for original, sustituto in (
        ("a. m.", "am"),
        ("p. m.", "pm"),
        ("a.m.", "am"),
        ("p.m.", "pm"),
        ("a m", "am"),
        ("p m", "pm"),
    ):
        valor = valor.replace(original, sustituto)
    valor = " ".join(valor.split())

    meridiano = ""
    if valor.endswith(" am"):
        valor, meridiano = valor[:-3].strip(), "am"
    elif valor.endswith(" pm"):
        valor, meridiano = valor[:-3].strip(), "pm"

    partes = valor.split(":")
    try:
        horas, minutos = int(partes[0]), int(partes[1])
        segundos = int(partes[2]) if len(partes) > 2 else 0
    except (ValueError, IndexError):
        return False
    if len(partes) > 3 or not (0 <= minutos <= 59 and 0 <= segundos <= 59):
        return False
    if meridiano:
        if not 1 <= horas <= 12:
            return False
        if meridiano == "pm" and horas != 12:
            horas += 12
        elif meridiano == "am" and horas == 12:
            horas = 0
    return 0 <= horas <= 23


def entero_valido(texto, obligatorio=False):
    """Número entero positivo; opcional cuando el campo puede autogenerarse."""
    valor = str(texto or "").strip()
    if not valor:
        return not obligatorio
    return valor.isdigit()


def nombre_valido(texto, obligatorio=True):
    """Solo letras (con acentos) y espacios; no vacío si es obligatorio."""
    valor = str(texto or "").strip()
    if not valor:
        return not obligatorio
    return all(c.isalpha() or c.isspace() for c in valor)


def correo_valido(texto):
    """Formato de correo: usuario@dominio.ext."""
    valor = str(texto or "").strip()
    return bool(re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", valor))


def telefono_valido(texto, obligatorio=False):
    """Exactamente 10 dígitos; se toleran espacios como en el placeholder."""
    valor = str(texto or "").strip()
    if not valor:
        return not obligatorio
    if not all(c.isdigit() or c.isspace() for c in valor):
        return False
    return len("".join(c for c in valor if c.isdigit())) == LONGITUD_TELEFONO


def longitud_valida(texto, maximo, obligatorio=False):
    """True si el texto respeta el máximo de su columna en la base de datos."""
    valor = str(texto or "").strip()
    if not valor:
        return not obligatorio
    return len(valor) <= maximo


def errores_longitud_personal(data):
    """Diccionario campo -> mensaje para los textos que exceden su columna."""
    reglas = (
        ("nombre1", "Nombre", MAX_NOMBRE),
        ("nombre2", "Segundo nombre", MAX_NOMBRE),
        ("apellido1", "Apellido paterno", MAX_APELLIDO),
        ("apellido2", "Apellido materno", MAX_APELLIDO),
        ("calle", "Calle", MAX_CALLE),
        ("colonia", "Colonia", MAX_COLONIA),
        ("correo", "Correo", MAX_CORREO),
        ("area", "Área", MAX_AREA),
        ("especialidad", "Fecha de ingreso", MAX_ESPECIALIDAD),
    )
    errores = {}
    for clave, etiqueta, maximo in reglas:
        if not longitud_valida(data.get(clave), maximo):
            errores[clave] = f"{etiqueta}: máximo {maximo} caracteres."
    return errores


def errores_longitud_checado(data):
    """Diccionario campo -> mensaje para los textos del checado."""
    observacion = str(data.get("observacion") or "").strip()
    if len(observacion) > MAX_OBSERVACION:
        return {
            "observacion": (
                f"La observación debe tener máximo {MAX_OBSERVACION} caracteres."
            )
        }
    return {}


def fecha_no_futura(texto):
    """La fecha no puede ser mayor a hoy (se compara solo la fecha)."""
    fecha = fecha_como_date(texto)
    return fecha is not None and fecha <= datetime.now().date()


def tipo_valido(texto):
    """Entrada/Salida en cualquiera de las capitalizaciones del mockup."""
    return str(texto or "").strip().lower() in ("entrada", "salida")


def rango_valido(desde, hasta):
    """Rango de fechas opcional y ordenado (desde <= hasta)."""
    texto_desde, texto_hasta = str(desde or "").strip(), str(hasta or "").strip()
    if texto_desde and not fecha_valida(texto_desde):
        return False
    if texto_hasta and not fecha_valida(texto_hasta):
        return False
    inicio, fin = fecha_como_date(texto_desde), fecha_como_date(texto_hasta)
    if inicio and fin:
        return inicio <= fin
    return True
