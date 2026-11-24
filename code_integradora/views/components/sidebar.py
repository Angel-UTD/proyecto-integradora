"""Barra lateral de navegación (pantallas 03-09), contraíble a 89 px."""

import os
import tkinter.font as tkfont

import customtkinter as ctk
from PIL import Image

from views.theme import COLORES, FUENTES, f
from views.components.ui import icono

ANCHO = 240
ANCHO_MIN = 89


class BarraLateral(ctk.CTkFrame):
    def __init__(self, master, on_navigate, on_logout):
        super().__init__(master, width=ANCHO, corner_radius=0, fg_color=COLORES["rojo"])
        self.pack_propagate(False)
        self.on_navigate = on_navigate
        self.on_logout = on_logout
        self.botones = {}
        self.contraida = False
        self.activa = None
        self._build()

    # ---------------------------------------------------------------- helpers
    def _gap(self, alto):
        esp = ctk.CTkFrame(self, fg_color="transparent", height=alto)
        esp.pack(fill="x")
        esp.pack_propagate(False)

    def _seccion(self, texto):
        if self.contraida:
            self._gap(16)
            return
        ctk.CTkLabel(
            self,
            text=texto,
            font=f(11, "bold"),
            text_color=COLORES["blanco"],
            anchor="w",
        ).pack(fill="x", padx=20, pady=0, ipady=0)
        # La etiqueta mide 16 px de alto en la fuente del mockup.
        self._ultima_seccion = True

    def _btn(self, text, key, nombre_icono, pady=0):
        if self.contraida:
            b = ctk.CTkButton(
                self,
                text="",
                image=icono(nombre_icono, 18),
                width=46,
                height=38,
                command=lambda k=key: self.on_navigate(k),
                fg_color=COLORES["blanco"],
                text_color=COLORES["texto"],
                hover_color=COLORES["fila_hover"],
                corner_radius=4,
                border_width=1,
                border_color=COLORES["borde_input"],
            )
            b.pack(padx=(21, 0), pady=(pady, 0), anchor="nw")
        else:
            b = ctk.CTkButton(
                self,
                text=text,
                image=icono(nombre_icono, 18),
                compound="left",
                command=lambda k=key: self.on_navigate(k),
                fg_color=COLORES["blanco"],
                text_color=COLORES["texto_menu"],
                hover_color=COLORES["fila_hover"],
                corner_radius=4,
                border_width=1,
                border_color=COLORES["borde_input"],
                width=200,
                height=40,
                anchor="w",
                border_spacing=8,
                font=FUENTES["menu"],
            )
            b.pack(padx=(20, 0), pady=(pady, 0), anchor="nw")
        self.botones[key] = b
        if key == self.activa:
            b.configure(
                fg_color=COLORES["activo_menu"],
                hover_color=COLORES["activo_menu"],
                text_color=COLORES["texto_fuerte"],
                font=FUENTES["label_bold"],
            )

    # ------------------------------------------------------------------ build
    def _build(self):
        for hijo in self.winfo_children():
            hijo.destroy()
        self.botones = {}
        self.configure(width=ANCHO_MIN if self.contraida else ANCHO)

        # y=20: hamburguesa 40x40 (y marca 159x40 cuando está expandida)
        cab = ctk.CTkFrame(self, fg_color="transparent", height=40)
        cab.pack(fill="x", padx=(20, 0), pady=(20, 0), anchor="nw")
        cab.pack_propagate(False)
        ctk.CTkButton(
            cab,
            text="",
            image=icono("menu", 18),
            width=40,
            height=40,
            command=self.alternar,
            fg_color=COLORES["blanco"],
            text_color=COLORES["texto"],
            hover_color=COLORES["fila_hover"],
            corner_radius=4,
            border_width=1,
            border_color=COLORES["borde_input"],
        ).pack(side="left")

        if not self.contraida:
            marca = ctk.CTkFrame(
                cab, fg_color=COLORES["blanco"], corner_radius=4, width=159, height=40
            )
            marca.pack(side="left", padx=(5, 0))
            marca.pack_propagate(False)
            fila = ctk.CTkFrame(marca, fg_color="transparent")
            fila.pack(fill="both", expand=True, padx=0, pady=0)
            try:
                base = os.path.join(
                    os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                    "assets",
                )
                ruta = next(
                    (
                        os.path.join(base, n)
                        for n in ("logo.png", "logo.jpg", "logo.jpeg")
                        if os.path.exists(os.path.join(base, n))
                    ),
                    None,
                )
                if ruta:
                    img = Image.open(ruta).convert("RGBA")
                    self._logo = ctk.CTkImage(
                        light_image=img, dark_image=img, size=(28, 28)
                    )
                    ctk.CTkLabel(fila, image=self._logo, text="").pack(
                        side="left", padx=(6, 0)
                    )
            except Exception:
                pass
            textos = ctk.CTkFrame(fila, fg_color="transparent")
            textos.pack(side="left", fill="x", expand=True, padx=(8, 0))
            # 159 - 6 de logo - 28 de escudo - 8 de separación - 2 de margen.
            disponible = 115
            medida = tkfont.Font(font=f(11, "bold"))
            tam = 11 if medida.measure("Control de asistencia") <= disponible else 10
            ctk.CTkLabel(
                textos,
                text="Control de asistencia",
                font=f(tam, "bold"),
                text_color=COLORES["texto_fuerte"],
                anchor="w",
            ).pack(fill="x", pady=0)
            ctk.CTkLabel(
                textos,
                text="Secundaria",
                font=f(tam, "regular"),
                text_color=COLORES["texto_fuerte"],
                anchor="w",
            ).pack(fill="x", pady=0)

        # y=30 -> primer ítem en 90
        self._gap(30)
        self._btn("Menú principal", "menu", "home")

        # 24 px antes de cada rótulo de sección y 8 px después.
        self._gap(24)
        self._seccion("PERSONAL")
        self._gap(8)
        self._btn("Registrar", "p_reg", "user_plus")
        self._btn("Actualizar", "p_act", "refresh", pady=2)
        self._btn("Consultar", "p_con", "search", pady=2)

        self._gap(24)
        self._seccion("CHECADOS")
        self._gap(8)
        self._btn("Registrar", "c_reg", "clock_plus")
        self._btn("Actualizar", "c_act", "pencil", pady=2)
        self._btn("Historial", "c_hist", "history", pady=2)
        self._btn("Eliminar", "c_del", "trash", pady=2)

        self._gap(24)
        self._seccion("AYUDA")
        self._gap(8)
        self._btn("Ayuda", "ayuda", "help")

        # y=740: cerrar sesión abajo
        if self.contraida:
            ctk.CTkButton(
                self,
                text="",
                image=icono("logout", 18),
                width=46,
                height=38,
                command=self.on_logout,
                fg_color=COLORES["amarillo"],
                text_color=COLORES["texto"],
                hover_color=COLORES["amarillo_hover"],
                corner_radius=4,
                border_width=1,
                border_color=COLORES["borde_input"],
            ).pack(side="bottom", anchor="nw", padx=(21, 0), pady=(0, 20))
        else:
            ctk.CTkButton(
                self,
                text="Cerrar sesión",
                image=icono("logout", 18),
                compound="left",
                command=self.on_logout,
                fg_color=COLORES["amarillo"],
                text_color=COLORES["texto"],
                hover_color=COLORES["amarillo_hover"],
                corner_radius=4,
                border_width=1,
                border_color=COLORES["borde_input"],
                width=200,
                height=40,
                anchor="w",
                border_spacing=8,
                font=FUENTES["menu"],
            ).pack(side="bottom", anchor="nw", padx=(20, 0), pady=(0, 20))

    # ---------------------------------------------------------------- actions
    def alternar(self):
        self.contraida = not self.contraida
        self._build()
        self.update_idletasks()

    def set_active(self, key):
        self.activa = key
        for k, b in self.botones.items():
            activo = k == key
            b.configure(
                fg_color=COLORES["activo_menu"] if activo else COLORES["blanco"],
                hover_color=COLORES["activo_menu"] if activo else COLORES["fila_hover"],
                text_color=(
                    COLORES["texto_fuerte"] if activo else COLORES["texto_menu"]
                ),
                font=FUENTES["label_bold"] if activo else FUENTES["menu"],
            )
