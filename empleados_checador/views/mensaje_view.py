"""Aviso temporal (mensaje) que regresa solo a la bienvenida."""

import customtkinter as ctk

from views import tema


class MensajeView(ctk.CTkFrame):
    """Muestra un mensaje corto y vuelve solo a la pantalla 1."""

    def __init__(self, master, texto, on_fin, segundos=2.4, tipo="info"):
        super().__init__(master, fg_color=tema.FONDO)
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
            holder, fg_color=tema.SOMBRA, corner_radius=30, width=ancho, height=alto
        ).place(x=10, y=12)

        tarjeta = ctk.CTkFrame(
            holder,
            fg_color=tema.BLANCO,
            corner_radius=28,
            border_width=1,
            border_color=tema.BORDE,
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
            font=(tema.familia(), 54, "bold"),
            text_color=tema.ROJO if es_error else tema.VERDE,
        ).pack()
        ctk.CTkLabel(
            contenido,
            text=texto,
            font=tema.fuente(20, "bold"),
            text_color=tema.ROJO if es_error else tema.TEXTO,
            wraplength=440,
            justify="center",
        ).pack(pady=(10, 0))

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
