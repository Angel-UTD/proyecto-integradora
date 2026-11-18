"""Tabla visual reutilizable con encabezado rosa, filas seleccionables y píldoras."""
import customtkinter as ctk
from views.theme import COLORES, FUENTES


class TablaVisual(ctk.CTkFrame):
    """Tabla basada en CTkFrame/CTkLabel para control total del estilo.

    ``columnas`` es una lista de textos para el encabezado y ``anchos`` la
    lista de anchos en píxeles (debe tener la misma longitud).
    ``columna_pill`` indica qué índice se dibuja como píldora (TIPO).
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
                                corner_radius=0, height=fila_alto)
        cabecera.pack(fill="x", side="top")
        cabecera.pack_propagate(False)
        for texto, ancho in zip(self.columnas, self.anchos):
            ctk.CTkLabel(cabecera, text=str(texto).upper(), anchor="w",
                         font=FUENTES["tabla_encabezado"], text_color="#000000",
                         fg_color="transparent", width=ancho).pack(
                             side="left", padx=(10, 2), ipady=2)

        ctk.CTkFrame(self, height=1, fg_color=COLORES["separador"]).pack(fill="x")

        self.body = ctk.CTkScrollableFrame(self, fg_color=COLORES["blanco"],
                                           corner_radius=0)
        self.body.pack(fill="both", expand=True)

    def set_filas(self, filas, seleccion=None):
        """Dibuja ``filas`` (lista de secuencias) y selecciona un índice."""
        for w in self.body.winfo_children():
            w.destroy()
        self.filas = list(filas or [])
        self._fila_frames = []
        self.seleccion = None

        for i, fila in enumerate(self.filas):
            cont = ctk.CTkFrame(self.body, fg_color=COLORES["blanco"],
                                corner_radius=0, height=self.fila_alto)
            cont.pack(fill="x", side="top")
            cont.pack_propagate(False)
            self._fila_frames.append(cont)

            for j, (valor, ancho) in enumerate(zip(fila, self.anchos)):
                celda = self._crear_celda(cont, valor, j, ancho)
                celda.pack(side="left", padx=(10, 2), fill="y")
                celda.bind("<Button-1>", lambda e, idx=i: self.seleccionar(idx))
            cont.bind("<Button-1>", lambda e, idx=i: self.seleccionar(idx))

            if i < len(self.filas) - 1:
                ctk.CTkFrame(self.body, height=1,
                             fg_color=COLORES["separador"]).pack(fill="x", side="top")

        if seleccion is not None and 0 <= seleccion < len(self.filas):
            self.seleccionar(seleccion)

    def _crear_celda(self, contenedor, valor, indice, ancho):
        texto = str(valor if valor is not None else "")
        if self.columna_pill is not None and indice == self.columna_pill:
            es_entrada = texto.strip().lower().startswith("e")
            bg = COLORES["pill_entrada"] if es_entrada else COLORES["pill_salida"]
            return ctk.CTkLabel(contenedor, text=f"  {texto}  ", width=ancho,
                                height=22, corner_radius=11, fg_color=bg,
                                border_width=1, border_color="#262626",
                                text_color="#262626", font=("Segoe UI", 10, "bold"))
        font = FUENTES["label_bold"] if indice == 0 else FUENTES["texto"]
        return ctk.CTkLabel(contenedor, text=texto, width=ancho, anchor="w",
                            font=font, text_color=COLORES["texto"],
                            fg_color="transparent")

    def seleccionar(self, indice):
        if indice < 0 or indice >= len(self._fila_frames):
            return
        self.seleccion = indice
        for i, frame in enumerate(self._fila_frames):
            frame.configure(fg_color=(COLORES["fila_seleccionada"]
                                      if i == indice else COLORES["blanco"]))
        if self.on_select:
            try:
                self.on_select(indice, self.filas[indice])
            except TypeError:
                self.on_select(self.filas[indice])

    def limpiar(self, mensaje="No hay registros para mostrar"):
        for w in self.body.winfo_children():
            w.destroy()
        self.filas = []
        self._fila_frames = []
        self.seleccion = None
        ctk.CTkLabel(self.body, text=mensaje, font=FUENTES["texto"],
                     text_color=COLORES["texto_secundario"]).pack(anchor="w", padx=12, pady=14)
