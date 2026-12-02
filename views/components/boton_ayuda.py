"""Botón circular de ayuda y su cuadro de diálogo.

Todas las pantallas lo colocan en la esquina inferior derecha. El texto de cada
pantalla vive en ``views/ayuda.py``.
"""

import customtkinter as ctk

from views import ayuda as textos_ayuda
from views.components.dialogos import VentanaModal
from views.theme import COLORES, f

# Nombre de clase -> clave del diccionario de ayuda. Así las pantallas de
# administración no necesitan código extra para tener su botón.
CLAVES_PANTALLA = {
    "LoginView": "login",
    "MenuPrincipal": "menu",
    "CentroAyuda": "ayuda",
    "RegistrarPersonal": "personal",
    "ActualizarPersonal": "personal",
    "ConsultarPersonal": "personal",
    "RegistrarChecado": "checados",
    "ModificarChecado": "checados",
    "HistorialChecados": "checados",
    "EliminarChecado": "checados",
}

_BOTONES = {}


def clave_de(pantalla):
    """Devuelve la clave de ayuda para una instancia de pantalla."""
    clave = getattr(pantalla, "AYUDA_CLAVE", None)
    if clave:
        return clave
    return CLAVES_PANTALLA.get(type(pantalla).__name__, "menu")


def abrir(parent, clave):
    """Abre el cuadro «¿Qué puedo hacer aquí?» para la clave indicada."""
    texto = textos_ayuda.TEXTOS.get(clave)
    if not texto:
        return

    ventana = parent.winfo_toplevel()
    if getattr(ventana, "_ayuda_abierta", False):
        return
    ventana._ayuda_abierta = True
    try:
        VentanaModal(
            parent,
            titulo=textos_ayuda.TITULO,
            mensaje=texto,
            icono_nombre="help",
            ancho_tarjeta=540,
            texto_aceptar=textos_ayuda.BOTON,
        ).mostrar()
    finally:
        ventana._ayuda_abierta = False


def instalar(parent, clave):
    """Crea el botón «?» en la esquina inferior derecha, sin mover el diseño."""
    boton = ctk.CTkButton(
        parent,
        text="?",
        command=lambda: abrir(parent, clave),
        width=48,
        height=48,
        corner_radius=24,
        border_width=0,
        fg_color=COLORES["rojo"],
        hover_color=COLORES["rojo_oscuro"],
        text_color=COLORES["blanco"],
        font=f(22, "bold"),
    )
    boton.place(relx=1.0, rely=1.0, x=-24, y=-20, anchor="se")
    boton.lift()
    _BOTONES[id(parent)] = boton
    return boton
