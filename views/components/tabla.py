"""Tabla de datos reutilizable: encabezado rosa, filas con separador y selección."""

import tkinter.font as tkfont
import customtkinter as ctk

from views.theme import COLORES, FUENTES
from views.components.ui import boton_con_icono, icono


class TablaDatos(ctk.CTkFrame):
    """Tabla basada en CTkFrame/CTkLabel con paginación externa por debajo."""

    POR_PAGINA_DEFECTO = 10

    def __init__(
        self,
        master,
        columnas,
        anchos,
        fila_alto=48,
        on_select=None,
        columna_pill=None,
        por_pagina=None,
        columna_flexible=None,
        paginas_visibles=5,
        distribucion_uniforme=False,
        texto_accion_vacio=None,
        on_accion_vacio=None,
        icono_accion_vacio="user_plus",
        **kwargs
    ):
        radio = kwargs.pop("corner_radius", 8)
        super().__init__(master, fg_color="transparent", corner_radius=0, **kwargs)

        self.columnas = list(columnas)
        self.anchos = list(anchos)
        self.fila_alto = fila_alto
        self.on_select = on_select
        self.columna_pill = columna_pill
        self.por_pagina = por_pagina
        self._por_pagina_efectiva = por_pagina or self.POR_PAGINA_DEFECTO
        self.paginas_visibles = paginas_visibles
        self.distribucion_uniforme = distribucion_uniforme
        self.columna_flexible = (
            columna_flexible if columna_flexible is not None else len(anchos) - 1
        )
        self.filas = []
        self.seleccion = None
        self.pagina = 1
        self._indices = []
        self._fila_frames = []

        # Contenedor principal de la tabla con borde continuo
        self.caja = ctk.CTkFrame(
            self,
            fg_color=COLORES["blanco"],
            border_width=1,
            border_color="#CCCCCC",
            corner_radius=radio,
        )
        self.caja.pack(fill="x")

        self._cabecera = ctk.CTkFrame(
            self.caja,
            fg_color=COLORES["encabezado_tabla"],
            corner_radius=radio - 2,
            height=40,
        )
        self._cabecera.pack(fill="x", padx=2, pady=(2, 0))
        self._cabecera.pack_propagate(False)
        self._config_columnas(self._cabecera)
        for i, titulo in enumerate(self.columnas):
            ctk.CTkLabel(
                self._cabecera,
                text=str(titulo).upper(),
                anchor="w",
                font=FUENTES["tabla_encabezado"],
                text_color=COLORES["encabezado_tabla_texto"],
                fg_color="transparent",
            ).grid(row=0, column=i, sticky="ew", padx=(16 if i == 0 else 10, 8), pady=8)

        self.body = ctk.CTkFrame(
            self.caja,
            fg_color=COLORES["blanco"],
            corner_radius=0,
            height=self._por_pagina_efectiva * self.fila_alto,
        )
        self.body.pack(fill="x", padx=2, pady=(0, 2))
        self.body.pack_propagate(False)
        self.body.grid_columnconfigure(0, weight=1)

        # Estado vacío dentro del cuerpo de la tabla (ícono + texto + botón amarillo apagado)
        self._vacio_box = ctk.CTkFrame(
            self.body, fg_color=COLORES["blanco"], corner_radius=0
        )
        ctk.CTkLabel(
            self._vacio_box,
            text="",
            image=icono("search", 32),
            fg_color="transparent",
        ).pack(anchor="center", pady=(0, 10))
        self._vacio = ctk.CTkLabel(
            self._vacio_box,
            text="No hay registros para mostrar",
            font=FUENTES["texto"],
            text_color=COLORES["aux"],
            anchor="center",
            justify="center",
        )
        self._vacio.pack(anchor="center")

        self._btn_vacio = None
        if texto_accion_vacio and on_accion_vacio:
            self._btn_vacio = boton_con_icono(
                self._vacio_box,
                texto_accion_vacio,
                icono_accion_vacio,
                command=on_accion_vacio,
                height=36,
                fg_color="#EFE49A",
                hover_color="#E5D67D",
                text_color="#4A4528",
                border_width=1,
                border_color="#D1C166",
            )
            self._btn_vacio.pack(anchor="center", pady=(16, 0))

        self._crear_filas()

        # Paginación por fuera, debajo del borde de la tabla
        self.pie = None
        self._botones_pagina = []
        if por_pagina is not None:
            self.pie = ctk.CTkFrame(self, fg_color="transparent", height=34)
            self.pie.pack(fill="x", pady=(10, 0))
            self._construir_paginacion()
            self._dibujar_paginacion()

    def _config_columnas(self, frame):
        for i, ancho in enumerate(self.anchos):
            if self.distribucion_uniforme:
                peso = 0 if i == 0 and ancho <= 90 else 1
                grupo = "" if peso == 0 else "equidistante"
                frame.grid_columnconfigure(i, minsize=ancho, weight=peso, uniform=grupo)
            else:
                peso = 2 if i == self.columna_flexible else 1
                frame.grid_columnconfigure(i, minsize=ancho, weight=peso)

    def _crear_filas(self):
        for pos in range(self._por_pagina_efectiva):
            contenedor = ctk.CTkFrame(
                self.body,
                fg_color=COLORES["blanco"],
                corner_radius=0,
                height=self.fila_alto,
            )
            contenedor.grid_columnconfigure(0, weight=1)
            contenedor.grid_rowconfigure(0, weight=1)
            contenedor.grid_rowconfigure(1, weight=0)

            inner = ctk.CTkFrame(contenedor, fg_color="transparent", corner_radius=0)
            inner.grid(row=0, column=0, columnspan=len(self.columnas), sticky="nsew")
            self._config_columnas(inner)
            etiquetas = []
            for j in range(len(self.columnas)):
                celda = ctk.CTkLabel(
                    inner,
                    text="",
                    anchor="w",
                    font=FUENTES["texto"],
                    text_color=COLORES["texto"],
                    fg_color="transparent",
                )
                celda.grid(row=0, column=j, sticky="w", padx=(16 if j == 0 else 10, 8))
                etiquetas.append(celda)

            separador = ctk.CTkFrame(
                contenedor, fg_color=COLORES["linea_tabla"], height=1, corner_radius=0
            )
            separador.grid(row=1, column=0, columnspan=len(self.columnas), sticky="ew")

            registro = {
                "contenedor": contenedor,
                "inner": inner,
                "etiquetas": etiquetas,
                "separador": separador,
                "pos": pos,
            }
            self._fila_frames.append(registro)
            for widget in [contenedor, inner] + etiquetas:
                widget.bind(
                    "<Button-1>", lambda _e, p=pos: self._seleccionar_posicion(p)
                )
                widget.bind("<Enter>", lambda _e, p=pos: self._hover(p, True))
                widget.bind("<Leave>", lambda _e, p=pos: self._hover(p, False))

    def _construir_paginacion(self):
        marco = ctk.CTkFrame(self.pie, fg_color="transparent")
        marco.pack(side="right")
        total_botones = self.paginas_visibles + 2
        for i in range(total_botones):
            boton = ctk.CTkButton(
                marco,
                text="",
                width=28,
                height=28,
                corner_radius=4,
                font=FUENTES["label_bold"],
                border_width=1,
                border_color=COLORES["borde_input"],
                fg_color=COLORES["blanco"],
                hover_color=COLORES["fila_hover"],
                text_color=COLORES["texto"],
            )
            boton.grid(row=0, column=i, padx=(4, 0))
            self._botones_pagina.append(boton)

    @property
    def total_paginas(self):
        por = self._por_pagina_efectiva or max(1, len(self.filas))
        return max(1, (len(self.filas) + por - 1) // por)

    def set_filas(self, filas, seleccion=0):
        self.filas = list(filas or [])
        self.pagina = max(1, min(self.pagina, self.total_paginas))
        self._dibujar_pagina()
        if seleccion is not None and self._indices and seleccion in self._indices:
            self.seleccionar(seleccion)

    def _dibujar_pagina(self):
        self._vacio_box.pack_forget()
        for reg in self._fila_frames:
            reg["contenedor"].pack_forget()

        inicio = (self.pagina - 1) * self._por_pagina_efectiva
        visibles = self.filas[inicio : inicio + self._por_pagina_efectiva]
        self._indices = list(range(inicio, inicio + len(visibles)))
        if not visibles:
            self._vacio_box.pack(expand=True)
        else:
            for pos, datos in enumerate(visibles):
                registro = self._fila_frames[pos]
                self._actualizar_fila(registro, datos)
                registro["contenedor"].pack(fill="x")
                if pos == len(visibles) - 1 and len(visibles) == self._por_pagina_efectiva:
                    registro["separador"].grid_remove()
                else:
                    registro["separador"].grid(
                        row=1, column=0, columnspan=len(self.columnas), sticky="ew"
                    )

        if self.pie is not None:
            self._dibujar_paginacion()

    def _actualizar_fila(self, registro, datos):
        for j, etiqueta in enumerate(registro["etiquetas"]):
            valor = datos[j] if j < len(datos) else ""
            texto = str(valor if valor is not None else "")
            if self.columna_pill is not None and j == self.columna_pill:
                ancho = tkfont.Font(font=FUENTES["chip_tipo"]).measure(texto) + 24
                entrada = texto.strip().lower() == "entrada"
                fondo = COLORES["chip_tipo"] if entrada else COLORES["pill_salida"]
                etiqueta.configure(
                    text=texto,
                    width=ancho,
                    height=24,
                    corner_radius=12,
                    fg_color=fondo,
                    border_width=1 if entrada else 0,
                    border_color=(COLORES["borde_input"] if entrada else fondo),
                    text_color=COLORES["chip_texto"],
                    font=FUENTES["chip_tipo"],
                )
            else:
                etiqueta.configure(
                    text=texto,
                    font=(FUENTES["label_bold"] if j == 0 else FUENTES["texto"]),
                    text_color=COLORES["texto"],
                    fg_color="transparent",
                    corner_radius=0,
                    border_width=0,
                )

    def _dibujar_paginacion(self):
        total = self.total_paginas
        anterior, siguiente = self._botones_pagina[0], self._botones_pagina[-1]
        puede_ant = self.pagina > 1 and len(self.filas) > 0
        puede_sig = self.pagina < total and len(self.filas) > 0

        anterior.configure(
            image=icono("chevron_left", 16),
            command=self.pagina_anterior,
            state="normal" if puede_ant else "disabled",
            fg_color=COLORES["blanco"] if puede_ant else "#E5E5E5",
            hover_color=COLORES["fila_hover"] if puede_ant else "#E5E5E5",
            border_color=COLORES["borde_input"] if puede_ant else "#D4D4D4",
            text_color=COLORES["texto"] if puede_ant else COLORES["aux"],
        )
        siguiente.configure(
            image=icono("chevron_right", 16),
            command=self.pagina_siguiente,
            state="normal" if puede_sig else "disabled",
            fg_color=COLORES["blanco"] if puede_sig else "#E5E5E5",
            hover_color=COLORES["fila_hover"] if puede_sig else "#E5E5E5",
            border_color=COLORES["borde_input"] if puede_sig else "#D4D4D4",
            text_color=COLORES["texto"] if puede_sig else COLORES["aux"],
        )

        inicio = max(1, min(self.pagina - 1, total - self.paginas_visibles + 1))
        for i, boton in enumerate(self._botones_pagina[1:-1]):
            numero = inicio + i
            if numero > total:
                boton.grid_remove()
                continue
            activo = numero == self.pagina
            boton.grid(row=0, column=i + 1, padx=(4, 0))
            boton.configure(
                text=str(numero),
                command=lambda n=numero: self.ir_a(n),
                fg_color=(COLORES["amarillo"] if activo else COLORES["blanco"]),
                hover_color=(
                    COLORES["amarillo_hover"] if activo else COLORES["fila_hover"]
                ),
                text_color=COLORES["texto"],
            )

    def ir_a(self, pagina):
        self.pagina = max(1, min(pagina, self.total_paginas))
        self._dibujar_pagina()

    def pagina_anterior(self):
        if self.pagina > 1:
            self.ir_a(self.pagina - 1)

    def pagina_siguiente(self):
        if self.pagina < self.total_paginas:
            self.ir_a(self.pagina + 1)

    def _seleccionar_posicion(self, pos):
        if pos < len(self._indices):
            self.seleccionar(self._indices[pos])

    def _pintar(self, indice, color):
        for registro in self._fila_frames:
            if (
                registro["pos"] < len(self._indices)
                and self._indices[registro["pos"]] == indice
            ):
                registro["contenedor"].configure(fg_color=color)
                registro["inner"].configure(fg_color=color)

    def _hover(self, pos, entrando):
        if pos >= len(self._indices):
            return
        indice = self._indices[pos]
        if indice == self.seleccion:
            return
        self._pintar(indice, COLORES["fila_hover"] if entrando else COLORES["blanco"])

    def seleccionar(self, indice):
        if indice is None or not 0 <= indice < len(self.filas):
            return
        self.seleccion = indice
        for registro in self._fila_frames:
            color = COLORES["blanco"]
            if (
                registro["pos"] < len(self._indices)
                and self._indices[registro["pos"]] == indice
            ):
                color = COLORES["fila_seleccionada"]
            registro["contenedor"].configure(fg_color=color)
            registro["inner"].configure(fg_color=color)
        if self.on_select:
            datos = self.filas[indice]
            try:
                self.on_select(indice, datos)
            except TypeError:
                self.on_select(datos)

    def limpiar(self, mensaje="No hay registros para mostrar", mostrar_boton=True):
        for reg in self._fila_frames:
            reg["contenedor"].pack_forget()
        self.filas = []
        self._indices = []
        self.seleccion = None
        self.pagina = 1
        self._vacio.configure(text=mensaje)
        if self._btn_vacio is not None:
            if mostrar_boton:
                self._btn_vacio.pack(anchor="center", pady=(16, 0))
            else:
                self._btn_vacio.pack_forget()
        self._vacio_box.pack(expand=True)
        if self.pie is not None:
            self._dibujar_paginacion()


TablaVisual = TablaDatos