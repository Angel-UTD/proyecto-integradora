"""Tabla de datos reutilizable: encabezado rosa, filas con separador y selección."""
import customtkinter as ctk

from views.theme import COLORES, FUENTES


class TablaDatos(ctk.CTkFrame):
    """Tabla basada en CTkFrame/CTkLabel para control total del estilo.

    ``columnas`` es la lista de títulos y ``anchos`` la lista de anchos mínimos.
    La última columna se estira. ``columna_pill`` dibuja esa columna como badge.
    """

    def __init__(self, master, columnas, anchos, fila_alto=40, on_select=None,
                 columna_pill=None, **kwargs):
        super().__init__(master, fg_color=COLORES["blanco"], border_width=1,
                         border_color=COLORES["borde_tarjeta"], corner_radius=8, **kwargs)
        self.columnas = list(columnas)
        self.anchos = list(anchos)
        self.fila_alto = fila_alto
        self.on_select = on_select
        self.columna_pill = columna_pill
        self.filas = []
        self._fila_frames = []
        self.seleccion = None

        cabecera = ctk.CTkFrame(self, fg_color=COLORES["encabezado_tabla"],
                                corner_radius=6, height=38)
        cabecera.pack(fill="x", padx=2, pady=(2, 0))
        cabecera.pack_propagate(False)
        # Parche para que la parte inferior del encabezado quede plana.
        ctk.CTkFrame(cabecera, fg_color=COLORES["encabezado_tabla"],
                     corner_radius=0, height=8).place(
                         relx=0, rely=1, anchor="sw", relwidth=1)
        self._config_columnas(cabecera)
        for i, titulo in enumerate(self.columnas):
            ctk.CTkLabel(cabecera, text=str(titulo).upper(), anchor="w",
                         font=FUENTES["tabla_encabezado"], text_color="#000000",
                         fg_color="transparent").grid(
                             row=0, column=i, sticky="ew",
                             padx=(14 if i == 0 else 8, 6), pady=8)

        self.body = ctk.CTkScrollableFrame(
            self, fg_color=COLORES["blanco"], corner_radius=0,
            scrollbar_fg_color=COLORES["blanco"],
            scrollbar_button_color=COLORES["scrollbar"],
            scrollbar_button_hover_color=COLORES["scrollbar_hover"])
        try:
            self.body._scrollbar.configure(width=6)
        except Exception:
            pass
        self.body.pack(fill="both", expand=True, padx=2, pady=(0, 2))

    def _config_columnas(self, frame):
        for i, ancho in enumerate(self.anchos):
            frame.grid_columnconfigure(i, minsize=ancho,
                                       weight=1 if i == len(self.anchos) - 1 else 0)

    def set_filas(self, filas, seleccion=0):
        """Dibuja las filas y selecciona la primera por defecto."""
        for w in self.body.winfo_children():
            w.destroy()
        self.filas = list(filas or [])
        self._fila_frames = []
        self.seleccion = None

        for datos in self.filas:
            self._agregar(datos)

        if seleccion is None:
            seleccion = 0
        if self.filas and 0 <= seleccion < len(self.filas):
            self.seleccionar(seleccion)

    def _agregar(self, datos):
        indice = len(self._fila_frames)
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
            celda.grid(row=0, column=j, sticky="ew",
                       padx=(14 if j == 0 else 8, 6))
            etiquetas.append(celda)

        # La línea va también después de la última fila.
        ctk.CTkFrame(self.body, fg_color=COLORES["separador"],
                     height=1, corner_radius=0).pack(fill="x", side="top")

        self._fila_frames.append((fila, inner, tuple(datos)))
        for w in [fila, inner] + etiquetas:
            for objetivo in (w, getattr(w, "_label", None)):
                if objetivo is None:
                    continue
                objetivo.bind("<Button-1>",
                              lambda e, i=indice: self.seleccionar(i))
                objetivo.bind("<Enter>",
                              lambda e, i=indice: self._hover(i, True))
                objetivo.bind("<Leave>",
                              lambda e, i=indice: self._hover(i, False))

    def _crear_celda(self, contenedor, valor, indice):
        texto = str(valor if valor is not None else "")
        if self.columna_pill is not None and indice == self.columna_pill:
            es_entrada = texto.strip().lower().startswith("e")
            bg = COLORES["pill_entrada"] if es_entrada else COLORES["pill_salida"]
            return ctk.CTkLabel(
                contenedor, text=f"  {texto}  ", width=0, height=22, corner_radius=11,
                fg_color=bg, border_width=1, border_color="#262626",
                text_color="#262626", font=("Segoe UI", 10, "bold"))
        font = FUENTES["label_bold"] if indice == 0 else FUENTES["texto"]
        return ctk.CTkLabel(contenedor, text=texto, anchor="w", font=font,
                            text_color=COLORES["texto"], fg_color="transparent")

    def _pintar(self, indice, color):
        if 0 <= indice < len(self._fila_frames):
            fila, inner, _ = self._fila_frames[indice]
            fila.configure(fg_color=color)
            inner.configure(fg_color=color)

    def _hover(self, indice, entrando):
        if indice == self.seleccion:
            return
        self._pintar(indice, COLORES["fila_hover"] if entrando else COLORES["blanco"])

    def seleccionar(self, indice):
        if indice is None or not 0 <= indice < len(self._fila_frames):
            return
        self.seleccion = indice
        for i in range(len(self._fila_frames)):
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
        ctk.CTkLabel(self.body, text=mensaje, font=FUENTES["texto"],
                     text_color=COLORES["texto_secundario"]).pack(
                         anchor="w", padx=12, pady=14)


# Compatibilidad con imports anteriores.
TablaVisual = TablaDatos
