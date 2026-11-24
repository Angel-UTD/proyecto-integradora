"""Tema visual del sistema Checador CADI (tokens del mockup 01-10).

Si se coloca un ``Roboto*.ttf`` en ``code_integradora/assets`` se registra con
``AddFontResourceExW`` y se usa Roboto; si no, se usa Segoe UI (fallback).
"""

import ctypes
import glob
import os


def _cargar_roboto():
    """Registra Roboto desde assets y devuelve el nombre de familia, o None."""
    if os.name != "nt":
        return None
    base = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets")
    patrones = ("Roboto*.ttf", "roboto*.ttf", "Roboto-*.ttf", "*Roboto*.ttf")
    ttfs = []
    for patron in patrones:
        ttfs.extend(glob.glob(os.path.join(base, patron)))
        ttfs.extend(glob.glob(os.path.join(base, "fonts", patron)))
    if not ttfs:
        return None
    try:
        gdi = ctypes.windll.gdi32
        for ruta in dict.fromkeys(ttfs):
            gdi.AddFontResourceExW(str(ruta), 0x10, 0)  # FR_PRIVATE
        return "Roboto"
    except Exception:
        return None


FAMILIA = _cargar_roboto() or "Segoe UI"


def f(size, peso="regular"):
    """Tupla de fuente compatible con CustomTkinter."""
    if FAMILIA == "Roboto":
        return (
            FAMILIA,
            size,
            "bold" if peso in ("bold", "semibold", "medium") else "normal",
        )
    if peso == "semibold":
        return ("Segoe UI Semibold", size)
    return (FAMILIA, size, "bold" if peso == "bold" else "normal")


COLORES = {
    # Base
    "fondo": "#FFFFFF",
    "blanco": "#FFFFFF",
    "rojo": "#D52A2A",
    "rojo_oscuro": "#B82320",
    "amarillo": "#E8E579",
    "amarillo_hover": "#DED970",
    "borde_tarjeta": "#E09292",
    "borde_claro": "#E0E0E0",
    "borde_suave": "#B8B8B8",
    "borde_input": "#B8B8B8",
    "activo_menu": "#E09292",
    # Textos
    "texto": "#2B2B2B",
    "texto_fuerte": "#1F1F1F",
    "texto_menu": "#3A3A3A",
    # Subtítulos y descripciones del mockup van en #1F1F1F.
    "texto_secundario": "#1F1F1F",
    # Solo placeholders y textos auxiliares van en gris.
    "aux": "#808080",
    "flecha": "#979797",
    "obligatorio": "#D52A2A",
    # Tablas y selección
    "encabezado_tabla": "#E09292",
    "encabezado_tabla_texto": "#2B2B2B",
    "fila_seleccionada": "#F9E3E3",
    "fila_hover": "#FCEFEF",
    "separador": "#B8B8B8",
    "linea_tabla": "#D2D2D2",
    # Grises e iconos
    "gris_icono": "#E4E4E4",
    "scrollbar": "#D9D9D9",
    "scrollbar_hover": "#BDBDBD",
    # Aviso de eliminación
    "aviso_fondo": "#F7EDED",
    "aviso_borde": "#BBA2A2",
    "detalle_borde": "#F9E3E3",
    # Chips de acción y de tipo
    "chip_registrar": "#FFF800",
    "chip_actualizar": "#7A6FBF",
    "chip_consultar": "#6ADDB3",
    "chip_eliminar": "#FF543D",
    "chip_texto": "#1F1F1F",
    "chip_tipo": "#FAF8CB",
    # Compatibilidad con claves usadas por el código existente
    "pill_entrada": "#FAF8CB",
    "pill_salida": "#FFFBE6",
    "pill_morado": "#E9D5FF",
    "pill_morado_texto": "#6B21A8",
    "pill_verde": "#D1FAE5",
    "pill_verde_texto": "#065F46",
    "pill_rojo": "#FEE2E2",
    "pill_rojo_texto": "#991B1B",
    "pill_rosa": "#FCE7E7",
    "pill_rosa_texto": "#9F1239",
}

FUENTES = {
    "titulo": f(26, "bold"),
    "bienvenido": f(34, "bold"),
    "reloj": f(34, "bold"),
    "subtitulo": f(14, "regular"),
    "subtitulo_grande": f(16, "regular"),
    "marca": f(11.5, "bold"),
    "marca_sub": f(12, "regular"),
    "seccion": f(26, "bold"),  # alias usado por titulo_pagina
    "label": f(13, "medium"),
    "label_bold": f(13, "semibold"),
    "texto": f(14, "regular"),
    "boton": f(14, "semibold"),
    "menu": f(14, "medium"),
    "menu_small": f(12, "semibold"),  # PERSONAL / CHECADOS / AYUDA
    "tabla_encabezado": f(12, "semibold"),
    "detalle_titulo": f(18, "bold"),
    "detalle_label": f(12, "regular"),
    "detalle_valor": f(14, "medium"),
    "chip": f(12, "medium"),
    "chip_tipo": f(12, "semibold"),
    "chip_tipo_fijo": f(11, "medium"),
    "titulo_tarjeta": f(26, "bold"),
    "titulo_secundario": f(16, "bold"),
    "aviso_titulo": f(14, "semibold"),
    "aviso_texto": f(13, "regular"),
}
