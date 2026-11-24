"""Tabla de datos reutilizable: encabezado rosa, filas con separador y selección.

Las filas y los botones de paginación se crean una sola vez y se reutilizan:
cambiar de página solo actualiza textos, colores y visibilidad. No hay
scrollbar interno ni bucles de ``after``.
"""

import tkinter.font as tkfont

import customtkinter as ctk

from views.theme import COLORES, FUENTES
from views.components.ui import icono


class TablaDatos(ctk.CTkFrame):
    """Tabla basada en CTkFrame/CTkLabel para control total del estilo.

    ``columnas`` es la lista de títulos y ``anchos`` la lista de anchos mínimos.
    La columna ``columna_flexible`` se estira. ``columna_pill`` dibuja esa
    columna como badge. ``por_pagina`` activa la paginación dentro de la
    tarjeta (10 filas por defecto).
    """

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
        **kwargs
    ):
        radio = kwargs.pop("corner_radius", 8)
        super().__init__(
            master,
            fg_color=COLORES["blanco"],
            border_width=1,
            border_color=COLORES["borde_tarjeta"],
            corner_radius=radio,
            **kwargs
        )
        self.columnas = list(columnas)
        self.anchos = list(anchos)
        self.fila_alto = fila_alto
        self.on_select = on_select
        self.columna_pill = columna_pill
        self.por_pagina = por_pagina
        self._por_pagina_efectiva = por_pagina or self.POR_PAGINA_DEFECTO
        self.paginas_visibles = paginas_visibles
        self.columna_flexible = (
            columna_flexible if columna_flexible is not None else len(anchos) - 1
        )
        self.filas = []
        self.seleccion = None
        self.pagina = 1
        self._indices = []
        self._fila_frames = []

        self._cabecera = ctk.CTkFrame(
            self, fg_color=COLORES["encabezado_tabla"], corner_radius=radio, height=40
        )
        self._cabecera.pack(fill="x", padx=1, pady=(1, 0))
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
            ).grid(row=0, column=i, sticky="ew", padx=(14 if i == 0 else 8, 6), pady=8)

        self.body = ctk.CTkFrame(self, fg_color=COLORES["blanco"], corner_radius=0)
        self.body.pack(fill="x", padx=1)
        self.body.grid_columnconfigure(0, weight=1)
        self._vacio = ctk.CTkLabel(
            self.body,
            text="No hay registros para mostrar",
            font=FUENTES["texto"],
            text_color=COLORES["aux"],
            anchor="w",
        )
        self._vacio.grid(row=0, column=0, sticky="w", padx=12, pady=14)
        self._vacio.grid_remove()
        self._crear_filas()

        # El expansor mantiene la paginación al fondo sin dejar huecos entre
        # la última fila y su línea gris.
        ctk.CTkFrame(self, fg_color="transparent").pack(fill="both", expand=True)

        self.pie = None
        self._botones_pagina = []
        if por_pagina is not None:
            self.pie = ctk.CTkFrame(
                self, fg_color=COLORES["blanco"], corner_radius=0, height=52
            )
            self.pie.pack(fill="x", side="bottom", padx=1, pady=(0, 1))
            self.pie.pack_propagate(False)
            ctk.CTkFrame(
                self.pie, fg_color=COLORES["linea_tabla"], height=1, corner_radius=0
            ).pack(fill="x", side="top")
            self._construir_paginacion()

    # ------------------------------------------------------------- estructura
    def _config_columnas(self, frame):
        for i, ancho in enumerate(self.anchos):
            frame.grid_columnconfigure(
                i, minsize=ancho, weight=1 if i == self.columna_flexible else 0
            )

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
            contenedor.grid(row=pos, column=0, sticky="ew")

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
                celda.grid(row=0, column=j, sticky="w", padx=(14 if j == 0 else 8, 6))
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
        marco.pack(side="right", padx=(0, 4))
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
            boton.grid(row=0, column=i, padx=(3, 0))
            self._botones_pagina.append(boton)

    # ------------------------------------------------------------------ datos
    @property
    def total_paginas(self):
        por = self._por_pagina_efectiva or max(1, len(self.filas))
        return max(1, (len(self.filas) + por - 1) // por)

    def set_filas(self, filas, seleccion=0):
        """Actualiza los widgets existentes con la página visible."""
        self.filas = list(filas or [])
        self.pagina = max(1, min(self.pagina, self.total_paginas))
        self._dibujar_pagina()
        if seleccion is not None and self._indices and seleccion in self._indices:
            self.seleccionar(seleccion)

    def _dibujar_pagina(self):
        for widget in self.body.winfo_children():
            widget.grid_remove()

        inicio = (self.pagina - 1) * self._por_pagina_efectiva
        visibles = self.filas[inicio : inicio + self._por_pagina_efectiva]
        self._indices = list(range(inicio, inicio + len(visibles)))
        if not visibles:
            self._vacio.grid(row=0, column=0, sticky="w", padx=12, pady=14)
        else:
            for pos, datos in enumerate(visibles):
                registro = self._fila_frames[pos]
                self._actualizar_fila(registro, datos)
                registro["contenedor"].grid(row=pos, column=0, sticky="ew")
                if pos < len(visibles) - 1:
                    registro["separador"].grid(
                        row=1, column=0, columnspan=len(self.columnas), sticky="ew"
                    )
                else:
                    registro["separador"].grid_remove()
            for pos in range(len(visibles), len(self._fila_frames)):
                self._fila_frames[pos]["contenedor"].grid_remove()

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

    # -------------------------------------------------------------- paginación
    def _dibujar_paginacion(self):
        total = self.total_paginas
        anterior, siguiente = self._botones_pagina[0], self._botones_pagina[-1]
        anterior.configure(
            image=icono("chevron_left", 16), command=self.pagina_anterior
        )
        siguiente.configure(
            image=icono("chevron_right", 16), command=self.pagina_siguiente
        )

        inicio = max(1, min(self.pagina - 1, total - self.paginas_visibles + 1))
        for i, boton in enumerate(self._botones_pagina[1:-1]):
            numero = inicio + i
            if numero > total:
                boton.grid_remove()
                continue
            activo = numero == self.pagina
            boton.grid(row=0, column=i + 1, padx=(3, 0))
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
        self.ir_a(self.pagina - 1)

    def pagina_siguiente(self):
        self.ir_a(self.pagina + 1)

    # --------------------------------------------------------------- selección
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

    def limpiar(self, mensaje="No hay registros para mostrar"):
        for widget in self.body.winfo_children():
            widget.grid_remove()
        self.filas = []
        self._indices = []
        self.seleccion = None
        self.pagina = 1
        self._vacio.configure(text=mensaje)
        self._vacio.grid(row=0, column=0, sticky="w", padx=12, pady=14)
        if self.pie is not None:
            self._dibujar_paginacion()


# Compatibilidad con imports anteriores.
TablaVisual = TablaDatos
