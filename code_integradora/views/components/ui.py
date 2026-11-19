"""Componentes reutilizables UI (CustomTkinter).

Los iconos son PNG de 96x96 generados por ``generar_iconos.py`` y se cargan
una sola vez como ``CTkImage`` para que escalen bien con el DPI.
"""
import os

import customtkinter as ctk
from PIL import Image

from views.theme import COLORES, FUENTES

ICON_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                        "assets", "icons")
_CACHE = {}

# Los nombres antiguos siguen funcionando, pero todo el codigo nuevo usa los
# nombres canonicos de generar_iconos.py.
_ALIAS = {
    "casa": "home",
    "persona": "user",
    "lupa": "search",
    "reloj": "clock_plus",
    "lapiz": "pencil",
    "hoja": "history",
    "excel": "file_excel",
    "pdf": "file_pdf",
    "refrescar": "refresh",
    "basura": "trash",
    "salida": "logout",
    "calendario": "calendar",
    "calendario_arriba": "calendar_up",
    "calendario_abajo": "calendar_down",
    "portapapeles": "clipboard_check",
    "flecha_izq": "chevron_left",
    "flecha_der": "chevron_right",
}


def icono(nombre, size=20):
    """Devuelve un CTkImage en cache desde assets/icons/<nombre>.png."""
    nombre = _ALIAS.get(str(nombre).strip(), str(nombre).strip())
    clave = (nombre, size)
    if clave not in _CACHE:
        ruta = os.path.join(ICON_DIR, f"{nombre}.png")
        if not os.path.exists(ruta):
            raise FileNotFoundError(f"Falta el icono {ruta}")
        img = Image.open(ruta).convert("RGBA")
        _CACHE[clave] = ctk.CTkImage(light_image=img, dark_image=img,
                                     size=(size, size))
    return _CACHE[clave]


# Alias corto para codigo que siga la nomenclatura del documento de iconos.
icon = icono


def tarjeta(parent, **kwargs):
    kwargs.setdefault("border_color", COLORES["borde_tarjeta"])
    return ctk.CTkFrame(parent, fg_color=COLORES["blanco"], border_width=1,
                        corner_radius=8, **kwargs)


def tarjeta_filtros(parent, **kwargs):
    return ctk.CTkFrame(parent, fg_color=COLORES["blanco"], border_width=1,
                        border_color=COLORES["borde_suave"], corner_radius=8, **kwargs)


def boton_primario(parent, text, command=None, **kwargs):
    params = dict(fg_color=COLORES["amarillo"], hover_color=COLORES["amarillo_hover"],
                  text_color="#000000", font=FUENTES["boton"], corner_radius=6, height=40)
    params.update(kwargs)
    return ctk.CTkButton(parent, text=text, command=command, **params)


def boton_secundario(parent, text, command=None, **kwargs):
    params = dict(fg_color=COLORES["blanco"], hover_color="#F3F4F6",
                  text_color=COLORES["texto"], border_width=1, border_color=COLORES["borde_input"],
                  font=FUENTES["boton"], corner_radius=6, height=40)
    params.update(kwargs)
    return ctk.CTkButton(parent, text=text, command=command, **params)


def boton_con_icono(parent, text, nombre_icono, command=None, primario=True, **kwargs):
    fabrica = boton_primario if primario else boton_secundario
    kwargs.setdefault("border_spacing", 8)
    kwargs.setdefault("anchor", "w")
    return fabrica(parent, text=f"   {text}", image=icono(nombre_icono, 20),
                   compound="left", command=command, **kwargs)


def barra_superior(parent, app, texto="Control de asistencia"):
    """Barra roja compartida por el menú principal y el Centro de Ayuda."""
    top = ctk.CTkFrame(parent, fg_color=COLORES["rojo"], height=56, corner_radius=0)
    top.pack(fill="x", side="top")
    top.pack_propagate(False)

    left = ctk.CTkFrame(top, fg_color="transparent")
    left.pack(side="left", padx=16, pady=6)
    try:
        assets = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                              "assets")
        logo = next((os.path.join(assets, n)
                     for n in ("logo.jpg", "logo.jpeg", "logo.png")
                     if os.path.exists(os.path.join(assets, n))), None)
        if logo:
            img = Image.open(logo)
            parent._logo_barra = ctk.CTkImage(light_image=img, dark_image=img,
                                              size=(34, 34))
            ctk.CTkLabel(left, image=parent._logo_barra, text="").pack(
                side="left", padx=(0, 8))
    except Exception:
        pass
    ctk.CTkLabel(left, text=texto, font=("Segoe UI", 14, "bold"),
                 text_color="white").pack(side="left")
    boton_con_icono(top, "Cerrar sesión", "logout", command=app.logout,
                    width=160, height=34).pack(side="right", padx=16, pady=10)
    return top


def boton_excel(parent, command=None, text="Generar Archivo EXCEL", width=210):
    return boton_con_icono(parent, text, "file_excel", command, height=36, width=width)


def boton_pdf(parent, command=None, text="Generar Archivo PDF", width=210):
    return boton_con_icono(parent, text, "file_pdf", command, height=36, width=width)


def campo_con_icono(parent, nombre_icono, placeholder="", ancho=220, **kwargs):
    """Input con el icono DENTRO del borde. Devuelve (caja, entry)."""
    caja = ctk.CTkFrame(parent, fg_color=COLORES["blanco"], border_width=1,
                        border_color=COLORES["borde_input"], corner_radius=6,
                        height=36, width=ancho)
    caja.grid_propagate(False)
    caja.pack_propagate(False)
    caja.grid_columnconfigure(1, weight=1)

    ctk.CTkLabel(caja, text="", image=icono(nombre_icono, 18)).grid(
        row=0, column=0, padx=(10, 6), pady=6)

    entry = ctk.CTkEntry(caja, placeholder_text=placeholder, border_width=0,
                         fg_color="transparent", height=30,
                         text_color=COLORES["texto"],
                         placeholder_text_color=COLORES["texto_secundario"],
                         font=FUENTES["texto"], **kwargs)
    entry.grid(row=0, column=1, sticky="ew", padx=(0, 8), pady=2)
    return caja, entry


def entrada(parent, placeholder="", show=None, **kwargs):
    params = dict(fg_color=COLORES["blanco"], border_color=COLORES["borde_input"],
                  text_color=COLORES["texto"],
                  placeholder_text_color=COLORES["texto_secundario"],
                  corner_radius=6, height=38)
    params.update(kwargs)
    return ctk.CTkEntry(parent, placeholder_text=placeholder, show=show, **params)


def etiqueta(parent, text, bold=False, secundario=False, **kwargs):
    font = FUENTES["label_bold"] if bold else FUENTES["label"]
    color = COLORES["texto_secundario"] if secundario else COLORES["texto"]
    return ctk.CTkLabel(parent, text=text, font=font, text_color=color, **kwargs)


def titulo_pagina(parent, titulo, subtitulo):
    ctk.CTkLabel(parent, text=titulo, font=FUENTES["seccion"],
                 text_color=COLORES["texto"]).pack(anchor="w")
    ctk.CTkLabel(parent, text=subtitulo, font=FUENTES["subtitulo"],
                 text_color=COLORES["texto_secundario"]).pack(anchor="w", pady=(0, 12))


def pill(parent, text, bg, fg):
    return ctk.CTkLabel(parent, text=f"  {text}  ", fg_color=bg, text_color=fg,
                        corner_radius=12, font=("Segoe UI", 10, "bold"))
