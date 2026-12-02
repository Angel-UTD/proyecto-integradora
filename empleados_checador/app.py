"""Aplicación Empleados Checador: navegación entre las 3 pantallas del flujo.

Registra entrada o salida según el botón elegido en la bienvenida.
"""

import customtkinter as ctk

from controllers.registro_controller import RegistroController
from views import tema
from views.bienvenida_view import BienvenidaView
from views.camara_view import CamaraView
from views.gracias_view import GraciasView
from views.mensaje_view import MensajeView


class EmpleadosChecadorApp(ctk.CTk):
    """Ventana principal de Empleados Checador (entradas y salidas)."""

    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("light")
        self.title("Empleados Checador")
        ancho, alto = 1000, 720
        x = max(0, (self.winfo_screenwidth() - ancho) // 2)
        y = max(0, (self.winfo_screenheight() - alto) // 2)
        self.geometry(f"{ancho}x{alto}+{x}+{y}")
        self.minsize(820, 620)
        self.configure(fg_color=tema.FONDO)
        self.protocol("WM_DELETE_WINDOW", self._cerrar)

        self.registro = RegistroController()
        self._tipo_actual = "entrada"
        self._vista = None
        self._mostrar_bienvenida()

    # ------------------------------------------------------------- navegación
    def _limpiar(self):
        if self._vista is not None:
            try:
                self._vista.destroy()
            except Exception:
                pass
            self._vista = None

    def _poner(self, vista):
        self._limpiar()
        self._vista = vista
        vista.pack(fill="both", expand=True)

    def _mostrar_bienvenida(self):
        self._poner(BienvenidaView(self, on_registrar=self._mostrar_camara))

    def _mostrar_camara(self, tipo="entrada"):
        self._tipo_actual = "salida" if str(tipo).lower() == "salida" else "entrada"
        self._poner(
            CamaraView(self, on_fin=self._al_terminar_camara, tipo=self._tipo_actual)
        )

    def _mostrar_aviso(self, texto, tipo="info", segundos=2.4):
        self._poner(
            MensajeView(
                self,
                texto,
                on_fin=self._mostrar_bienvenida,
                segundos=segundos,
                tipo=tipo,
            )
        )

    # ------------------------------------------------------------------ flujo
    def _al_terminar_camara(self, motivo, numero, error, tipo=None):
        tipo = tipo or self._tipo_actual
        if motivo == "reconocido" and numero is not None:
            estado, datos = self.registro.registrar(tipo, numero)
            if estado == "ok":
                self._poner(
                    GraciasView(self, datos, on_fin=self._mostrar_bienvenida)
                )
                return
            self._mostrar_aviso(datos, tipo="error", segundos=3.0)
            return

        if motivo == "cancelado":
            self._mostrar_bienvenida()
            return

        if motivo == "error":
            self._mostrar_aviso(
                error or "No se pudo usar la cámara.", tipo="error", segundos=3.0
            )
            return

        # sin_rostro / fallos
        self._mostrar_aviso(
            "No te reconocimos, intenta de nuevo.", tipo="info", segundos=2.2
        )

    def _cerrar(self):
        self._limpiar()
        self.destroy()
