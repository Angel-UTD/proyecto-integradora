"""Carga el logo del CADI desde ``views/assets``.

La ruta se calcula desde la ubicación del proyecto, así que funciona aunque la
aplicación se ejecute desde otra carpeta.
"""

import os

import customtkinter as ctk
from PIL import Image

from views.components.rutas import ruta_asset

NOMBRES = ("logo.png", "logo.jpg", "logo.jpeg")


def ruta_logo():
    """Ruta del primer archivo de logo disponible, o ``None``."""
    for nombre in NOMBRES:
        ruta = ruta_asset(nombre)
        if os.path.exists(ruta):
            return ruta
    return None


def cargar(alto, ancho_max=None):
    """Devuelve ``(CTkImage, ancho)`` respetando las proporciones del original."""
    ruta = ruta_logo()
    if not ruta:
        raise FileNotFoundError("No se encontró el logo del CADI.")
    with Image.open(ruta) as original:
        imagen = original.convert("RGBA")
        ancho = max(1, round(imagen.width * int(alto) / imagen.height))
        if ancho_max is not None:
            ancho = min(int(ancho_max), ancho)
    return (
        ctk.CTkImage(light_image=imagen, dark_image=imagen, size=(ancho, int(alto))),
        ancho,
    )
