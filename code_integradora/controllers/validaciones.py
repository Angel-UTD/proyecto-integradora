"""Validaciones de negocio: fechas, horas y campos de los formularios.

No dependen de CustomTkinter ni de la base de datos; los controladores las
usan antes de llamar a los modelos.
"""

from datetime import datetime

FORMATOS_FECHA = ("%Y/%m/%d", "%d/%m/%Y", "%Y-%m-%d")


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


def correo_valido(texto):
    """Correo básico; vacío permitido y se respeta el formato ya usado en BD."""
    valor = str(texto or "").strip()
    return not valor or "@" in valor


def telefono_valido(texto):
    """Teléfono opcional: permite espacios, +, - y paréntesis."""
    valor = str(texto or "").strip()
    if not valor:
        return True
    digits = "".join(c for c in valor if c.isdigit())
    permitidos = set("0123456789 +-.()")
    return all(c in permitidos for c in valor) and 7 <= len(digits) <= 15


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
