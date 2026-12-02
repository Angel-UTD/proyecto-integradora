"""Pantalla principal del Checador CADI (entrada o salida)."""

import customtkinter as ctk

from views.components import boton_ayuda, logo as logo_cadi
from views.components.ui import icono
from views.theme import COLORES, FUENTES


class ChecadorBienvenidaView(ctk.CTkFrame):
    """Tarjeta centrada con logo, bienvenida y botones Entrada / Salida."""

    AYUDA_CLAVE = "checador"

    def __init__(self, master, on_registrar, on_administrador):
        super().__init__(master, fg_color=COLORES["fondo"])
        self.on_registrar = on_registrar
        self.on_administrador = on_administrador
        self.logo_imagen = None
        self.logo_etiqueta = None
        self.logo_alto = 0
        self.logo_ancho = 0
        self.boton_entrada = None
        self.boton_salida = None
        self.boton_administrador = None
        self._construir()

    def _construir(self):
        self.boton_administrador = ctk.CTkButton(
            self,
            text="Administrador",
            image=icono("logout", 18),
            compound="left",
            command=self.on_administrador,
            width=180,
            height=40,
            corner_radius=8,
            border_width=1,
            border_color=COLORES["borde_input"],
            fg_color=COLORES["amarillo"],
            hover_color=COLORES["amarillo_hover"],
            text_color=COLORES["texto_fuerte"],
            font=FUENTES["boton"],
        )
        self.boton_administrador.place(relx=1.0, y=24, x=-28, anchor="ne")

        ancho, alto = 500, 560
        holder = ctk.CTkFrame(
            self, fg_color="transparent", width=ancho + 24, height=alto + 28
        )
        holder.place(relx=0.5, rely=0.5, anchor="center")
        holder.pack_propagate(False)

        # Sombra suave: un marco gris detrás, ligeramente desplazado.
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

        self._logo(contenido)

        ctk.CTkLabel(
            contenido,
            text="Bienvenido a CADI",
            font=FUENTES["bienvenido"],
            text_color=COLORES["texto"],
        ).pack(pady=(22, 6))
        ctk.CTkLabel(
            contenido,
            text="Registra tu asistencia",
            font=FUENTES["subtitulo_grande"],
            text_color=COLORES["texto_secundario"],
        ).pack()
        ctk.CTkLabel(
            contenido,
            text="¿Qué tipo de registro deseas ingresar?",
            font=FUENTES["label_bold"],
            text_color=COLORES["texto"],
        ).pack(pady=(18, 22))

        botones = ctk.CTkFrame(contenido, fg_color="transparent")
        botones.pack()

        self.boton_entrada = ctk.CTkButton(
            botones,
            text="Entrada",
            command=lambda: self.on_registrar("entrada"),
            font=FUENTES["titulo_secundario"],
            fg_color=COLORES["rojo"],
            hover_color=COLORES["rojo_oscuro"],
            text_color=COLORES["blanco"],
            corner_radius=16,
            width=160,
            height=58,
        )
        self.boton_entrada.grid(row=0, column=0, padx=(0, 7))

        self.boton_salida = ctk.CTkButton(
            botones,
            text="Salida",
            command=lambda: self.on_registrar("salida"),
            font=FUENTES["titulo_secundario"],
            fg_color=COLORES["blanco"],
            hover_color="#FCECEE",
            text_color=COLORES["rojo_oscuro"],
            border_width=2,
            border_color=COLORES["rojo"],
            corner_radius=16,
            width=160,
            height=58,
        )
        self.boton_salida.grid(row=0, column=1, padx=(7, 0))

        boton_ayuda.instalar(self, self.AYUDA_CLAVE)

    def _logo(self, parent):
        self.logo_alto = 100
        try:
            self.logo_imagen, self.logo_ancho = logo_cadi.cargar(self.logo_alto)
            self.logo_etiqueta = ctk.CTkLabel(
                parent, image=self.logo_imagen, text=""
            )
        except Exception:
            self.logo_ancho = 0
            self.logo_etiqueta = ctk.CTkLabel(
                parent,
                text="CADI",
                font=(FUENTES["bienvenido"][0], 40, "bold"),
                text_color=COLORES["rojo"],
            )
        self.logo_etiqueta.pack()
