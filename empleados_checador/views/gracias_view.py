"""Pantalla 3: Agradecimiento (entrada o salida)."""

import customtkinter as ctk

from views import logo as logo_view
from views import tema


class GraciasView(ctk.CTkFrame):
    """Muestra el nombre y la hora; vuelve sola a la bienvenida."""

    def __init__(self, master, datos, on_fin, segundos=3):
        super().__init__(master, fg_color=tema.FONDO)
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
        ancho, alto = 480, 470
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

        self.logo_alto = 56
        try:
            self.logo_imagen, self.logo_ancho = logo_view.cargar(self.logo_alto)
            self.logo_etiqueta = ctk.CTkLabel(
                contenido, image=self.logo_imagen, text=""
            )
        except Exception:
            self.logo_ancho = 0
            self.logo_etiqueta = ctk.CTkLabel(
                contenido,
                text="✓",
                font=(tema.familia(), 42, "bold"),
                text_color=tema.VERDE,
            )
        self.logo_etiqueta.pack()

        ctk.CTkLabel(
            contenido,
            text=self.mensaje,
            font=tema.fuente(21, "bold"),
            text_color=tema.TEXTO,
            wraplength=400,
            justify="center",
        ).pack(pady=(10, 18))
        ctk.CTkLabel(
            contenido,
            text=datos.get("nombre", ""),
            font=tema.fuente(20, "bold"),
            text_color=tema.ROJO,
        ).pack()
        etiqueta_hora = "Hora de salida:" if es_salida else "Hora registrada:"
        ctk.CTkLabel(
            contenido,
            text=f"{etiqueta_hora} {datos.get('hora_texto') or datos.get('hora', '')}",
            font=tema.fuente(15),
            text_color=tema.TEXTO_SUAVE,
        ).pack(pady=(10, 0))
        ctk.CTkLabel(
            contenido,
            text="Esta pantalla se cerrará automáticamente",
            font=tema.fuente(12),
            text_color="#9A9A9A",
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
