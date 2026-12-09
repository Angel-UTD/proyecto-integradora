"""Vista de mensaje en pantalla del checador."""

import customtkinter as ctk

from views.components import boton_ayuda
from views.components.helpers import BasePage
from views.theme import COLORES, FUENTES


class ChecadorMensajeView(BasePage):
    """Muestra un aviso centrado al checar entrada o salida."""

    AYUDA_CLAVE = "checador"

    def __init__(
        self,
        master,
        app,
        empleados=None,
        checados=None,
        reportes=None,
        camara=None,
        auth=None,
        texto="",
        tipo="info",
        segundos=None,
        on_fin=None,
        **kwargs,
    ):
        super().__init__(master, app, empleados, checados, reportes, camara, auth)
        self.segundos = segundos
        self.on_fin = on_fin
        self._after_id = None
        self._construir(texto, tipo)
        if self.segundos and callable(self.on_fin):
            ms = int(float(self.segundos) * 1000)
            self._after_id = self.after(ms, self._ejecutar_fin)

    def _ejecutar_fin(self):
        self._after_id = None
        if self.winfo_exists() and callable(self.on_fin):
            self.on_fin()

    def destroy(self):
        if self._after_id is not None:
            try:
                self.after_cancel(self._after_id)
            except Exception:
                pass
            self._after_id = None
        super().destroy()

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

        tipo_limpio = str(tipo or "info").strip().lower()
        texto_limpio = str(texto or "").strip()
        texto_minus = texto_limpio.lower()

        es_duplicado_texto = (
            "ya registraste tu entrada" in texto_minus
            or "ya registraste tu salida" in texto_minus
        )
        es_error = (tipo_limpio == "error") and not es_duplicado_texto
        es_amable = es_duplicado_texto or tipo_limpio in (
            "ok",
            "duplicado",
            "correcto",
        )

        if es_error:
            icono = "•"
            color_icono = COLORES["rojo"]
            color_texto = COLORES["rojo"]
        elif es_amable:
            icono = "✓"
            color_icono = "#059669"
            color_texto = "#065F46"
        else:
            icono = "•"
            color_icono = COLORES["rojo"]
            color_texto = COLORES["rojo"]

        ctk.CTkLabel(
            contenido,
            text=icono,
            font=(FUENTES["bienvenido"][0], 54, "bold"),
            text_color=color_icono,
        ).pack()
        ctk.CTkLabel(
            contenido,
            text=texto_limpio,
            font=FUENTES["titulo_secundario"],
            text_color=color_texto,
            wraplength=440,
            justify="center",
        ).pack(pady=(10, 0))

        boton_ayuda.instalar(self, self.AYUDA_CLAVE)