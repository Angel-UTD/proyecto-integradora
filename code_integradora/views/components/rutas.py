"""Rutas de assets calculadas desde la carpeta del proyecto."""

import os

VIEWS_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def ruta_asset(*partes):
    """Devuelve la ruta a un ícono, fuente o imagen dentro de ``views/assets``."""
    return os.path.join(VIEWS_DIR, "assets", *partes)
