"""Tokens visuales de Empleados Checador (rojo corporativo + blanco, tipo Inter)."""

import tkinter.font as tkfont

ROJO = "#D6202B"
ROJO_HOVER = "#B71B25"
BLANCO = "#FFFFFF"
FONDO = "#F6F6F6"
TEXTO = "#1F1F1F"
TEXTO_SUAVE = "#5A5A5A"
BORDE = "#ECECEC"
SOMBRA = "#E4E4E4"
VERDE = "#1E9E5A"
GRIS = "#8A8A8A"
GRIS_HOVER = "#6F6F6F"


def familia():
    """Inter si está instalada; si no, Segoe UI (mismo criterio que el mockup)."""
    try:
        disponibles = set(tkfont.families())
    except Exception:
        disponibles = set()
    for nombre in ("Inter", "Segoe UI"):
        if nombre in disponibles:
            return nombre
    return "Segoe UI"


def fuente(tamano, peso="normal"):
    """Tupla de fuente compatible con CustomTkinter."""
    negrita = peso in ("bold", "semibold")
    return (familia(), tamano, "bold") if negrita else (familia(), tamano)
