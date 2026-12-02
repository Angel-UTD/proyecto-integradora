"""Pantalla de agradecimiento del Checador CADI (sin botón de ayuda)."""

import customtkinter as ctk

from views.components import logo as logo_cadi
from views.theme import COLORES, FUENTES


class ChecadorGraciasView(ctk.CTkFrame):
    """Muestra el nombre y la hora; vuelve sola a la pantalla principal."""

    def __init__(self, master, datos, on_fin, segundos=3):
        super().__init__(master, fg_color=COLORES["fondo"])
        self.on_fin = on_fin
        self._after_id = None
        self.logo_imagen = None
        self.logo_etiqueta = None
        self.logo_alto = 0
        self.logo_ancho = 0
        self.mensaje = ""
        self._construir(datos)
        self._after_id = self.after(int(segundos * 1000), self._terminar)

    def _construir(self, datos):
        ancho, alto = 500, 470
        es_salida = str(datos.get("tipo", "entrada")).lower() == "salida"
        self.mensaje = (
            "¡Gracias por usar nuestro sistema, hasta pronto!"
            if es_salida
            else "¡Gracias por usar nuestro sistema!"
        )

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

        self.logo_alto = 56
        try:
            self.logo_imagen, self.logo_ancho = logo_cadi.cargar(self.logo_alto)
            self.logo_etiqueta = ctk.CTkLabel(
                contenido, image=self.logo_imagen, text=""
            )
        except Exception:
            self.logo_ancho = 0
            self.logo_etiqueta = ctk.CTkLabel(
                contenido,
                text="✓",
                font=(FUENTES["bienvenido"][0], 42, "bold"),
                text_color="#059669",
            )
        self.logo_etiqueta.pack()

        ctk.CTkLabel(
            contenido,
            text=self.mensaje,
            font=FUENTES["titulo_secundario"],
            text_color=COLORES["texto"],
            wraplength=420,
            justify="center",
        ).pack(pady=(10, 18))
        ctk.CTkLabel(
            contenido,
            text=datos.get("nombre", ""),
            font=FUENTES["titulo"],
            text_color=COLORES["rojo"],
            wraplength=420,
            justify="center",
        ).pack()
        etiqueta_hora = "Hora de salida:" if es_salida else "Hora registrada:"
        ctk.CTkLabel(
            contenido,
            text=f"{etiqueta_hora} {datos.get('hora_texto') or datos.get('hora', '')}",
            font=FUENTES["texto"],
            text_color=COLORES["texto_secundario"],
        ).pack(pady=(10, 0))
        ctk.CTkLabel(
            contenido,
            text="Esta pantalla se cerrará automáticamente",
            font=FUENTES["subtitulo"],
            text_color=COLORES["aux"],
        ).pack(pady=(24, 0))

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
