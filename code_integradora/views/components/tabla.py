"""Tabla de datos reutilizable: encabezado rosa, filas con separador y selección.

Sin scroll interno: muestra solo las filas que caben y, cuando se indica
``por_pagina``, coloca la paginación dentro de la propia tarjeta.
"""
import tkinter.font as tkfont

import customtkinter as ctk

from views.theme import COLORES, FUENTES
from views.components.ui import icono


class TablaDatos(ctk.CTkFrame):
    """Tabla basada en CTkFrame/CTkLabel para control total del estilo.

    ``columnas`` es la lista de títulos y ``anchos`` la lista de anchos mínimos.
    La última columna se estira. ``columna_pill`` dibuja esa columna como badge.
    ``por_pagina`` activa la franja de paginación de 52 px al fondo de la tarjeta.
    """

    def __init__(self, master, columnas, anchos, fila_alto=48, on_select=None,
                 columna_pill=None, por_pagina=None, columna_flexible=None,
                 paginas_visibles=5, **kwargs):
        rad = kwargs.pop("corner_radius", 8)
        super().__init__(master, fg_color=COLORES["blanco"], border_width=1,
                         border_color=COLORES["borde_tarjeta"], corner_radius=rad,
                         **kwargs)
        self.columnas = list(columnas)
        self.anchos = list(anchos)
        self.fila_alto = fila_alto
        self.on_select = on_select
        self.columna_pill = columna_pill
        self.por_pagina = por_pagina
        self.paginas_visibles = paginas_visibles
        self.columna_flexible = (columna_flexible if columna_flexible is not None
                                 else len(anchos) - 1)
        self.filas = []
        self._fila_frames = []
        self.seleccion = None
        self.pagina = 1
        self._por_pagina_efectiva = por_pagina
        self._por_defecto_cabida = False

        cabecera = ctk.CTkFrame(self, fg_color=COLORES["encabezado_tabla"],
                                corner_radius=6, height=40)
        cabecera.pack(fill="x", padx=2, pady=(2, 0))
        cabecera.pack_propagate(False)
        # Parche para que la parte inferior del encabezado quede plana.
        ctk.CTkFrame(cabecera, fg_color=COLORES["encabezado_tabla"],
                     corner_radius=0, height=8).pack(side="bottom", fill="x")
        self._config_columnas(cabecera)
        for i, titulo in enumerate(self.columnas):
            ctk.CTkLabel(cabecera, text=str(titulo).upper(), anchor="w",
                         font=FUENTES["tabla_encabezado"],
                         text_color=COLORES["encabezado_tabla_texto"],
                         fg_color="transparent").grid(
                             row=0, column=i, sticky="ew",
                             padx=(14 if i == 0 else 8, 6), pady=8)

        self.body = ctk.CTkFrame(self, fg_color=COLORES["blanco"], corner_radius=0)
        self.body.pack(fill="both", expand=True, padx=2, pady=(0, 0))

        self.pie = None
        if por_pagina is not None:
            self.pie = ctk.CTkFrame(self, fg_color=COLORES["blanco"],
                                    corner_radius=0, height=52)
            self.pie.pack(fill="x", padx=2, pady=(0, 2))
            self.pie.pack_propagate(False)

        self.bind("<Configure>", self._reajustar)

    def _reajustar(self, evento=None):
        """Recalcula cuántas filas caben si no hay un ``por_pagina`` fijo."""
        if self.por_pagina is not None or not self.filas:
            return
        alto = self.body.winfo_height()
        if alto < 40:
            return
        cabida = max(1, alto // (self.fila_alto + 1))
        if cabida != self._por_pagina_efectiva:
            self._por_pagina_efectiva = cabida
            self._dibujar_pagina()

    def _config_columnas(self, frame):
        for i, ancho in enumerate(self.anchos):
            frame.grid_columnconfigure(i, minsize=ancho,
                                       weight=1 if i == self.columna_flexible else 0)

    @property
    def total_paginas(self):
        por = self._por_pagina_efectiva or max(1, len(self.filas))
        return max(1, (len(self.filas) + por - 1) // por)

    def set_filas(self, filas, seleccion=0):
        """Dibuja las filas visibles y selecciona la primera por defecto."""
        self.filas = list(filas or [])
        if self.por_pagina is None:
            alto = self.body.winfo_height()
            if alto > 40:
                self._por_pagina_efectiva = max(
                    1, alto // (self.fila_alto + 1))
                self._por_defecto_cabida = True
            else:
                self._por_pagina_efectiva = max(1, len(self.filas))
        self.pagina = max(1, min(self.pagina, self.total_paginas))
        self.seleccion = (seleccion if seleccion is not None else 0)
        self._dibujar_pagina()

    def _dibujar_pagina(self):
        for w in self.body.winfo_children():
            w.destroy()
        self._fila_frames = []

        por = self._por_pagina_efectiva or max(1, len(self.filas))
        inicio = (self.pagina - 1) * por
        visibles = self.filas[inicio:inicio + por]
        for indice, datos in enumerate(visibles, start=inicio):
            self._agregar(datos, indice)
            if indice < inicio + len(visibles) - 1:
                ctk.CTkFrame(self.body, fg_color=COLORES["linea_tabla"],
                             height=1, corner_radius=0).pack(fill="x", side="top")

        if self.pie is not None:
            self._dibujar_paginacion()

        if (self.filas and self.seleccion is not None
                and 0 <= self.seleccion < len(self.filas)):
            self.seleccionar(self.seleccion)

    def _agregar(self, datos, indice):
        fila = ctk.CTkFrame(self.body, fg_color=COLORES["blanco"],
                            corner_radius=0, height=self.fila_alto)
        fila.pack(fill="x", side="top")
        fila.pack_propagate(False)

        inner = ctk.CTkFrame(fila, fg_color="transparent", corner_radius=0)
        inner.pack(fill="both", expand=True)
        self._config_columnas(inner)

        etiquetas = []
        for j, valor in enumerate(datos):
            celda = self._crear_celda(inner, valor, j)
            celda.grid(row=0, column=j, sticky="w",
                       padx=(14 if j == 0 else 8, 6))
            etiquetas.append(celda)

        self._fila_frames.append((fila, inner, tuple(datos), indice))
        for w in [fila, inner] + etiquetas:
            for objetivo in (w, getattr(w, "_label", None)):
                if objetivo is None:
                    continue
                objetivo.bind("<Button-1>",
                              lambda e, i=indice: self.seleccionar(i))
                objetivo.bind("<Enter>", lambda e, i=indice: self._hover(i, True))
                objetivo.bind("<Leave>", lambda e, i=indice: self._hover(i, False))

    def _crear_celda(self, contenedor, valor, indice):
        texto = str(valor if valor is not None else "")
        if self.columna_pill is not None and indice == self.columna_pill:
            ancho = tkfont.Font(font=FUENTES["chip_tipo"]).measure(texto) + 24
            entrada = texto.strip().lower() == "entrada"
            color = COLORES["chip_tipo"] if entrada else COLORES["pill_salida"]
            borde = COLORES["borde_input"] if entrada else color
            return ctk.CTkLabel(
                contenedor, text=texto, width=ancho, height=24, corner_radius=12,
                fg_color=color, border_width=1 if entrada else 0,
                border_color=borde,
                text_color=COLORES["chip_texto"], font=FUENTES["chip_tipo"])
        font = FUENTES["label_bold"] if indice == 0 else FUENTES["texto"]
        return ctk.CTkLabel(contenedor, text=texto, anchor="w", font=font,
                            text_color=COLORES["texto"], fg_color="transparent")

    def _dibujar_paginacion(self):
        for w in self.pie.winfo_children():
            w.destroy()
        total = self.total_paginas
        botones = ctk.CTkFrame(self.pie, fg_color="transparent")
        botones.pack(side="right", padx=(0, 4))
        self._boton_pagina(botones, self.pagina_anterior,
                           imagen="chevron_left")
        inicio = max(1, min(self.pagina - 1, total - self.paginas_visibles + 1))
        fin = min(total, inicio + self.paginas_visibles - 1)
        for numero in range(inicio, fin + 1):
            self._boton_pagina(botones, lambda n=numero: self.ir_a(n),
                               texto=str(numero), activo=numero == self.pagina)
        self._boton_pagina(botones, self.pagina_siguiente,
                           imagen="chevron_right")

    def _boton_pagina(self, padre, comando, texto="", imagen=None, activo=False):
        b = ctk.CTkButton(
            padre, text=texto, image=icono(imagen, 16) if imagen else None,
            width=28, height=28, corner_radius=4, command=comando,
            font=FUENTES["label_bold"],
            fg_color=COLORES["amarillo"] if activo else COLORES["blanco"],
            hover_color=COLORES["amarillo_hover"] if activo
            else COLORES["fila_hover"],
            text_color=COLORES["texto"],
            border_width=1, border_color=COLORES["borde_input"])
        b.pack(side="left", padx=(3, 0))

    def ir_a(self, pagina):
        self.pagina = max(1, min(pagina, self.total_paginas))
        self._dibujar_pagina()

    def pagina_anterior(self):
        self.ir_a(self.pagina - 1)

    def pagina_siguiente(self):
        self.ir_a(self.pagina + 1)

    def _pintar(self, indice, color):
        for fila, inner, _, i in self._fila_frames:
            if i == indice:
                fila.configure(fg_color=color)
                inner.configure(fg_color=color)

    def _hover(self, indice, entrando):
        if indice == self.seleccion:
            return
        self._pintar(indice, COLORES["fila_hover"] if entrando else COLORES["blanco"])

    def seleccionar(self, indice):
        if indice is None or not 0 <= indice < len(self.filas):
            return
        self.seleccion = indice
        for _, _, _, i in self._fila_frames:
            self._pintar(i, COLORES["fila_seleccionada"] if i == indice
                         else COLORES["blanco"])
        if self.on_select:
            datos = self.filas[indice]
            try:
                self.on_select(indice, datos)
            except TypeError:
                self.on_select(datos)

    def limpiar(self, mensaje="No hay registros para mostrar"):
        for w in self.body.winfo_children():
            w.destroy()
        self.filas = []
        self._fila_frames = []
        self.seleccion = None
        self.pagina = 1
        if self.pie is not None:
            self._dibujar_paginacion()
        ctk.CTkLabel(self.body, text=mensaje, font=FUENTES["texto"],
                     text_color=COLORES["aux"]).pack(anchor="w", padx=12, pady=14)


# Compatibilidad con imports anteriores.
TablaVisual = TablaDatos
