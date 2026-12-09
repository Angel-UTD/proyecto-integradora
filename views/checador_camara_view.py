"""Pantalla de cámara del Checador CADI."""

import customtkinter as ctk
from PIL import Image

from controllers.camara_controller import ESTABLES, CamaraLBPH
from views.components import boton_ayuda
from views.theme import COLORES, FUENTES


class ChecadorCamaraView(ctk.CTkFrame):
    """Muestra el video y avisa al terminar con ``on_fin(motivo, numero, error)``.

    Motivos: ``reconocido``, ``cancelado``, ``sin_rostro``, ``fallos`` o ``error``.
    """

    AYUDA_CLAVE = "camara"
    ANCHO_VIDEO = 640
    ALTO_VIDEO = 480

    def __init__(self, master, on_fin, tipo="entrada"):
        super().__init__(master, fg_color=COLORES["fondo"])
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
            font=FUENTES["titulo"],
            text_color=COLORES["texto"],
        ).pack(pady=(0, 14))

        self.video = ctk.CTkLabel(
            marco,
            text="Encendiendo cámara...",
            width=self.ANCHO_VIDEO,
            height=self.ALTO_VIDEO,
            corner_radius=18,
            fg_color="#111111",
            text_color=COLORES["blanco"],
            font=FUENTES["texto"],
        )
        self.video.pack()

        self.estado = ctk.CTkLabel(
            marco,
            text="Iniciando...",
            font=FUENTES["label_bold"],
            text_color=COLORES["texto"],
        )
        self.estado.pack(pady=(14, 4))

        self.progreso = ctk.CTkProgressBar(
            marco,
            width=self.ANCHO_VIDEO,
            height=10,
            corner_radius=6,
            progress_color=COLORES["rojo"],
        )
        self.progreso.set(0)
        self.progreso.pack(pady=(0, 18))

        ctk.CTkButton(
            marco,
            text="Cancelar",
            command=self._cancelar,
            font=FUENTES["boton"],
            fg_color="#6B6B6B",
            hover_color="#555555",
            text_color=COLORES["blanco"],
            corner_radius=14,
            width=200,
            height=48,
        ).pack()

        boton_ayuda.instalar(self, self.AYUDA_CLAVE)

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
        for identificador in (self._after_pintar, self._after_inicio):
            if identificador is not None:
                try:
                    self.after_cancel(identificador)
                except Exception:
                    pass
        self._after_pintar = None
        self._after_inicio = None
        self._apagar()

        numero_limpio = "" if numero is None else str(numero).strip()
        if motivo == "reconocido" and not numero_limpio:
            motivo = "fallos"
            numero_final = None
        else:
            numero_final = numero_limpio or None

        if callable(self.on_fin):
            self.on_fin(motivo, numero_final, error)

    def _cancelar(self):
        self._finalizar("cancelado", None, None)

    def _apagar(self):
        camara_actual = self.camara
        self.camara = None
        if camara_actual is not None:
            try:
                camara_actual.detener()
            except Exception:
                pass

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