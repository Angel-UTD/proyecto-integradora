"""Logo del CADI desde ``assets/logo.png``.

La ruta se calcula a partir de la ubicación de este archivo, así que funciona
sin importar el directorio desde el que se ejecute la aplicación. El original
del sistema actual se usa solo como fuente de la copia: nunca se modifica.
"""

import os

import customtkinter as ctk
from PIL import Image

RUTA = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "logo.png"
)


def dimensiones(alto):
    """Ancho proporcional para un alto dado, según el PNG original."""
    with Image.open(RUTA) as imagen:
        return max(1, round(imagen.width * int(alto) / imagen.height))


def cargar(alto):
    """Devuelve ``(CTkImage, ancho)`` manteniendo las proporciones originales."""
    with Image.open(RUTA) as original:
        imagen = original.convert("RGBA")
        ancho = max(1, round(imagen.width * int(alto) / imagen.height))
    return (
        ctk.CTkImage(light_image=imagen, dark_image=imagen, size=(ancho, int(alto))),
        ancho,
    )
