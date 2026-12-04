"""Pantalla 08: Historial de checados."""

import customtkinter as ctk
from datetime import datetime

from conexionBD import ErrorBD
from controllers import validaciones as val
from views.components.campo_validado import CampoValidado
from views.components.helpers import (
    BasePage,
    _limpio,
    _fecha_mostrar,
    _hora_mostrar,
    exportar_excel,
    exportar_pdf,
)
from views.components.tabla import TablaDatos
from views.components.ui import (
    boton_con_icono,
    boton_excel,
    boton_pdf,
    encabezado_pagina,
    tarjeta_filtros,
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
        self.todos = []
        self.filtrados = []
        self._fecha_min_str = ""
        self._fecha_max_str = ""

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

        self.campos = {}
        self.campos["busqueda"] = CampoValidado(
            f,
            "busqueda",
            "Número de empleado",
            formulario=self,
            tipo="icono",
            icono="user",
            placeholder="Todos",
            ancho=180,
            obligatorio=False,
            al_enter=self.buscar,
        )
        self.campos["busqueda"].grid(row=0, column=0, sticky="ew", padx=(0, 16))

        self.campos["fecha_desde"] = CampoValidado(
            f,
            "fecha_desde",
            "Fecha inicial",
            formulario=self,
            tipo="fecha",
            placeholder="aaaa/mm/dd",
            ancho=180,
            obligatorio=True,
            al_enter=self.buscar,
        )
        self.campos["fecha_desde"].grid(row=0, column=1, sticky="ew", padx=(0, 16))

        self.campos["fecha_hasta"] = CampoValidado(
            f,
            "fecha_hasta",
            "Fecha final",
            formulario=self,
            tipo="fecha",
            placeholder="aaaa/mm/dd",
            ancho=180,
            obligatorio=True,
            al_enter=self.buscar,
        )
        self.campos["fecha_hasta"].grid(row=0, column=2, sticky="ew", padx=(0, 16))

        self.campos["tipo"] = CampoValidado(
            f,
            "tipo",
            "Tipo",
            formulario=self,
            tipo="combo",
            valores=["Todos", "Entrada", "Salida"],
            ancho=180,
        )
        self.campos["tipo"].grid(row=0, column=3, sticky="ew", padx=(0, 16))
        self.campos["tipo"].set("Todos")

        boton_con_icono(
            f, "Buscar", "search", command=self.buscar, width=130, height=40
        ).grid(row=0, column=4, sticky="s")

        cuerpo = ctk.CTkFrame(wrap, fg_color="transparent")
        cuerpo.pack(fill="x", padx=32)
        self.tabla = TablaDatos(
            cuerpo,
            columnas=["ID", "NÚMERO DE EMPLEADO", "NOMBRE", "FECHA", "HORA", "TIPO"],
            anchos=[80, 195, 220, 130, 110, 120],
            columna_pill=5,
            distribucion_uniforme=True,
            por_pagina=10,
            paginas_visibles=3,
            fila_alto=42,
            corner_radius=10,
            texto_accion_vacio="Registrar checado",
            on_accion_vacio=lambda: self.app.show_page("c_reg"),
            icono_accion_vacio="clock_plus",
        )
        self.tabla.pack(fill="x")

        pie = ctk.CTkFrame(wrap, fg_color="transparent")
        pie.pack(fill="x", padx=32, pady=(14, 32))
        boton_excel(pie, command=self.exportar).pack(side="left")
        boton_pdf(pie, command=self.exportar_pdf).pack(side="left", padx=(16, 0))

        self.cargar()
        self.after(100, self.campos["busqueda"].enfocar)

    @staticmethod
    def _id(registro):
        try:
            return int(registro.get("id"))
        except Exception:
            return 0

    def _limpiar_errores(self):
        for campo in self.campos.values():
            campo.limpiar_error()

    def cargar(self):
        try:
            registros = self.checados.listar(limit=10000, include_deleted=True)
        except ErrorBD as exc:
            registros = []
            self.campos["busqueda"].marcar_error_externo(exc.mensaje or str(exc))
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
            self._fecha_min_str = min(fechas).strftime("%Y/%m/%d")
            self._fecha_max_str = max(fechas).strftime("%Y/%m/%d")
            self.campos["fecha_desde"].set(self._fecha_min_str)
            self.campos["fecha_hasta"].set(self._fecha_max_str)
        else:
            self._fecha_min_str = ""
            self._fecha_max_str = ""
        self.filtrados = list(self.todos)
        self._dibujar(seleccion=None)

    def buscar(self):
        for campo in self.campos.values():
            campo.normalizar()
        datos = {
            "busqueda": self.campos["busqueda"].get(),
            "fecha_desde": self.campos["fecha_desde"].get(),
            "fecha_hasta": self.campos["fecha_hasta"].get(),
        }
        ok, _, errores = val.validar_formulario("filtros", datos)
        if errores:
            for clave, texto in errores.items():
                campo = self.campos.get(clave)
                if campo is not None:
                    campo.marcar_error_externo(texto)
            primero = next(
                (self.campos[clave] for clave in errores if clave in self.campos), None
            )
            if primero is not None:
                primero.enfocar()
            return
        self._limpiar_errores()

        numero = str(datos["busqueda"]).strip().lower()
        tipo = self.campos["tipo"].get().strip().lower()
        desde = self._fecha_filtro(datos["fecha_desde"])
        hasta = self._fecha_filtro(datos["fecha_hasta"])

        filtro_activo = bool(
            numero
            or tipo in ("entrada", "salida")
            or (
                self._fecha_min_str
                and str(datos["fecha_desde"]).strip() != self._fecha_min_str
            )
            or (
                self._fecha_max_str
                and str(datos["fecha_hasta"]).strip() != self._fecha_max_str
            )
        )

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
        self._dibujar(seleccion=(0 if (filtro_activo and self.filtrados) else None))

    @staticmethod
    def _fecha_filtro(texto):
        for formato in ("%Y/%m/%d", "%d/%m/%Y"):
            try:
                return datetime.strptime(texto, formato).date()
            except Exception:
                continue
        return None

    def _dibujar(self, seleccion=None):
        filas = [
            (r["id"], r["numero"], r["nombre"], r["fecha"], r["hora"], r["tipo"])
            for r in self.filtrados
        ]
        if filas:
            self.tabla.set_filas(filas, seleccion=seleccion)
        elif not self.todos:
            self.tabla.limpiar("No hay checados registrados", mostrar_boton=True)
        else:
            self.tabla.limpiar("No hay checados con esos filtros", mostrar_boton=False)

    def exportar(self):
        encabezados = ["ID", "NÚMERO DE EMPLEADO", "NOMBRE", "FECHA", "HORA", "TIPO"]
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
        encabezados = ["ID", "NÚMERO DE EMPLEADO", "NOMBRE", "FECHA", "HORA", "TIPO"]
        filas = [
            (r["id"], r["numero"], r["nombre"], r["fecha"], r["hora"], r["tipo"])
            for r in self.filtrados
        ]
        nombre = f"historial_checados_{datetime.now().strftime('%Y-%m-%d')}.pdf"
        return exportar_pdf(
            self, filas, encabezados, nombre, guardar=self.reportes.guardar_pdf
        )