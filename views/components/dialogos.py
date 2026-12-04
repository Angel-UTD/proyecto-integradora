"""Ventanas modales de confirmación y aviso del mockup de Checador CADI.

Todos los textos visibles viven en ``TEXTOS`` para poder cambiarlos en un solo
lugar. Los íconos se cargan con el helper compartido ``icono()``: si el PNG no
existe, se usa el cuadro gris correspondiente y el nombre queda registrado en
``views.components.ui.iconos_faltantes()``.
"""

import tkinter

import customtkinter as ctk

from views.theme import COLORES, f
from views.components.ui import icono

TEXTOS = {
    "comun": {
        "aceptar": "Aceptar",
        "cancelar": "Cancelar",
    },
    "confirmar_eliminar": {
        "icono": "advertencia",
        "titulo": "¿Eliminar este registro?",
        "mensaje": "Esta acción borrará el checado de forma permanente y no se puede deshacer.",
        "cancelar": "Cancelar",
        "aceptar": "Sí, eliminar",
        "color": "#FF6B6B",
        "icono_boton": "check",
        "texto_boton": "#FFFFFF",
    },
    "confirmar_salir": {
        "icono": "advertencia",
        "titulo": "¿Cerrar sesión?",
        "mensaje": "Se cerrará la sesión de administrador y volverás a la pantalla del checador. ¿Deseas continuar?",
        "cancelar": "Cancelar",
        "aceptar": "Sí, salir",
        "color": "#FF6B6B",
        "icono_boton": "check",
        "texto_boton": "#FFFFFF",
    },
    "exito_eliminado": {
        "icono": "exito",
        "titulo": "¡Registro eliminado!",
        "mensaje": "La información se eliminó correctamente del sistema.",
    },
    "confirmar_modificar": {
        "icono": "pencil",
        "titulo": "¿Modificar este registro?",
        "mensaje": "Se actualizarán los datos del registro seleccionado. ¿Deseas continuar?",
        "cancelar": "Cancelar",
        "aceptar": "Sí, actualizar",
        "color": "#7A6FBF",
        "icono_boton": "check",
        "texto_boton": "#FFFFFF",
    },
    "exito_guardado": {
        "icono": "exito",
        "titulo": "¡Guardado con éxito!",
        "mensaje": "La información se guardó correctamente en el sistema.",
    },
    "error_guardado": {
        "icono": "advertencia",
        "titulo": "¡Error al guardar!",
        "mensaje": "Verifica que los datos estén completos y correctos e intenta de nuevo.",
    },
    "error_eliminar_titulo": "¡Error al eliminar!",
    "generar_pdf": {
        "icono": "file_pdf",
        "titulo": "Generar PDF",
        "mensaje": "Se generará un archivo PDF con los registros actuales",
        "cancelar": "Cancelar",
        "aceptar": "Sí, generar",
        "color": "#E8E579",
        "icono_boton": "check",
        "texto_boton": "#1F1F1F",
        "ancho": 480,
    },
    "generar_excel": {
        "icono": "file_excel",
        "titulo": "Generar EXCEL",
        "mensaje": "Se generará un archivo excel con los registros actuales",
        "cancelar": "Cancelar",
        "aceptar": "Sí, generar",
        "color": "#E8E579",
        "icono_boton": "check",
        "texto_boton": "#1F1F1F",
        "ancho": 480,
    },
    "exito_documento": {
        "icono": "exito",
        "titulo": "¡Documento generado!",
        "mensaje": "El documento se generó correctamente.",
    },
    "error_documento": {
        "icono": "advertencia",
        "titulo": "¡No se generó...!",
        "mensaje": "El documento no se generó con éxito, verifica que la información esté guardada correctamente.",
    },
}

_COLOR_BORDE = "#E0E0E0"
_COLOR_TITULO = "#2B2B2B"
_COLOR_MENSAJE = "#1F1F1F"
_COLOR_CANCELAR_BORDE = "#B8B8B8"
_AMARILLO = COLORES["amarillo"]
_OPACIDAD_FONDO = 0.42


class _FondoOscuro(ctk.CTkToplevel):
    """Capa semitransparente negra que cubre la ventana principal para dar foco."""

    def __init__(self, raiz):
        super().__init__(raiz)
        self.withdraw()
        self.transient(raiz)
        self.overrideredirect(True)
        self.resizable(False, False)
        self.configure(fg_color="#000000")
        try:
            self.attributes("-alpha", _OPACIDAD_FONDO)
        except Exception:
            pass

        raiz.update_idletasks()
        x = raiz.winfo_rootx()
        y = raiz.winfo_rooty()
        w = max(1, raiz.winfo_width())
        h = max(1, raiz.winfo_height())
        self.geometry(f"{w}x{h}+{x}+{y}")
        self.deiconify()
        self.lift()


class VentanaModal(ctk.CTkToplevel):
    """Tarjeta modal sin barra de título; bloquea con ``wait_window``."""

    def __init__(
        self,
        parent,
        *,
        titulo,
        mensaje,
        icono_nombre,
        es_confirmacion=False,
        ancho_tarjeta=460,
        texto_aceptar=None,
        texto_cancelar=None,
        color_aceptar=None,
        icono_aceptar=None,
        texto_color_aceptar=None,
        boton_extra=None,
    ):
        self._raiz = parent.winfo_toplevel()
        self._velo = _FondoOscuro(self._raiz)
        super().__init__(self._raiz)
        self.resultado = False
        self._cerrada = False
        self.withdraw()
        self.transient(self._raiz)
        self.overrideredirect(True)
        self.resizable(False, False)
        self.configure(fg_color=_COLOR_BORDE)

        self.tarjeta = ctk.CTkFrame(self, fg_color=COLORES["blanco"], corner_radius=8)
        self.tarjeta.pack(fill="both", expand=True, padx=1, pady=1)
        self._construir(
            titulo=titulo,
            mensaje=mensaje,
            icono_nombre=icono_nombre,
            es_confirmacion=es_confirmacion,
            ancho_tarjeta=ancho_tarjeta,
            texto_aceptar=texto_aceptar or TEXTOS["comun"]["aceptar"],
            texto_cancelar=texto_cancelar or TEXTOS["comun"]["cancelar"],
            color_aceptar=color_aceptar or _AMARILLO,
            icono_aceptar=icono_aceptar,
            texto_color_aceptar=texto_color_aceptar or COLORES["chip_texto"],
            boton_extra=boton_extra,
        )

        self.protocol("WM_DELETE_WINDOW", lambda: self._cerrar(False))
        self.bind("<Escape>", lambda _evento: self._cerrar(False))
        self.bind("<Return>", lambda _evento: self._confirmar())
        self._velo.bind("<Button-1>", lambda _e: self._resaltar_modal())

        self.update_idletasks()
        ancho = ancho_tarjeta + 2
        alto = max(190, self.winfo_reqheight())
        self.geometry(
            f"{ancho}x{alto}+{self._x_centrada(self._raiz, ancho)}"
            f"+{self._y_centrada(self._raiz, alto)}"
        )
        self.deiconify()
        self._velo.lift()
        self.lift()
        self.after(100, self._activar_grab)
        self.after(160, self._enfocar_principal)

    def _construir(
        self,
        *,
        titulo,
        mensaje,
        icono_nombre,
        es_confirmacion,
        ancho_tarjeta,
        texto_aceptar,
        texto_cancelar,
        color_aceptar,
        icono_aceptar,
        texto_color_aceptar,
        boton_extra,
    ):
        contenido = ctk.CTkFrame(self.tarjeta, fg_color="transparent")
        contenido.pack(fill="both", expand=True, padx=24, pady=24)
        contenido.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(contenido, text="", image=icono(icono_nombre, 32)).grid(
            row=0, column=0, sticky="w"
        )
        ctk.CTkLabel(
            contenido,
            text=titulo,
            font=f(26, "bold"),
            text_color=_COLOR_TITULO,
            anchor="w",
        ).grid(row=0, column=1, sticky="w", padx=(12, 0))

        ctk.CTkLabel(
            contenido,
            text=mensaje,
            font=f(13, "regular"),
            text_color=_COLOR_MENSAJE,
            justify="left",
            anchor="w",
            wraplength=ancho_tarjeta - 48,
        ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(16, 0))

        fila_botones = ctk.CTkFrame(contenido, fg_color="transparent")
        fila_botones.grid(row=2, column=0, columnspan=2, sticky="e", pady=(24, 0))

        tiene_izquierdo = False

        if boton_extra:
            texto_extra, accion_extra = boton_extra

            def _ejecutar_extra():
                self._cerrar(False)
                if callable(accion_extra):
                    accion_extra()

            ctk.CTkButton(
                fila_botones,
                text=texto_extra,
                command=_ejecutar_extra,
                width=185,
                height=32,
                corner_radius=4,
                fg_color=COLORES["blanco"],
                hover_color=COLORES["fila_hover"],
                text_color=_COLOR_TITULO,
                border_width=1,
                border_color=_COLOR_CANCELAR_BORDE,
                font=f(13, "semibold"),
            ).pack(side="left")
            tiene_izquierdo = True

        if es_confirmacion:
            ctk.CTkButton(
                fila_botones,
                text=texto_cancelar,
                command=lambda: self._cerrar(False),
                width=115,
                height=32,
                corner_radius=4,
                fg_color=COLORES["blanco"],
                hover_color=COLORES["fila_hover"],
                text_color=_COLOR_TITULO,
                border_width=1,
                border_color=_COLOR_CANCELAR_BORDE,
                font=f(13, "semibold"),
            ).pack(side="left", padx=(12, 0) if tiene_izquierdo else 0)
            tiene_izquierdo = True
            imagen = icono(icono_aceptar, 16) if icono_aceptar else None
            self.boton_principal = ctk.CTkButton(
                fila_botones,
                text=texto_aceptar,
                image=imagen,
                compound="left" if imagen else "center",
                command=self._confirmar,
                width=166,
                height=32,
                corner_radius=4,
                fg_color=color_aceptar,
                hover_color=color_aceptar,
                text_color=texto_color_aceptar,
                border_width=0,
                font=f(13, "semibold"),
            )
        else:
            self.boton_principal = ctk.CTkButton(
                fila_botones,
                text=texto_aceptar,
                command=self._confirmar,
                width=108,
                height=32,
                corner_radius=4,
                fg_color=_AMARILLO,
                hover_color=COLORES["amarillo_hover"],
                text_color=COLORES["chip_texto"],
                border_width=0,
                font=f(13, "semibold"),
            )
        self.boton_principal.pack(side="left", padx=(12, 0) if tiene_izquierdo else 0)

        ctk.CTkButton(
            self.tarjeta,
            text="",
            image=icono("cerrar", 14),
            command=lambda: self._cerrar(False),
            width=24,
            height=24,
            fg_color="transparent",
            hover_color="#F4F4F4",
            text_color=_COLOR_TITULO,
            border_width=0,
            corner_radius=4,
        ).place(relx=1.0, x=-12, y=8, anchor="ne")

    @staticmethod
    def _x_centrada(parent, ancho):
        try:
            return max(
                0, int(parent.winfo_rootx() + (parent.winfo_width() - ancho) / 2)
            )
        except Exception:
            return 0

    @staticmethod
    def _y_centrada(parent, alto):
        try:
            return max(
                0, int(parent.winfo_rooty() + (parent.winfo_height() - alto) / 2)
            )
        except Exception:
            return 0

    def _resaltar_modal(self):
        if self.winfo_exists() and not self._cerrada:
            self.lift()
            try:
                self.focus_force()
                self.boton_principal.focus_set()
            except Exception:
                pass

    def _activar_grab(self):
        """Toma el grab solo cuando la modal ya es visible."""
        if not self.winfo_exists() or self._cerrada:
            return
        try:
            self.lift()
            self.focus_force()
            self.grab_set()
        except tkinter.TclError:
            pass

    def _enfocar_principal(self):
        if self.winfo_exists() and not self._cerrada:
            try:
                self.boton_principal.focus_set()
            except Exception:
                pass

    def _cerrar(self, valor):
        if self._cerrada:
            return
        self._cerrada = True
        self.resultado = bool(valor)

        try:
            self.grab_release()
        except Exception:
            pass
        try:
            actual = self._raiz.grab_current()
            if actual is not None:
                actual.grab_release()
        except Exception:
            pass

        if getattr(self, "_velo", None) is not None:
            try:
                if self._velo.winfo_exists():
                    self._velo.destroy()
            except Exception:
                pass
            self._velo = None

        self.destroy()
        try:
            if self._raiz.winfo_exists():
                self._raiz.lift()
                self._raiz.focus_force()
        except Exception:
            pass

    def _confirmar(self):
        if not self._cerrada:
            self._cerrar(True)

    def mostrar(self):
        self.wait_window(self)
        return self.resultado


def confirmar_eliminar(parent):
    cfg = TEXTOS["confirmar_eliminar"]
    return VentanaModal(
        parent,
        titulo=cfg["titulo"],
        mensaje=cfg["mensaje"],
        icono_nombre=cfg["icono"],
        es_confirmacion=True,
        texto_aceptar=cfg["aceptar"],
        texto_cancelar=cfg["cancelar"],
        color_aceptar=cfg["color"],
        icono_aceptar=cfg["icono_boton"],
        texto_color_aceptar=cfg["texto_boton"],
    ).mostrar()


def confirmar_modificar(parent):
    cfg = TEXTOS["confirmar_modificar"]
    return VentanaModal(
        parent,
        titulo=cfg["titulo"],
        mensaje=cfg["mensaje"],
        icono_nombre=cfg["icono"],
        es_confirmacion=True,
        texto_aceptar=cfg["aceptar"],
        texto_cancelar=cfg["cancelar"],
        color_aceptar=cfg["color"],
        icono_aceptar=cfg["icono_boton"],
        texto_color_aceptar=cfg["texto_boton"],
    ).mostrar()


def confirmar_generar(parent, tipo):
    clave = "generar_pdf" if str(tipo).lower() == "pdf" else "generar_excel"
    cfg = TEXTOS[clave]
    return VentanaModal(
        parent,
        titulo=cfg["titulo"],
        mensaje=cfg["mensaje"],
        icono_nombre=cfg["icono"],
        es_confirmacion=True,
        ancho_tarjeta=cfg["ancho"],
        texto_aceptar=cfg["aceptar"],
        texto_cancelar=cfg["cancelar"],
        color_aceptar=cfg["color"],
        icono_aceptar=cfg["icono_boton"],
        texto_color_aceptar=cfg["texto_boton"],
    ).mostrar()


def aviso_exito(parent, titulo, mensaje):
    return VentanaModal(
        parent, titulo=titulo, mensaje=mensaje, icono_nombre="exito"
    ).mostrar()


def aviso_error(parent, titulo, mensaje):
    return VentanaModal(
        parent, titulo=titulo, mensaje=mensaje, icono_nombre="advertencia"
    ).mostrar()


def exito_guardado(parent):
    cfg = TEXTOS["exito_guardado"]
    return aviso_exito(parent, cfg["titulo"], cfg["mensaje"])


def error_guardado(parent, titulo=None, mensaje=None):
    cfg = TEXTOS["error_guardado"]
    return aviso_error(parent, titulo or cfg["titulo"], mensaje or cfg["mensaje"])


def exito_eliminado(parent):
    cfg = TEXTOS["exito_eliminado"]
    return aviso_exito(parent, cfg["titulo"], cfg["mensaje"])


def exito_documento(parent):
    cfg = TEXTOS["exito_documento"]
    return aviso_exito(parent, cfg["titulo"], cfg["mensaje"])


def error_documento(parent):
    cfg = TEXTOS["error_documento"]
    return aviso_error(parent, cfg["titulo"], cfg["mensaje"])


def confirmar_salir(parent):
    cfg = TEXTOS["confirmar_salir"]
    return VentanaModal(
        parent,
        titulo=cfg["titulo"],
        mensaje=cfg["mensaje"],
        icono_nombre=cfg["icono"],
        es_confirmacion=True,
        texto_aceptar=cfg["aceptar"],
        texto_cancelar=cfg["cancelar"],
        color_aceptar=cfg["color"],
        icono_aceptar=cfg["icono_boton"],
        texto_color_aceptar=cfg["texto_boton"],
    ).mostrar()