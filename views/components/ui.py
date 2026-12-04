"""Componentes reutilizables UI (CustomTkinter), según tokens del mockup 01-10.

Los iconos son PNG de 96x96 ubicados en ``assets/icons`` y se cargan
una sola vez como ``CTkImage`` para que escalen bien con el DPI.
"""

import os
import tkinter
import tkinter.font as tkfont

import customtkinter as ctk
from PIL import Image

from views.theme import COLORES, FUENTES, f
from views.components.rutas import ruta_asset

# CustomTkinter 6.0: CTkScrollbar._draw() ejecuta update_idletasks(); si el
# <Configure> de un CTkScrollableFrame vuelve a llamar a set(), se produce una
# recursión. Este guardián mantiene el dibujo del scrollbar no reentrante.
_scrollbar_draw_original = ctk.CTkScrollbar._draw
_dibujando_scrollbar = False


def _draw_scrollbar_once(self, *args, **kwargs):
    global _dibujando_scrollbar
    if _dibujando_scrollbar:
        return
    _dibujando_scrollbar = True
    try:
        _scrollbar_draw_original(self, *args, **kwargs)
    finally:
        _dibujando_scrollbar = False


ctk.CTkScrollbar._draw = _draw_scrollbar_once

ICON_DIR = ruta_asset("icons")
_CACHE = {}
_FALTANTES = set()

# Nombres del documento -> PNGs reales del proyecto (o placeholders).
_ALIAS = {
    "casa": "home",
    "persona": "user",
    "lupa": "search",
    "reloj": "clock_plus",
    "lapiz": "pencil",
    "hoja": "history",
    "excel": "file_excel",
    "pdf": "file_pdf",
    "refrescar": "refresh",
    "basura": "trash",
    "salida": "logout",
    "calendario": "calendar",
    "calendario_arriba": "calendar_up",
    "calendario_abajo": "calendar_down",
    "portapapeles": "clipboard_check",
    "flecha_izq": "chevron_left",
    "flecha_der": "chevron_right",
    # Nombres usados en el documento de diseño
    "menu": "menu",
    "hamburguesa": "menu",
    "undo": "undo",
    # El PNG "volver" viene en el paquete de íconos faltantes.
    "close": "cerrar",
    "check_white": "check",
    "dialog_warning": "advertencia",
    "dialog_error": "advertencia",
    "dialog_success": "exito",
    "dialog_modify": "pencil",
    "dialog_pdf": "file_pdf",
    "dialog_excel": "file_excel",
    "help-circle": "help",
    "warning-triangle": "warning_triangle",
    "warning_triangle": "warning_triangle",
    "icono_llave": "key",
    "llave": "key",
    "edit-pencil": "pencil",
    "icono_persona": "user",
    "01_control_asistencia": "clipboard_check",
    "02_menu_principal": "home",
    "03_personal_registrar": "user_plus",
    "04_personal_actualizar": "refresh",
    "05_personal_consultar": "search",
    "06_checados_registrar": "clock_plus",
    "07_checados_modificar": "pencil",
    "08_checados_historial": "history",
    "09_checados_eliminar": "trash",
    "10_cerrar_sesion": "logout",
    "guia": "document_list",
    "pregunta": "question",
    # La burbuja de chat (question.png) no es el ícono del mockup.
    "preguntas": "help",
    "soporte": "headset",
    "chevron-down": "chevron_down",
    "calendar-arrow-up": "calendar_up",
    "calendar-arrow-down": "calendar_down",
}

# Tamaños lógicos indicados en el documento de correcciones.
_TAMANOS = {
    "user": (23, 22),
    "key": (15, 15),
    "calendar": 24,
    "calendar_up": 24,
    "calendar_down": 24,
    "timer": 24,
    "clipboard_check": 24,
    "warning_triangle": 24,
    "undo": 24,
    "volver": 24,
    "cerrar": 14,
    "advertencia": 32,
    "exito": 32,
    "menu": 24,
    "check": 24,
    "chevron_down": (12, 6),
    "chevron_abajo": 24,
}


def iconos_faltantes():
    """Nombres de iconos solicitados que no existen como PNG."""
    return sorted(_FALTANTES)


def icono(nombre, size=None):
    """CTkImage desde assets/icons/<nombre>.png, en el tamaño lógico indicado.

    Los PNG vienen a 3x; CTkImage los escala al tamaño lógico sin dibujar nada.
    """
    nombre = _ALIAS.get(str(nombre).strip(), str(nombre).strip())
    if size is None:
        size = _TAMANOS.get(nombre, 18)
    if isinstance(size, int):
        size = (size, size)
    clave = (nombre, size)
    if clave not in _CACHE:
        ruta = os.path.join(ICON_DIR, f"{nombre}.png")
        if not os.path.exists(ruta):
            _FALTANTES.add(f"{nombre} (se esperaba {os.path.basename(ruta)})")
            # Cuadro gris del tamaño correcto, con el nombre del archivo esperado.
            img = Image.new("RGBA", (96, 96), (228, 228, 228, 255))
        else:
            img = Image.open(ruta).convert("RGBA")
        _CACHE[clave] = ctk.CTkImage(light_image=img, dark_image=img, size=size)
    return _CACHE[clave]


icon = icono


def tarjeta(parent, **kwargs):
    kwargs.setdefault("border_color", COLORES["borde_tarjeta"])
    kwargs.setdefault("corner_radius", 8)
    return ctk.CTkFrame(parent, fg_color=COLORES["blanco"], border_width=1, **kwargs)


def tarjeta_filtros(parent, **kwargs):
    return ctk.CTkFrame(
        parent,
        fg_color=COLORES["blanco"],
        border_width=1,
        border_color=COLORES["borde_suave"],
        corner_radius=8,
        **kwargs,
    )


def boton_primario(parent, text, command=None, **kwargs):
    params = dict(
        fg_color=COLORES["amarillo"],
        hover_color=COLORES["amarillo_hover"],
        text_color="#000000",
        font=FUENTES["boton"],
        corner_radius=4,
        height=40,
        border_width=1,
        border_color=COLORES["borde_input"],
    )
    params.update(kwargs)
    return ctk.CTkButton(parent, text=text, command=command, **params)


def boton_secundario(parent, text, command=None, **kwargs):
    params = dict(
        fg_color=COLORES["blanco"],
        hover_color=COLORES["fila_hover"],
        text_color=COLORES["texto"],
        border_width=1,
        border_color=COLORES["borde_input"],
        font=FUENTES["boton"],
        corner_radius=4,
        height=40,
    )
    params.update(kwargs)
    return ctk.CTkButton(parent, text=text, command=command, **params)


def boton_volver(parent, app, **kwargs):
    """Botón de regreso 46x40 del encabezado de las pantallas 03-10."""
    params = dict(width=46, height=40, border_spacing=0)
    params.update(kwargs)
    return boton_secundario(
        parent,
        "",
        command=lambda: app.show_page("menu"),
        image=icono("volver", 24),
        compound="left",
        anchor="center",
        **params,
    )


def boton_con_icono(
    parent, text, nombre_icono, command=None, primario=True, size=18, **kwargs
):
    fabrica = boton_primario if primario else boton_secundario
    kwargs.setdefault("border_spacing", 8)
    kwargs.setdefault("anchor", "center")
    return fabrica(
        parent,
        text=text,
        image=icono(nombre_icono, size),
        compound="left",
        command=command,
        **kwargs,
    )


def barra_superior(parent, app, texto="Control de asistencia"):
    """Barra roja de 72 px usada por el menú principal y el Centro de Ayuda."""
    top = ctk.CTkFrame(
        parent,
        fg_color=COLORES["rojo"],
        height=72,
        corner_radius=0,
        border_width=1,
        border_color=COLORES["borde_input"],
    )
    top.pack(fill="x", side="top")
    top.pack_propagate(False)

    left = ctk.CTkFrame(top, fg_color="transparent")
    left.pack(side="left", padx=40, pady=6)
    try:
        logo = next(
            (
                ruta_asset(n)
                for n in ("logo.png", "logo.jpg", "logo.jpeg")
                if os.path.exists(ruta_asset(n))
            ),
            None,
        )
        if logo:
            img = Image.open(logo).convert("RGBA")
            parent._logo_barra = ctk.CTkImage(
                light_image=img, dark_image=img, size=(60, 60)
            )
            ctk.CTkLabel(left, image=parent._logo_barra, text="").pack(
                side="left", padx=(0, 12)
            )
    except Exception:
        pass
    ctk.CTkLabel(
        left, text=texto, font=f(16, "bold"), text_color=COLORES["blanco"]
    ).pack(side="left")

    boton_con_icono(
        top,
        "Cerrar sesión",
        "logout",
        command=app.logout,
        height=40,
        width=190,
        size=18,
    ).pack(side="right", padx=40, pady=15)
    return top


def boton_excel(parent, command=None, text="Generar Archivo EXCEL", width=216):
    return boton_con_icono(parent, text, "file_excel", command, height=40, width=width)


def boton_pdf(parent, command=None, text="Generar Archivo PDF", width=201):
    return boton_con_icono(parent, text, "file_pdf", command, height=40, width=width)


def campo_con_icono(parent, nombre_icono, placeholder="", ancho=220, **kwargs):
    """Un solo contenedor de 40 px: borde, ícono y entry sin borde."""
    caja = ctk.CTkFrame(
        parent,
        fg_color=COLORES["blanco"],
        border_width=1,
        border_color=COLORES["borde_input"],
        corner_radius=4,
        height=40,
        width=ancho,
    )
    caja.grid_propagate(False)
    caja.pack_propagate(False)
    caja.grid_columnconfigure(1, weight=1)

    ctk.CTkLabel(caja, text="", image=icono(nombre_icono)).grid(
        row=0, column=0, padx=(12, 8), pady=8
    )

    params = dict(
        border_width=0,
        fg_color="transparent",
        height=30,
        text_color=COLORES["texto"],
        placeholder_text_color=COLORES["aux"],
        font=FUENTES["texto"],
    )
    params.update(kwargs)
    entry = ctk.CTkEntry(caja, placeholder_text=placeholder, **params)
    entry.grid(row=0, column=1, sticky="ew", padx=(0, 12), pady=4)
    return caja, entry


def campo_fecha(
    parent,
    placeholder="aaaa/mm/dd",
    ancho=220,
    formato="%Y/%m/%d",
    icono_nombre="calendar",
    al_cambiar=None,
    **kwargs,
):
    """Campo de fecha de solo lectura: se elige con el calendario emergente.

    Conserva el mismo borde, ícono y tipografía que ``campo_con_icono``.
    El import de ``calendario`` es local para evitar el ciclo con ``icono``.
    """
    caja, entry = campo_con_icono(
        parent,
        icono_nombre,
        placeholder=placeholder,
        ancho=ancho,
        state="readonly",
        **kwargs,
    )

    def abrir(_evento=None):
        abierto = getattr(entry, "_calendario_abierto", None)
        if abierto is not None and abierto.winfo_exists():
            abierto.lift()
            abierto.focus_set()
            return
        from views.components.calendario import Calendario

        entry._calendario_abierto = Calendario(
            parent.winfo_toplevel(),
            entry,
            formato=formato,
            al_cambiar=al_cambiar,
        )

    entry.bind("<Button-1>", abrir)
    # CustomTkinter coloca un tk.Entry interno que se queda con el clic.
    interno = getattr(entry, "_entry", None)
    if interno is not None:
        interno.bind("<Button-1>", abrir)
    icono_etiqueta = caja.winfo_children()[0]
    icono_etiqueta.bind("<Button-1>", abrir)
    return caja, entry


def entrada(parent, placeholder="", show=None, **kwargs):
    params = dict(
        fg_color=COLORES["blanco"],
        border_color=COLORES["borde_input"],
        border_width=1,
        text_color=COLORES["texto"],
        placeholder_text_color=COLORES["aux"],
        corner_radius=4,
        height=40,
        font=FUENTES["texto"],
    )
    params.update(kwargs)
    return ctk.CTkEntry(parent, placeholder_text=placeholder, show=show, **params)


class ComboCampo(ctk.CTkFrame):
    """Desplegable propio: campo con borde, valor a la izquierda y chevron.

    No usa la flecha interna de ``CTkComboBox``/``CTkOptionMenu`` (glifo roto)
    ni un ``place`` que tape el campo. El menú es un ``tkinter.Menu`` y el
    valor se guarda en una ``StringVar`` para conservar la API de los forms.
    """

    def __init__(
        self,
        master,
        values=(),
        ancho=200,
        variable=None,
        command=None,
        height=40,
        font=None,
        text_color=None,
        **kwargs,
    ):
        super().__init__(
            master,
            fg_color=COLORES["blanco"],
            border_width=1,
            border_color=COLORES["borde_input"],
            corner_radius=4,
            width=ancho,
            height=height,
            **kwargs,
        )
        self.grid_propagate(False)
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=0)
        self.grid_rowconfigure(0, weight=1)

        self._valores = [str(v) for v in values]
        self._variable = variable if variable is not None else tkinter.StringVar(self)
        self._command = command
        self._fuente = font or FUENTES["texto"]
        self._color = text_color or COLORES["texto"]

        self._valor = ctk.CTkLabel(
            self,
            text="",
            anchor="w",
            font=self._fuente,
            text_color=self._color,
            fg_color="transparent",
        )
        self._valor.grid(row=0, column=0, sticky="ew", padx=(12, 4))
        self._flecha = ctk.CTkLabel(
            self, text="", image=icono("chevron_abajo", 24), fg_color="transparent"
        )
        self._flecha.grid(row=0, column=1, sticky="e", padx=(0, 10))

        self._menu = tkinter.Menu(
            self,
            tearoff=0,
            bg=COLORES["blanco"],
            fg=self._color,
            activebackground=COLORES["fila_seleccionada"],
            activeforeground=self._color,
            font=self._fuente,
            bd=1,
            relief="flat",
        )
        for valor in self._valores:
            self._menu.add_command(label=valor, command=lambda v=valor: self._elegir(v))

        for widget in (self, self._valor, self._flecha):
            widget.bind("<Button-1>", self._abrir)
        self._trace = self._variable.trace_add(
            "write", lambda *_evento: self._sincronizar()
        )
        if not self._variable.get() and self._valores:
            self._variable.set(self._valores[0])
        self._sincronizar()

    def _sincronizar(self):
        if self.winfo_exists():
            self._valor.configure(text=self._variable.get())

    def _abrir(self, _evento=None):
        if self._valores:
            self._menu.post(
                self.winfo_rootx(), self.winfo_rooty() + self.winfo_height()
            )
        return "break"

    def _elegir(self, valor):
        self._menu.unpost()
        self._variable.set(valor)
        if self._command is not None:
            self._command(valor)

    def get(self):
        return self._variable.get()

    def set(self, valor):
        self._variable.set(str(valor))

    def destroy(self):
        if getattr(self, "_trace", None):
            self._variable.trace_remove("write", self._trace)
        if getattr(self, "_menu", None) is not None and self._menu.winfo_exists():
            self._menu.unpost()
            self._menu.destroy()
        super().destroy()


def combo(parent, values, ancho=200, **kwargs):
    """Campo desplegable del diseño, con flecha ``chevron_abajo``."""
    return ComboCampo(parent, values, ancho=ancho, **kwargs)


def field_label(parent, texto, obligatorio=True, **kwargs):
    """Etiqueta de campo: texto en #2B2B2B y solo '*' en #D52A2A."""
    cont = ctk.CTkFrame(parent, fg_color="transparent")
    ctk.CTkLabel(
        cont, text=texto, font=FUENTES["label"], text_color=COLORES["texto"], **kwargs
    ).pack(side="left")
    if obligatorio:
        ctk.CTkLabel(
            cont, text=" *", font=FUENTES["label"], text_color=COLORES["obligatorio"]
        ).pack(side="left")
    return cont


def etiqueta(parent, text, bold=False, secundario=False, obligatorio=False, **kwargs):
    if obligatorio:
        return field_label(parent, text, True, **kwargs)
    font = FUENTES["label_bold"] if bold else FUENTES["label"]
    color = COLORES["aux"] if secundario else COLORES["texto"]
    return ctk.CTkLabel(parent, text=text, font=font, text_color=color, **kwargs)


def titulo_pagina(parent, titulo, subtitulo):
    """Título + subtítulo sin botón volver (compatibilidad)."""
    ctk.CTkLabel(
        parent, text=titulo, font=FUENTES["titulo"], text_color=COLORES["texto"]
    ).pack(anchor="w")
    ctk.CTkLabel(
        parent,
        text=subtitulo,
        font=FUENTES["subtitulo"],
        text_color=COLORES["texto_secundario"],
    ).pack(anchor="w", pady=(4, 0))


def encabezado_pagina(parent, app, titulo, subtitulo):
    """Encabezado de las pantallas 03-09: volver 46x40 + 16 px + título/subtítulo."""
    fila = ctk.CTkFrame(parent, fg_color="transparent")
    fila.pack(fill="x", padx=32, pady=(32, 0))
    boton_volver(fila, app).pack(side="left")
    bloque = ctk.CTkFrame(fila, fg_color="transparent")
    bloque.pack(side="left", padx=(16, 0))
    ctk.CTkLabel(
        bloque, text=titulo, font=FUENTES["titulo"], text_color=COLORES["texto"]
    ).pack(anchor="w")
    ctk.CTkLabel(
        bloque,
        text=subtitulo,
        font=FUENTES["subtitulo"],
        text_color=COLORES["texto_secundario"],
    ).pack(anchor="w", pady=(4, 0))
    return fila


def separador(parent, **kwargs):
    return ctk.CTkFrame(parent, height=1, fg_color=COLORES["separador"], **kwargs)


def encabezado_seccion(parent, titulo, subtitulo=None, **kwargs):
    """Encabezado tipo franja azul tenue sin borde, título y nota juntos con leve separación."""
    letrero_params = dict(
        fg_color="#EFF6FF",
        border_width=0,
        corner_radius=6,
    )
    letrero_params.update(kwargs)
    contenedor = ctk.CTkFrame(parent, **letrero_params)

    fila = ctk.CTkFrame(contenedor, fg_color="transparent")
    fila.pack(fill="x", padx=14, pady=(8, 8))

    fuente_titulo = FUENTES.get("label_bold") or f(13, "bold")
    color_titulo = COLORES.get("texto_fuerte") or COLORES["texto"]
    fuente_sub = FUENTES.get("texto") or f(12, "regular")
    color_sub = COLORES.get("aux") or COLORES["texto_secundario"]

    ctk.CTkLabel(
        fila,
        text=titulo,
        font=fuente_titulo,
        text_color=color_titulo,
        anchor="w",
    ).pack(side="left")

    if subtitulo:
        ctk.CTkLabel(
            fila,
            text=subtitulo,
            font=fuente_sub,
            text_color=color_sub,
            anchor="w",
        ).pack(side="left", padx=(12, 0))

    return contenedor


def _ancho_chip(parent, text):
    """Ancho exacto del texto + 12 px de padding a cada lado."""
    fuente = tkfont.Font(root=parent, font=FUENTES["chip"])
    return fuente.measure(text) + 26


def chip(parent, text, bg, sizes=None):
    """Chip pastilla: alto 24, radio 12, ancho medido, sin relleno."""
    return ctk.CTkLabel(
        parent,
        text=text,
        width=_ancho_chip(parent, text),
        height=24,
        fg_color=bg,
        text_color=COLORES["chip_texto"],
        corner_radius=12,
        border_width=1,
        border_color=COLORES["borde_input"],
        font=FUENTES["chip"],
    )


def chip_tipo_fijo(parent, text, bg, ancho=64, alto=22):
    """Chip de tipo de ancho fijo para la lista de últimos registros."""
    return ctk.CTkLabel(
        parent,
        text=text,
        width=ancho,
        height=alto,
        fg_color=bg,
        text_color=COLORES["chip_texto"],
        corner_radius=alto // 2,
        border_width=1,
        border_color=COLORES["borde_input"],
        font=FUENTES["chip_tipo_fijo"],
    )


class SelectorTipo(ctk.CTkFrame):
    """Selector Entrada/Salida de 202x42, una sola pieza sin borde interno."""

    def __init__(self, master, variable=None, command=None, ancho=202, alto=42):
        super().__init__(
            master,
            width=ancho,
            height=alto,
            fg_color=COLORES["blanco"],
            border_width=1,
            border_color=COLORES["borde_input"],
            corner_radius=4,
        )
        self.grid_propagate(False)
        self.pack_propagate(False)
        self.variable = variable or ctk.StringVar(value="Entrada")
        self.command = command
        self.botones = {}
        self.grid_columnconfigure(0, weight=1, uniform="selector_tipo")
        self.grid_columnconfigure(1, weight=1, uniform="selector_tipo")
        self.grid_rowconfigure(0, weight=1)

        for columna, texto in enumerate(("Entrada", "Salida")):
            boton = ctk.CTkButton(
                self,
                text=texto,
                width=100,
                height=40,
                corner_radius=0,
                border_width=0,
                anchor="center",
                font=f(13, "semibold"),
                command=lambda t=texto: self._elegir(t),
            )
            boton.grid(row=0, column=columna, sticky="nsew")
            self.botones[texto] = boton
        self.set(self.variable.get())

    def _elegir(self, valor):
        self.set(valor)
        if self.command:
            self.command(valor)

    def set(self, valor):
        self.variable.set(valor)
        for texto, boton in self.botones.items():
            activo = texto == valor
            boton.configure(
                fg_color=COLORES["amarillo"] if activo else COLORES["blanco"],
                hover_color=(
                    COLORES["amarillo_hover"] if activo else COLORES["blanco"]
                ),
                text_color=COLORES["texto_fuerte"],
            )


def pill(parent, text, bg, fg):
    return chip(parent, text, bg)


def chip_boton(parent, text, bg, command=None, **kwargs):
    """Chip clicable: alto 24, radio 12, ancho medido, sin relleno."""
    params = dict(
        fg_color=bg,
        hover_color=bg,
        text_color=COLORES["chip_texto"],
        corner_radius=12,
        border_width=1,
        border_color=COLORES["borde_input"],
        font=FUENTES["chip"],
        height=24,
        width=_ancho_chip(parent, text),
    )
    params.update(kwargs)
    return ctk.CTkButton(parent, text=text, command=command, **params)


def circulo_icono(parent, nombre, size=72, imagen=36):
    circulo = ctk.CTkLabel(
        parent,
        text="",
        image=icono(nombre, imagen),
        width=size,
        height=size,
        fg_color=COLORES["gris_icono"],
        corner_radius=size // 2,
    )
    circulo.pack_propagate(False)
    circulo.grid_propagate(False)
    # CTkLabel reserva `corner_radius` de padx para el texto; aquí el círculo
    # mide 72 y sin este ajuste el ícono queda en 1x1.
    circulo._label.grid_configure(padx=0)
    return circulo