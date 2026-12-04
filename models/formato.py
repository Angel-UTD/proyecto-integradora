"""Conversión de los formatos de la interfaz a los tipos de MySQL."""

import re
from datetime import date, datetime, time, timedelta

FORMATOS_FECHA = ("%Y/%m/%d", "%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y")


def fecha_bd(texto):
    """Devuelve ``AAAA-MM-DD`` para una fecha escrita en cualquier formato de la app."""
    if isinstance(texto, datetime):
        return texto.strftime("%Y-%m-%d")
    if isinstance(texto, date):
        return texto.isoformat()
    valor = str(texto or "").strip()
    if not valor:
        return ""
    for formato in FORMATOS_FECHA:
        try:
            return datetime.strptime(valor, formato).strftime("%Y-%m-%d")
        except (TypeError, ValueError):
            continue
    return valor


def hora_bd(texto):
    """Devuelve ``HH:MM:SS`` para horas como 07:02 a. m., 2:03 p. m. o 14:00."""
    if isinstance(texto, time):
        return texto.strftime("%H:%M:%S")
    if isinstance(texto, timedelta):
        total = max(0, int(texto.total_seconds()))
        horas = total // 3600
        minutos = (total % 3600) // 60
        segundos = total % 60
        return f"{horas:02d}:{minutos:02d}:{segundos:02d}"

    valor = str(texto or "").strip().lower()
    if not valor:
        return ""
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
        segundos = int(float(partes[2])) if len(partes) > 2 else 0
    except (TypeError, ValueError, IndexError):
        return str(texto or "").strip()
    if len(partes) > 3:
        return str(texto or "").strip()
    if meridiano:
        if not 1 <= horas <= 12:
            return str(texto or "").strip()
        if meridiano == "pm" and horas != 12:
            horas += 12
        elif meridiano == "am" and horas == 12:
            horas = 0
    if not (0 <= horas <= 23 and 0 <= minutos <= 59 and 0 <= segundos <= 59):
        return str(texto or "").strip()
    return f"{horas:02d}:{minutos:02d}:{segundos:02d}"


def hora_texto(valor):
    """Convierte ``datetime.timedelta``/TIME de MySQL a ``HH:MM:SS``."""
    if isinstance(valor, time):
        return valor.strftime("%H:%M:%S")
    if isinstance(valor, timedelta):
        total = max(0, int(valor.total_seconds()))
        horas = total // 3600
        minutos = (total % 3600) // 60
        segundos = total % 60
        return f"{horas:02d}:{minutos:02d}:{segundos:02d}"

    texto = str(valor or "").strip()
    if not texto:
        return ""
    partes = texto.split(":")
    try:
        horas, minutos = int(partes[0]), int(partes[1])
        segundos = int(float(partes[2].split(".")[0])) if len(partes) > 2 else 0
    except (TypeError, ValueError, IndexError):
        return texto
    if "day" in texto.lower():
        numeros = re.findall(r"\d+", texto)
        if len(numeros) >= 2:
            horas, minutos = int(numeros[0]), int(numeros[1])
            segundos = int(numeros[2]) if len(numeros) > 2 else 0
    return f"{horas:02d}:{minutos:02d}:{segundos:02d}"