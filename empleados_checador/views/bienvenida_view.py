"""Pantalla 1: Bienvenida (entrada o salida)."""

import customtkinter as ctk

from views import logo as logo_view
from views import tema


class BienvenidaView(ctk.CTkFrame):
    """Tarjeta centrada con el logo CADI y los botones Entrada / Salida."""

    def __init__(self, master, on_registrar):
        super().__init__(master, fg_color=tema.FONDO)
        self.on_registrar = on_registrar
        self.logo_imagen = None
        self.logo_etiqueta = None
        self.logo_alto = 0
        self.logo_ancho = 0
        self.boton_entrada = None
        self.boton_salida = None
        self._construir()

    def _construir(self):
        ancho, alto = 480, 560

        holder = ctk.CTkFrame(
            self, fg_color="transparent", width=ancho + 24, height=alto + 28
        )
        holder.place(relx=0.5, rely=0.5, anchor="center")
        holder.pack_propagate(False)

        # Sombra suave: un marco gris detrás, ligeramente desplazado.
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

        self._logo(contenido)

        ctk.CTkLabel(
            contenido,
            text="Bienvenido a CADI",
            font=tema.fuente(30, "bold"),
            text_color=tema.TEXTO,
        ).pack(pady=(22, 6))
        ctk.CTkLabel(
            contenido,
            text="Registra tu asistencia",
            font=tema.fuente(16),
            text_color=tema.TEXTO_SUAVE,
        ).pack()
        ctk.CTkLabel(
            contenido,
            text="¿Qué tipo de registro deseas ingresar?",
            font=tema.fuente(15, "semibold"),
            text_color=tema.TEXTO,
        ).pack(pady=(18, 22))

        botones = ctk.CTkFrame(contenido, fg_color="transparent")
        botones.pack()

        self.boton_entrada = ctk.CTkButton(
            botones,
            text="Entrada",
            command=lambda: self.on_registrar("entrada"),
            font=tema.fuente(18, "bold"),
            fg_color=tema.ROJO,
            hover_color=tema.ROJO_HOVER,
            text_color=tema.BLANCO,
            corner_radius=16,
            width=150,
            height=58,
        )
        self.boton_entrada.grid(row=0, column=0, padx=(0, 6))

        self.boton_salida = ctk.CTkButton(
            botones,
            text="Salida",
            command=lambda: self.on_registrar("salida"),
            font=tema.fuente(18, "bold"),
            fg_color=tema.BLANCO,
            hover_color="#FCECEE",
            text_color=tema.ROJO_HOVER,
            border_width=2,
            border_color=tema.ROJO,
            corner_radius=16,
            width=150,
            height=58,
        )
        self.boton_salida.grid(row=0, column=1, padx=(6, 0))

    def _logo(self, parent):
        self.logo_alto = 100
        try:
            self.logo_imagen, self.logo_ancho = logo_view.cargar(self.logo_alto)
            self.logo_etiqueta = ctk.CTkLabel(
                parent, image=self.logo_imagen, text=""
            )
        except Exception:
            self.logo_ancho = 0
            self.logo_etiqueta = ctk.CTkLabel(
                parent,
                text="CADI",
                font=tema.fuente(40, "bold"),
                text_color=tema.ROJO,
            )
        self.logo_etiqueta.pack()
