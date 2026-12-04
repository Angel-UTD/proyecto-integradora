"""Botón circular de ayuda y su cuadro de diálogo.

Todas las pantallas lo colocan en la esquina inferior derecha. El texto de cada
pantalla vive en ``views/ayuda.py``.
"""

import customtkinter as ctk

from views import ayuda as textos_ayuda
from views.components.dialogos import VentanaModal
from views.theme import COLORES, f

CLAVES_PANTALLA = {
    "LoginView": "login",
    "MenuPrincipal": "menu",
    "CentroAyuda": "ayuda",
    "RegistrarPersonal": "personal_registrar",
    "ActualizarPersonal": "personal_actualizar",
    "ConsultarPersonal": "personal_consultar",
    "EliminarPersonal": "personal_eliminar",
    "RegistrarChecado": "checados_registrar",
    "ModificarChecado": "checados_actualizar",
    "ActualizarChecado": "checados_actualizar",
    "HistorialChecados": "checados_historial",
    "EliminarChecado": "checados_eliminar",
}

_BOTONES = {}


def clave_de(pantalla, clave_explicita=None):
    """Devuelve la clave de ayuda para una instancia de pantalla."""
    if clave_explicita:
        return clave_explicita
    clave = getattr(pantalla, "AYUDA_CLAVE", None)
    if clave:
        return clave
    return CLAVES_PANTALLA.get(type(pantalla).__name__, "menu")


def _ir_centro_ayuda(parent):
    app = getattr(parent, "app", None) or parent.winfo_toplevel()
    if hasattr(app, "show_page"):
        app.show_page("ayuda")


def abrir(parent, clave):
    """Abre el cuadro «¿Qué puedo hacer aquí?» para la clave indicada."""
    texto = textos_ayuda.TEXTOS.get(clave) or textos_ayuda.TEXTOS.get("menu")
    if not texto:
        return

    ventana = parent.winfo_toplevel()
    if getattr(ventana, "_ayuda_abierta", False):
        return
    ventana._ayuda_abierta = True
    try:
        extra = (
            ("Ir al Centro de Ayuda", lambda: _ir_centro_ayuda(parent))
            if clave == "menu"
            else None
        )
        VentanaModal(
            parent,
            titulo=textos_ayuda.TITULO,
            mensaje=texto,
            icono_nombre="help",
            ancho_tarjeta=540,
            texto_aceptar=textos_ayuda.BOTON,
            boton_extra=extra,
        ).mostrar()
    finally:
        ventana._ayuda_abierta = False


def instalar(parent, clave=None):
    """Crea el botón «?» en la esquina inferior derecha, sin mover el diseño."""
    clave_resuelta = clave_de(parent, clave)
    boton = ctk.CTkButton(
        parent,
        text="?",
        command=lambda: abrir(parent, clave_de(parent, clave)),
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
    setattr(parent, "_clave_ayuda", clave_resuelta)
    return boton