"""Pantalla 02: Menú principal."""

import customtkinter as ctk
from datetime import datetime

from views.theme import COLORES, FUENTES
from views.components.ui import (
    tarjeta,
    tarjeta_filtros,
    boton_primario,
    boton_secundario,
    boton_con_icono,
    boton_excel,
    boton_pdf,
    campo_con_icono,
    entrada,
    etiqueta,
    titulo_pagina,
    pill,
    icono,
    barra_superior,
    circulo_icono,
    chip_boton,
    encabezado_pagina,
    combo,
    chip,
    chip_tipo_fijo,
    SelectorTipo,
)
from views.components.tabla import TablaDatos
from views.components import dialogos
from views.components.helpers import (
    BasePage,
    _limpio,
    fecha_es,
    hora_12h,
    _nombre_completo,
    _nombre_checado,
    _recortar,
    _fecha_mostrar,
    _hora_mostrar,
    _hora_am_pm,
    exportar_excel,
    exportar_pdf,
)


class MenuPrincipal(BasePage):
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
        barra_superior(self, app)

        center = ctk.CTkFrame(self, fg_color=COLORES["fondo"])
        center.pack(expand=True, fill="both")
        bloque = ctk.CTkFrame(center, fg_color="transparent")
        bloque.pack(expand=True)

        ctk.CTkLabel(
            bloque,
            text="Bienvenido",
            font=FUENTES["bienvenido"],
            text_color=COLORES["texto"],
        ).pack()
        ctk.CTkLabel(
            bloque,
            text="Selecciona el módulo con el que deseas trabajar",
            font=FUENTES["subtitulo_grande"],
            text_color=COLORES["texto_secundario"],
        ).pack(pady=(8, 0))

        mosaico = ctk.CTkFrame(bloque, fg_color="transparent")
        mosaico.pack(pady=(40, 0))

        self._tarjeta_modulo(
            mosaico,
            0,
            "user",
            "Personal",
            "Da de alta empleados, consulta sus datos y actualízalos cuando sea necesario.",
            (
                ("Registrar", "chip_registrar", "p_reg"),
                ("Actualizar", "chip_actualizar", "p_act"),
                #("Consultar", "chip_consultar", "p_con"),
            ),
            "Entrar a Personal",
            "p_con",
            app,
        )

        self._tarjeta_modulo(
            mosaico,
            1,
            "clipboard_check",
            "Checados",
            "Registra entradas y salidas, corrige registros, consulta el historial o elimina un checado.",
            (
                ("Registrar", "chip_registrar", "c_reg"),
                ("Actualizar", "chip_actualizar", "c_act"),
                #("Consultar", "chip_consultar", "c_hist"),
                ("Eliminar", "chip_eliminar", "c_del"),
            ),
            "Entrar a Checados",
            "c_hist",
            app,
        )

    def _tarjeta_modulo(
        self,
        padre,
        columna,
        icono_nombre,
        titulo,
        descripcion,
        chips,
        texto_boton,
        clave,
        app,
    ):
        card = tarjeta(padre, width=440, height=336)
        card.pack(side="left", padx=0 if columna == 0 else (32, 0))
        card.pack_propagate(False)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=32, pady=32)

        circulo_icono(inner, icono_nombre).pack(anchor="w")
        ctk.CTkLabel(
            inner,
            text=titulo,
            font=FUENTES["titulo_tarjeta"],
            text_color=COLORES["texto"],
        ).pack(anchor="w", pady=(18, 0))
        ctk.CTkLabel(
            inner,
            text=descripcion,
            font=FUENTES["texto"],
            text_color=COLORES["texto_secundario"],
            wraplength=376,
            justify="left",
            anchor="w",
        ).pack(anchor="w", pady=(16, 0))

        fila_chips = ctk.CTkFrame(inner, fg_color="transparent")
        fila_chips.pack(anchor="w", pady=(16, 0))
        for texto, color, destino in chips:
            chip_boton(
                fila_chips,
                texto,
                COLORES[color],
                command=lambda k=destino: app.show_page(k),
            ).pack(side="left", padx=(0, 8))

        boton_primario(
            inner, texto_boton, command=lambda: app.show_page(clave), height=44
        ).pack(fill="x", side="bottom")
