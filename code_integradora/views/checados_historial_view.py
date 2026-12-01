"""Pantalla 08: Historial de checados."""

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
    campo_fecha,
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
from views.components.calendario import asignar_texto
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


class HistorialChecados(BasePage):
    """CHECADOS > Historial: filtros, tabla con píldoras, paginación y Excel."""

    PAGE_SIZE = 8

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
        wrap = ctk.CTkFrame(self, fg_color="transparent")
        wrap.pack(fill="both", expand=True)
        encabezado_pagina(
            wrap,
            app,
            "Historial de checados",
            "Consulta los registros de entrada y salida",
        )

        filtros = tarjeta_filtros(wrap)
        filtros.pack(fill="x", padx=32, pady=(24, 24))
        f = ctk.CTkFrame(filtros, fg_color="transparent")
        f.pack(fill="x", padx=20, pady=20)
        for i in range(4):
            f.grid_columnconfigure(i, weight=1, minsize=145)
        f.grid_columnconfigure(4, weight=0)

        self.numero = self._filtro(
            f, "Número de empleado", "user", 0, placeholder="Todos"
        )
        hoy = datetime.now().strftime("%Y/%m/%d")
        self.desde = self._filtro(
            f, "Fecha inicial", "calendar_up", 1, placeholder=hoy, fecha=True
        )
        self.hasta = self._filtro(
            f, "Fecha final", "calendar_down", 2, placeholder=hoy, fecha=True
        )
        etiqueta(f, "Tipo", obligatorio=True).grid(
            row=0, column=3, sticky="w", padx=(0, 16), pady=(0, 6)
        )
        self.tipo = combo(f, ["Todos", "Entrada", "Salida"])
        self.tipo.set("Todos")
        self.tipo.grid(row=1, column=3, sticky="ew", padx=(0, 16))
        boton_con_icono(
            f, "Buscar", "search", command=self.buscar, width=130, height=40
        ).grid(row=1, column=4, sticky="w")

        pie = ctk.CTkFrame(wrap, fg_color="transparent")
        pie.pack(fill="x", side="bottom", padx=32, pady=(12, 32))
        boton_excel(pie, command=self.exportar).pack(side="left")
        boton_pdf(pie, command=self.exportar_pdf).pack(side="left", padx=(27, 0))

        cuerpo = ctk.CTkFrame(wrap, fg_color="transparent")
        cuerpo.pack(fill="both", expand=True, padx=32)
        self.tabla = TablaDatos(
            cuerpo,
            columnas=["ID", "NÚM. EMPLEADO", "NOMBRE", "FECHA", "HORA", "TIPO"],
            anchos=[80, 130, 230, 120, 90, 110],
            columna_pill=5,
            columna_flexible=2,
            por_pagina=10,
            paginas_visibles=3,
            fila_alto=42,
            corner_radius=10,
        )
        self.tabla.pack(fill="both", expand=True)

        self.todos = []
        self.filtrados = []
        self.pagina = 1
        self.cargar()

    def _filtro(self, padre, texto, nombre_icono, columna, placeholder="", fecha=False):
        etiqueta(padre, texto, obligatorio=True).grid(
            row=0, column=columna, sticky="w", padx=(0, 16), pady=(0, 6)
        )
        if fecha:
            marco, entry = campo_fecha(
                padre,
                placeholder=placeholder,
                ancho=180,
                formato="%Y/%m/%d",
                icono_nombre=nombre_icono,
            )
        else:
            marco, entry = campo_con_icono(
                padre, nombre_icono, placeholder=placeholder, ancho=180
            )
        marco.grid(row=1, column=columna, sticky="ew", padx=(0, 16))
        entry.bind("<Return>", lambda e: self.buscar())
        return entry

    @staticmethod
    def _id(registro):
        try:
            return int(registro.get("id"))
        except Exception:
            return 0

    def cargar(self):
        try:
            registros = self.checados.listar(limit=10000, include_deleted=True)
        except Exception:
            registros = []
        self.todos = []
        for r in registros:
            self.todos.append(
                {
                    "id": r.get("id", ""),
                    "numero": r.get("numero_empleado", ""),
                    "nombre": _limpio(r.get("nombre")),
                    "fecha": _fecha_mostrar(r.get("fecha")),
                    "hora": _hora_mostrar(r.get("hora")),
                    "tipo": (
                        "Entrada"
                        if str(r.get("tipo", "")).lower().startswith("e")
                        else "Salida"
                    ),
                }
            )
        self.todos.sort(key=self._id)
        fechas = [
            datetime.strptime(r["fecha"], "%d/%m/%Y") for r in self.todos if r["fecha"]
        ]
        if fechas:
            asignar_texto(self.desde, min(fechas).strftime("%Y/%m/%d"))
            asignar_texto(self.hasta, max(fechas).strftime("%Y/%m/%d"))
        self.filtrados = list(self.todos)
        self.pagina = 1
        self._dibujar()

    def buscar(self):
        numero = self.numero.get().strip().lower()
        tipo = self.tipo.get().strip().lower()
        texto_desde, texto_hasta = self.desde.get().strip(), self.hasta.get().strip()
        if not self.checados.validar_rango(texto_desde, texto_hasta):
            dialogos.error_guardado(self)
            return
        desde = self._fecha_filtro(texto_desde)
        hasta = self._fecha_filtro(texto_hasta)
        salida = []
        for r in self.todos:
            if (
                numero
                and numero not in str(r["numero"])
                and numero not in str(r["nombre"]).lower()
            ):
                continue
            if tipo in ("entrada", "salida") and str(r["tipo"]).lower() != tipo:
                continue
            fecha = self._fecha_filtro(r["fecha"])
            if desde and (fecha is None or fecha < desde):
                continue
            if hasta and (fecha is None or fecha > hasta):
                continue
            salida.append(r)
        self.filtrados = salida
        self.pagina = 1
        self._dibujar()

    @staticmethod
    def _fecha_filtro(texto):
        for formato in ("%Y/%m/%d", "%d/%m/%Y"):
            try:
                return datetime.strptime(texto, formato).date()
            except Exception:
                continue
        return None

    def _dibujar(self):
        filas = [
            (r["id"], r["numero"], r["nombre"], r["fecha"], r["hora"], r["tipo"])
            for r in self.filtrados
        ]
        if filas:
            self.tabla.set_filas(filas)
        else:
            self.tabla.limpiar("No hay checados con esos filtros")

    def _boton_pagina(self, padre, comando, texto="", imagen=None, activo=False):
        b = ctk.CTkButton(
            padre,
            text=texto,
            image=icono(imagen, 16) if imagen else None,
            width=32,
            height=32,
            corner_radius=4,
            command=comando,
            font=FUENTES["label_bold"],
            fg_color=COLORES["amarillo"] if activo else COLORES["blanco"],
            hover_color=COLORES["amarillo_hover"] if activo else COLORES["fila_hover"],
            text_color=COLORES["chip_texto"] if activo else COLORES["texto"],
            border_width=1,
            border_color=COLORES["borde_input"],
        )
        b.pack(side="left", padx=(3, 0))

    def ir_a(self, pagina):
        self.pagina = pagina
        self._dibujar()

    def pagina_anterior(self):
        self.ir_a(max(1, self.pagina - 1))

    def pagina_siguiente(self):
        self.ir_a(self.pagina + 1)

    def exportar(self):
        encabezados = ["ID", "NÚM. EMPLEADO", "NOMBRE", "FECHA", "HORA", "TIPO"]
        filas = [
            (r["id"], r["numero"], r["nombre"], r["fecha"], r["hora"], r["tipo"])
            for r in self.filtrados
        ]
        return exportar_excel(
            self,
            "Historial de checados",
            encabezados,
            filas,
            "historial_checados.xlsx",
            guardar=self.reportes.guardar_excel,
        )

    def exportar_pdf(self):
        encabezados = ["ID", "NÚM. EMPLEADO", "NOMBRE", "FECHA", "HORA", "TIPO"]
        filas = [
            (r["id"], r["numero"], r["nombre"], r["fecha"], r["hora"], r["tipo"])
            for r in self.filtrados
        ]
        nombre = f"historial_checados_{datetime.now().strftime('%Y-%m-%d')}.pdf"
        return exportar_pdf(
            self, filas, encabezados, nombre, guardar=self.reportes.guardar_pdf
        )
