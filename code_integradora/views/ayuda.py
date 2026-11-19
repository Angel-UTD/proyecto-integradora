"""Centro de Ayuda: pantalla sin barra lateral con tres módulos y sus vistas."""
import customtkinter as ctk

from data import ayuda
from views.theme import COLORES, FUENTES
from views.components.ui import (
    barra_superior, boton_primario, boton_secundario, icono, tarjeta,
)
from views.pages import BasePage


class CentroAyuda(BasePage):
    def __init__(self, master, app):
        super().__init__(master, app)
        barra_superior(self, app)

        nav = ctk.CTkFrame(self, fg_color="transparent")
        nav.pack(fill="x", padx=20, pady=(10, 0))
        boton_secundario(nav, "← Menú principal",
                         command=lambda: self.app.show_page("menu"),
                         height=28, width=150,
                         font=FUENTES["label"]).pack(anchor="w")

        cabecera = ctk.CTkFrame(self, fg_color="transparent")
        cabecera.pack(fill="x", pady=(14, 10))
        ctk.CTkLabel(cabecera, text=ayuda.TITULO, font=FUENTES["titulo"],
                     text_color=COLORES["texto"]).pack()
        ctk.CTkLabel(cabecera, text=ayuda.SUBTITULO, font=FUENTES["subtitulo"],
                     text_color=COLORES["texto_secundario"]).pack(pady=(4, 0))

        self.zona = ctk.CTkFrame(self, fg_color="transparent")
        self.zona.pack(fill="both", expand=True, padx=24, pady=(0, 24))
        self.mostrar_inicio()

    def _limpiar(self):
        for hijo in self.zona.winfo_children():
            hijo.destroy()

    def mostrar_inicio(self):
        """Muestra las tres tarjetas del Centro de Ayuda."""
        self._limpiar()
        cont = ctk.CTkFrame(self.zona, fg_color="transparent")
        cont.pack(expand=True)
        tarjetas = ctk.CTkFrame(cont, fg_color="transparent")
        tarjetas.pack()

        for i, modulo in enumerate(ayuda.MODULOS):
            card = tarjeta(tarjetas, width=330, height=250,
                           border_color="#F0A0A0")
            card.grid(row=0, column=i, padx=14, pady=10)
            card.grid_propagate(False)

            ctk.CTkLabel(card, text="", image=icono(modulo["icono"], 30),
                         width=56, height=56, fg_color=COLORES["gris_icono"],
                         corner_radius=28).pack(anchor="w", padx=20, pady=(20, 12))
            ctk.CTkLabel(card, text=modulo["titulo"],
                         font=("Segoe UI", 17, "bold"),
                         text_color=COLORES["texto"]).pack(anchor="w", padx=20)
            ctk.CTkLabel(card, text=modulo["descripcion"], font=FUENTES["texto"],
                         text_color=COLORES["texto_secundario"],
                         wraplength=288, justify="left", anchor="w").pack(
                             anchor="w", padx=20, pady=(6, 0))
            boton_primario(card, modulo["boton"],
                           command=lambda k=modulo["key"]: self.mostrar(k),
                           height=36).pack(side="bottom", fill="x",
                                           padx=20, pady=(0, 18))

    def mostrar(self, clave):
        """Abre una vista interna conservando el mismo encabezado."""
        self._limpiar()
        cont = ctk.CTkFrame(self.zona, fg_color="transparent")
        cont.pack(fill="both", expand=True)

        cab = ctk.CTkFrame(cont, fg_color="transparent")
        cab.pack(fill="x", pady=(0, 10))
        boton_secundario(cab, "← Volver al Centro de Ayuda",
                         command=self.mostrar_inicio, height=30, width=220,
                         font=FUENTES["label"]).pack(anchor="w")

        cuerpo = ctk.CTkFrame(cont, fg_color="transparent")
        cuerpo.pack(fill="both", expand=True)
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
            ctk.CTkLabel(fila, text=str(numero), width=34, height=34,
                         fg_color=COLORES["encabezado_tabla"],
                         text_color=COLORES["texto"], corner_radius=17,
                         font=FUENTES["label_bold"]).pack(side="left", padx=(0, 12))
            textos = ctk.CTkFrame(fila, fg_color="transparent")
            textos.pack(side="left", fill="x", expand=True)
            ctk.CTkLabel(textos, text=paso["titulo"], font=FUENTES["label_bold"],
                         text_color=COLORES["texto"], anchor="w").pack(fill="x")
            ctk.CTkLabel(textos, text=paso["descripcion"], font=FUENTES["texto"],
                         text_color=COLORES["texto_secundario"], anchor="w",
                         justify="left", wraplength=760).pack(fill="x", pady=(2, 0))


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
                cab, text=entry["pregunta"], image=icono("chevron_right", 16),
                compound="right", command=lambda i=i: self.alternar(i),
                fg_color="transparent", hover_color=COLORES["fila_hover"],
                text_color=COLORES["texto"], font=FUENTES["label_bold"],
                anchor="w")
            boton.pack(fill="x")
            respuesta = ctk.CTkLabel(
                card, text=entry["respuesta"], font=FUENTES["texto"],
                text_color=COLORES["texto_secundario"], anchor="w",
                justify="left", wraplength=760)
            self.items[i] = {"boton": boton, "respuesta": respuesta,
                             "abierta": False}

    def alternar(self, i):
        item = self.items[i]
        if item["abierta"]:
            item["respuesta"].pack_forget()
            item["boton"].configure(image=icono("chevron_right", 16))
        else:
            item["respuesta"].pack(fill="x", padx=(46, 16), pady=(0, 12))
            item["boton"].configure(image=icono("chevron_down", 16))
        item["abierta"] = not item["abierta"]


class VistaSoporte(ctk.CTkFrame):
    """Datos de contacto leídos desde data/ayuda.py y copia al portapapeles."""

    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        centro = ctk.CTkFrame(self, fg_color="transparent")
        centro.pack(expand=True)
        card = tarjeta(centro, width=560)
        card.pack(padx=20, pady=20)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=28, pady=24)
        ctk.CTkLabel(inner, text="", image=icono("headset", 34), width=64,
                     height=64, fg_color=COLORES["gris_icono"],
                     corner_radius=32).pack(anchor="w")
        ctk.CTkLabel(inner, text="Contacto del administrador",
                     font=("Segoe UI", 18, "bold"),
                     text_color=COLORES["texto"]).pack(anchor="w", pady=(14, 4))
        ctk.CTkLabel(inner,
                     text="Escríbenos o llámanos si necesitas ayuda con el sistema.",
                     font=FUENTES["texto"],
                     text_color=COLORES["texto_secundario"]).pack(anchor="w")

        for texto, clave in (("Correo electrónico", "correo"),
                             ("Teléfono", "telefono"),
                             ("Horario", "horario")):
            fila = ctk.CTkFrame(inner, fg_color="transparent")
            fila.pack(fill="x", pady=(12, 0))
            ctk.CTkLabel(fila, text=texto, font=FUENTES["label"],
                         text_color=COLORES["texto_secundario"],
                         width=160, anchor="w").pack(side="left")
            ctk.CTkLabel(fila, text=ayuda.CONTACTO[clave],
                         font=FUENTES["label_bold"],
                         text_color=COLORES["texto"], anchor="w").pack(side="left")

        boton_primario(inner, "Copiar correo", command=self.copiar_correo,
                       height=36, width=180).pack(anchor="w", pady=(20, 0))
        self.aviso = ctk.CTkLabel(inner, text="", font=FUENTES["label"],
                                  text_color=COLORES["texto_secundario"])
        self.aviso.pack(anchor="w", pady=(6, 0))

    def copiar_correo(self):
        top = self.winfo_toplevel()
        top.clipboard_clear()
        top.clipboard_append(ayuda.CONTACTO["correo"])
        top.update_idletasks()
        self.aviso.configure(text="Correo copiado al portapapeles.")
