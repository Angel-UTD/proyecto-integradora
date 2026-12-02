"""Pantalla que muestra el resultado y vuelve sola a la bienvenida."""

import customtkinter as ctk

from views.components.ui import tarjeta
from views.theme import COLORES, FUENTES, f


class Resultado(ctk.CTkFrame):
    def __init__(self, master, app, titulo, mensaje="", ok=True, volver=False):
        super().__init__(master, fg_color=COLORES["fondo"])
        self._after_id = None

        card = tarjeta(self)
        card.place(relx=0.5, rely=0.5, anchor="center")

        color = COLORES["texto"] if ok else COLORES["pill_rojo_texto"]
        ctk.CTkLabel(card, text=titulo, font=f(24, "bold"), text_color=color
                     ).pack(padx=60, pady=(40, 8))
        ctk.CTkLabel(card, text=mensaje or " ", font=FUENTES["texto"],
                     text_color=COLORES["texto_secundario"], wraplength=420
                     ).pack(padx=40, pady=(0, 40))

        if volver:  # a los 3.5 segundos regresa a la bienvenida
            self._after_id = self.after(3500, app.mostrar_bienvenida)

    def destroy(self):
        if self._after_id is not None:
            try:
                self.after_cancel(self._after_id)
            except Exception:
                pass
        super().destroy()