"""Pantalla 2: Cámara en vivo con reconocimiento facial."""

import customtkinter as ctk
from PIL import Image

from controllers.camara_controller import ESTABLES, CamaraLBPH
from views import tema


class CamaraView(ctk.CTkFrame):
    """Muestra el video y avisa al terminar con ``on_fin(motivo, numero, error)``.

    Motivos: ``reconocido``, ``cancelado``, ``sin_rostro``, ``fallos`` o ``error``.
    """

    ANCHO_VIDEO = 640
    ALTO_VIDEO = 480

    def __init__(self, master, on_fin, tipo="entrada"):
        super().__init__(master, fg_color=tema.FONDO)
        self.on_fin = on_fin
        self.tipo = "salida" if str(tipo).lower() == "salida" else "entrada"
        self.camara = None
        self._after_pintar = None
        self._after_inicio = None
        self._terminado = False
        self._imagen = None
        self._construir()
        self._after_inicio = self.after(50, self._iniciar)

    def _construir(self):
        marco = ctk.CTkFrame(self, fg_color="transparent")
        marco.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(
            marco,
            text=f"Registrando {self.tipo}",
            font=tema.fuente(22, "bold"),
            text_color=tema.TEXTO,
        ).pack(pady=(0, 14))

        self.video = ctk.CTkLabel(
            marco,
            text="Encendiendo cámara...",
            width=self.ANCHO_VIDEO,
            height=self.ALTO_VIDEO,
            corner_radius=18,
            fg_color="#111111",
            text_color=tema.BLANCO,
            font=tema.fuente(16),
        )
        self.video.pack()

        self.estado = ctk.CTkLabel(
            marco,
            text="Iniciando...",
            font=tema.fuente(16, "semibold"),
            text_color=tema.TEXTO,
        )
        self.estado.pack(pady=(14, 4))

        self.progreso = ctk.CTkProgressBar(
            marco,
            width=self.ANCHO_VIDEO,
            height=10,
            corner_radius=6,
            progress_color=tema.ROJO,
        )
        self.progreso.set(0)
        self.progreso.pack(pady=(0, 18))

        ctk.CTkButton(
            marco,
            text="Cancelar",
            command=self._cancelar,
            font=tema.fuente(15, "bold"),
            fg_color=tema.GRIS,
            hover_color=tema.GRIS_HOVER,
            text_color=tema.BLANCO,
            corner_radius=14,
            width=200,
            height=48,
        ).pack()

    # ------------------------------------------------------------- ciclo de vida
    def _iniciar(self):
        self._after_inicio = None
        if not self.winfo_exists():
            return
        self.camara = CamaraLBPH()
        self.camara.iniciar()
        self._pintar()

    def _pintar(self):
        if self._terminado or self.camara is None:
            return
        estado = self.camara.estado()
        frame = estado.get("frame")
        if frame is not None:
            try:
                rgb = frame[:, :, ::-1].copy()
                imagen = Image.fromarray(rgb)
                self._imagen = ctk.CTkImage(
                    light_image=imagen,
                    dark_image=imagen,
                    size=(self.ANCHO_VIDEO, self.ALTO_VIDEO),
                )
                self.video.configure(image=self._imagen, text="")
            except Exception:
                pass
        self.estado.configure(text=estado.get("status") or "")
        self.progreso.set(max(0.0, min(1.0, (estado.get("progress") or 0) / ESTABLES)))
        if estado.get("done"):
            self._finalizar(
                estado.get("motivo"), estado.get("numero"), estado.get("error")
            )
            return
        self._after_pintar = self.after(30, self._pintar)

    def _finalizar(self, motivo, numero, error):
        if self._terminado:
            return
        self._terminado = True
        if self._after_pintar is not None:
            try:
                self.after_cancel(self._after_pintar)
            except Exception:
                pass
            self._after_pintar = None
        self._apagar()
        self.on_fin(motivo, numero, error)

    def _cancelar(self):
        self._finalizar("cancelado", None, None)

    def _apagar(self):
        if self.camara is not None:
            self.camara.detener()

    def destroy(self):
        self._terminado = True
        for identificador in (self._after_pintar, self._after_inicio):
            if identificador is not None:
                try:
                    self.after_cancel(identificador)
                except Exception:
                    pass
        self._after_pintar = None
        self._after_inicio = None
        self._apagar()
        super().destroy()
