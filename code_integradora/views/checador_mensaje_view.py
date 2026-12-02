"""Aviso temporal del Checador CADI."""

import customtkinter as ctk

from views.components import boton_ayuda
from views.theme import COLORES, FUENTES


class ChecadorMensajeView(ctk.CTkFrame):
    """Muestra un mensaje corto y vuelve solo a la pantalla principal."""

    AYUDA_CLAVE = "checador"

    def __init__(self, master, texto, on_fin, segundos=2.4, tipo="info"):
        super().__init__(master, fg_color=COLORES["fondo"])
        self.on_fin = on_fin
        self._after_id = None
        self._construir(texto, tipo)
        self._after_id = self.after(int(segundos * 1000), self._terminar)

    def _construir(self, texto, tipo):
        ancho, alto = 520, 330

        holder = ctk.CTkFrame(
            self, fg_color="transparent", width=ancho + 24, height=alto + 28
        )
        holder.place(relx=0.5, rely=0.5, anchor="center")
        holder.pack_propagate(False)

        ctk.CTkFrame(
            holder,
            fg_color="#E6E6E6",
            corner_radius=30,
            width=ancho,
            height=alto,
        ).place(x=10, y=12)

        tarjeta = ctk.CTkFrame(
            holder,
            fg_color=COLORES["blanco"],
            corner_radius=28,
            border_width=1,
            border_color=COLORES["borde_tarjeta"],
            width=ancho,
            height=alto,
        )
        tarjeta.place(x=0, y=0)
        tarjeta.pack_propagate(False)

        contenido = ctk.CTkFrame(tarjeta, fg_color="transparent")
        contenido.place(relx=0.5, rely=0.5, anchor="center")

        es_error = tipo == "error"
        ctk.CTkLabel(
            contenido,
            text="!" if es_error else "i",
            font=(FUENTES["bienvenido"][0], 54, "bold"),
            text_color=COLORES["rojo"] if es_error else "#059669",
        ).pack()
        ctk.CTkLabel(
            contenido,
            text=texto,
            font=FUENTES["titulo_secundario"],
            text_color=COLORES["rojo"] if es_error else COLORES["texto"],
            wraplength=440,
            justify="center",
        ).pack(pady=(10, 0))

        boton_ayuda.instalar(self, self.AYUDA_CLAVE)

    def _terminar(self):
        self._after_id = None
        if self.winfo_exists():
            self.on_fin()

    def destroy(self):
        if self._after_id is not None:
            try:
                self.after_cancel(self._after_id)
            except Exception:
                pass
            self._after_id = None
        super().destroy()
