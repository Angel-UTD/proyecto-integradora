"""Componentes reutilizables UI (CustomTkinter)."""
import customtkinter as ctk
from views.theme import COLORES, FUENTES

def tarjeta(parent, **kwargs):
    return ctk.CTkFrame(parent, fg_color=COLORES["blanco"], border_width=1,
                        border_color=COLORES["borde_tarjeta"], corner_radius=12, **kwargs)

def boton_primario(parent, text, command=None, **kwargs):
    params = dict(fg_color=COLORES["amarillo"], hover_color=COLORES["amarillo_hover"],
                  text_color="#000000", font=FUENTES["boton"], corner_radius=8, height=40)
    params.update(kwargs)
    return ctk.CTkButton(parent, text=text, command=command, **params)

def boton_secundario(parent, text, command=None, **kwargs):
    params = dict(fg_color=COLORES["blanco"], hover_color="#F3F4F6",
                  text_color=COLORES["texto"], border_width=1, border_color=COLORES["borde_input"],
                  font=FUENTES["boton"], corner_radius=8, height=40)
    params.update(kwargs)
    return ctk.CTkButton(parent, text=text, command=command, **params)

def entrada(parent, placeholder="", show=None, **kwargs):
    return ctk.CTkEntry(parent, placeholder_text=placeholder, show=show,
                        fg_color=COLORES["blanco"], border_color=COLORES["borde_input"],
                        text_color=COLORES["texto"], placeholder_text_color=COLORES["texto_secundario"],
                        corner_radius=8, height=38, **kwargs)

def etiqueta(parent, text, bold=False, secundario=False, **kwargs):
    font = FUENTES["label_bold"] if bold else FUENTES["label"]
    color = COLORES["texto_secundario"] if secundario else COLORES["texto"]
    return ctk.CTkLabel(parent, text=text, font=font, text_color=color, **kwargs)

def titulo_pagina(parent, titulo, subtitulo):
    ctk.CTkLabel(parent, text=titulo, font=FUENTES["seccion"], text_color=COLORES["texto"]).pack(anchor="w")
    ctk.CTkLabel(parent, text=subtitulo, font=FUENTES["subtitulo"], text_color=COLORES["texto_secundario"]).pack(anchor="w", pady=(0, 12))

def pill(parent, text, bg, fg):
    return ctk.CTkLabel(parent, text=f"  {text}  ", fg_color=bg, text_color=fg,
                        corner_radius=12, font=("Segoe UI", 10, "bold"))

