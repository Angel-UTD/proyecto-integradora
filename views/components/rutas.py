"""Rutas de assets calculadas desde la raíz del proyecto."""

import os

# ``views/components/rutas.py`` -> ``views/components`` -> ``views`` -> raíz.
PROYECTO_DIR = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)
ASSETS_DIR = os.path.join(PROYECTO_DIR, "assets")


def ruta_asset(*partes):
    """Devuelve la ruta a un ícono, fuente o imagen dentro de ``assets``."""
    return os.path.join(ASSETS_DIR, *partes)
