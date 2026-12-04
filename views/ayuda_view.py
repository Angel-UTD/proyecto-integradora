"""Centro de Ayuda: pantalla sin barra lateral con tres módulos y sus vistas."""

import customtkinter as ctk

from views.components import ayuda_textos as ayuda
from views.theme import COLORES, FUENTES, f
from views.components.ui import (
    barra_superior,
    boton_primario,
    boton_secundario,
    icono,
    tarjeta,
    circulo_icono,
)
from views.components.helpers import BasePage


class CentroAyuda(BasePage):
    def __init__(
        self,
        master,
        app,
        empleados=None,
        checados=None,
        reportes=None,
        camara=None,
        auth=None,
    ):
        super().__init__(master, app, empleados, checados, reportes, camara, auth)
        self.app = app
        barra_superior(self, app)

        self.nav = ctk.CTkFrame(self, fg_color="transparent")
        self.nav.pack(fill="x", padx=32, pady=(24, 0))

        self.btn_nav = boton_secundario(
            self.nav,
            "Volver al menú",
            command=self._volver_menu,
            height=40,
            width=165,
            image=icono("volver", 18),
            compound="left",
            font=FUENTES["boton"],
        )
        self.btn_nav.pack(side="left")

        self.zona = ctk.CTkFrame(self, fg_color="transparent")
        self.zona.pack(fill="both", expand=True)
        self.mostrar_inicio()

    def _volver_menu(self):
        self.app.show_page("menu")
        for metodo in ("show_menu", "mostrar_menu", "ir_menu", "volver"):
            fn = getattr(self.app, metodo, None)
            if callable(fn):
                fn()
                return

    def _limpiar(self):
        for hijo in self.zona.winfo_children():
            hijo.destroy()

    def mostrar_inicio(self):
        """Muestra las tres tarjetas del Centro de Ayuda."""
        self.AYUDA_CLAVE="ayuda"
        self._limpiar()
        self.btn_nav.configure(
            text="Volver al menú",
            command=self._volver_menu,
            width=165,
        )

        bloque = ctk.CTkFrame(self.zona, fg_color="transparent")
        bloque.pack(expand=True)

        cabecera = ctk.CTkFrame(bloque, fg_color="transparent")
        cabecera.pack(fill="x")
        ctk.CTkLabel(
            cabecera,
            text=ayuda.TITULO,
            font=FUENTES["bienvenido"],
            text_color="#030712",
        ).pack()
        ctk.CTkLabel(
            cabecera,
            text=ayuda.SUBTITULO,
            font=FUENTES["subtitulo_grande"],
            text_color=COLORES["texto_secundario"],
        ).pack(pady=(8, 0))

        tarjetas = ctk.CTkFrame(bloque, fg_color="transparent")
        tarjetas.pack(pady=(40, 0))

        for i, modulo in enumerate(ayuda.MODULOS):
            card = tarjeta(tarjetas, width=340, height=304)
            card.grid(row=0, column=i, padx=(0, 32) if i < 2 else 0)
            card.grid_propagate(False)
            card.pack_propagate(False)

            inner = ctk.CTkFrame(card, fg_color="transparent")
            inner.pack(fill="both", expand=True, padx=28, pady=28)

            circulo_icono(inner, modulo["icono"], size=72, imagen=40).pack(anchor="w")
            ctk.CTkLabel(
                inner,
                text=modulo["titulo"],
                font=FUENTES["titulo_tarjeta"],
                text_color="#030712",
                anchor="w",
                justify="left",
                wraplength=284,
            ).pack(fill="x", anchor="w", pady=(14, 0))
            ctk.CTkLabel(
                inner,
                text=modulo["descripcion"],
                font=FUENTES["texto"],
                text_color=COLORES["texto_secundario"],
                wraplength=284,
                justify="left",
                anchor="w",
            ).pack(fill="x", anchor="w", pady=(8, 0))
            boton_primario(
                inner,
                modulo["boton"],
                command=lambda k=modulo["key"]: self.mostrar(k),
                height=44,
            ).pack(side="bottom", fill="x", pady=(16, 0))

    def mostrar(self, clave):
        """Abre una vista interna conservando el mismo encabezado."""
        self.AYUDA_CLAVE=f"ayuda_{clave}"
        self._limpiar()
        self.btn_nav.configure(
            text="Volver al Centro de Ayuda",
            command=self.mostrar_inicio,
            width=230,
        )

        cuerpo = ctk.CTkFrame(self.zona, fg_color="transparent")
        cuerpo.pack(fill="both", expand=True, padx=32, pady=(16, 16))
        vistas = {
            "guia": VistaGuia,
            "preguntas": VistaPreguntas,
            "soporte": VistaSoporte,
        }
        vista = vistas.get(clave)
        if vista:
            vista(cuerpo, self).pack(fill="both", expand=True)


class VistaGuia(ctk.CTkFrame):
    """Lista numerada de pasos breves, uno por tarjeta."""

    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.pack(fill="both", expand=True)

        for numero, paso in enumerate(ayuda.GUIA, 1):
            card = tarjeta(scroll)
            card.pack(fill="x", pady=6)
            fila = ctk.CTkFrame(card, fg_color="transparent")
            fila.pack(fill="x", padx=14, pady=12)
            ctk.CTkLabel(
                fila,
                text=str(numero),
                width=34,
                height=34,
                fg_color=COLORES["encabezado_tabla"],
                text_color="#030712",
                corner_radius=17,
                font=FUENTES["label_bold"],
            ).pack(side="left", padx=(0, 12))
            textos = ctk.CTkFrame(fila, fg_color="transparent")
            textos.pack(side="left", fill="x", expand=True)
            ctk.CTkLabel(
                textos,
                text=paso["titulo"],
                font=f(14, "bold"),
                text_color="#030712",
                anchor="w",
            ).pack(fill="x")
            ctk.CTkLabel(
                textos,
                text=paso["descripcion"],
                font=FUENTES["texto"],
                text_color="#374151",
                anchor="w",
                justify="left",
                wraplength=1150,
            ).pack(fill="x", pady=(2, 0))


class VistaPreguntas(ctk.CTkFrame):
    """Preguntas frecuentes en acordeón: cada clic muestra u oculta la respuesta."""

    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        self.items = {}
        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.pack(fill="both", expand=True)

        for i, entry in enumerate(ayuda.PREGUNTAS):
            card = tarjeta(scroll)
            card.pack(fill="x", pady=5)
            cab = ctk.CTkFrame(card, fg_color="transparent")
            cab.pack(fill="x", padx=10, pady=8)
            boton = ctk.CTkButton(
                cab,
                text=entry["pregunta"],
                image=icono("chevron_right", 16),
                compound="right",
                command=lambda i=i: self.alternar(i),
                fg_color="transparent",
                hover_color=COLORES["fila_hover"],
                text_color="#030712",
                font=f(14, "bold"),
                anchor="w",
            )
            boton.pack(fill="x")
            respuesta = ctk.CTkLabel(
                card,
                text=entry["respuesta"],
                font=FUENTES["texto"],
                text_color="#374151",
                anchor="w",
                justify="left",
                wraplength=1150,
            )
            self.items[i] = {"boton": boton, "respuesta": respuesta, "abierta": False}

    def alternar(self, i):
        item = self.items[i]
        if item["abierta"]:
            item["respuesta"].pack_forget()
            item["boton"].configure(image=icono("chevron_right", 16))
        else:
            item["respuesta"].pack(fill="x", padx=(22, 16), pady=(0, 12))
            item["boton"].configure(image=icono("chevron_abajo", 16))
        item["abierta"] = not item["abierta"]


class VistaSoporte(ctk.CTkFrame):
    """Datos de contacto leídos desde ayuda_textos.py y copia al portapapeles."""

    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        centro = ctk.CTkFrame(self, fg_color="transparent")
        centro.pack(expand=True)
        card = tarjeta(centro, width=560)
        card.pack(padx=20, pady=20)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=28, pady=24)
        ctk.CTkLabel(
            inner,
            text="",
            image=icono("headset", 34),
            width=64,
            height=64,
            fg_color=COLORES["gris_icono"],
            corner_radius=32,
        ).pack(anchor="w")
        ctk.CTkLabel(
            inner,
            text="Contacto del administrador",
            font=FUENTES["titulo"],
            text_color="#030712",
        ).pack(anchor="w", pady=(14, 4))
        ctk.CTkLabel(
            inner,
            text="Escríbenos o llámanos si necesitas ayuda con el sistema.",
            font=FUENTES["texto"],
            text_color=COLORES["texto_secundario"],
        ).pack(anchor="w")

        for texto, clave in (
            ("Correo electrónico", "correo"),
            ("Teléfono", "telefono"),
            ("Horario", "horario"),
        ):
            fila = ctk.CTkFrame(inner, fg_color="transparent")
            fila.pack(fill="x", pady=(12, 0))
            ctk.CTkLabel(
                fila,
                text=texto,
                font=FUENTES["label"],
                text_color=COLORES["texto_secundario"],
                width=160,
                anchor="w",
            ).pack(side="left")
            ctk.CTkLabel(
                fila,
                text=ayuda.CONTACTO[clave],
                font=FUENTES["label_bold"],
                text_color="#030712",
                anchor="w",
            ).pack(side="left")

        boton_primario(
            inner, "Copiar correo", command=self.copiar_correo, height=36, width=180
        ).pack(anchor="w", pady=(20, 0))
        self.aviso = ctk.CTkLabel(
            inner,
            text="",
            font=FUENTES["label"],
            text_color=COLORES["texto_secundario"],
        )
        self.aviso.pack(anchor="w", pady=(6, 0))

    def copiar_correo(self):
        top = self.winfo_toplevel()
        top.clipboard_clear()
        top.clipboard_append(ayuda.CONTACTO["correo"])
        top.update_idletasks()
        self.aviso.configure(text="Correo copiado al portapapeles.")