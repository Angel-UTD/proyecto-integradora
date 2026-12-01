"""Pantalla 05: Consultar personal."""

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


class ConsultarPersonal(BasePage):
    """PERSONAL > Consultar: búsqueda por número, tabla y tarjeta de detalle."""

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
            "Consultar personal",
            "Busca por número de empleado y consulta sus datos",
        )

        busqueda = tarjeta_filtros(wrap)
        busqueda.pack(fill="x", padx=32, pady=(24, 24))
        bf = ctk.CTkFrame(busqueda, fg_color="transparent")
        bf.pack(fill="x", padx=20, pady=20)
        bf.grid_columnconfigure(0, weight=1)

        etiqueta(bf, "Número de empleado/Nombre").grid(
            row=0, column=0, sticky="w", pady=(0, 6)
        )
        marco, self.numero = campo_con_icono(
            bf, "user", placeholder="Número de empleado o nombre", ancho=260
        )
        marco.grid(row=1, column=0, sticky="ew")
        boton_con_icono(
            bf, "Buscar", "search", command=self.buscar, width=130, height=40
        ).grid(row=1, column=1, padx=(16, 0))
        self.numero.bind("<Return>", lambda e: self.buscar())

        pie = ctk.CTkFrame(wrap, fg_color="transparent")
        pie.pack(fill="x", side="bottom", padx=32, pady=(16, 32))
        boton_excel(pie, command=self.exportar).pack(side="left")
        boton_pdf(pie, command=self.exportar_pdf).pack(side="left", padx=(12, 0))

        cuerpo = ctk.CTkFrame(wrap, fg_color="transparent")
        cuerpo.pack(fill="both", expand=True, padx=32)
        cuerpo.grid_columnconfigure(0, weight=1)
        cuerpo.grid_columnconfigure(1, weight=0, minsize=340)

        self.tabla = TablaDatos(
            cuerpo,
            columnas=["NUM.\nEMPLEADO", "NOMBRE", "PUESTO"],
            anchos=[90, 320, 180],
            on_select=self.mostrar_detalle,
            por_pagina=5,
        )
        self.tabla.grid(row=0, column=0, sticky="nsew", padx=(0, 24))

        self.detalle = ctk.CTkFrame(
            cuerpo,
            fg_color=COLORES["blanco"],
            border_width=1,
            border_color=COLORES["borde_suave"],
            corner_radius=8,
            width=340,
        )
        self.detalle.grid(row=0, column=1, sticky="new")
        self._construir_detalle()

        self.lista_empleados = []
        self.actual = None
        self.cargar_todos()

    def _construir_detalle(self):
        interior = ctk.CTkFrame(self.detalle, fg_color="transparent")
        interior.pack(fill="both", expand=True, padx=16, pady=16)
        self.d_nombre = ctk.CTkLabel(
            interior,
            text="—",
            font=FUENTES["detalle_titulo"],
            text_color=COLORES["texto"],
            wraplength=300,
            justify="center",
            height=26,
        )
        self.d_nombre.pack(anchor="center", pady=(0, 2))
        self.d_nombre.pack_propagate(False)
        self.d_numero = ctk.CTkLabel(
            interior,
            text="Núm. de empleado —",
            font=FUENTES["texto"],
            text_color=COLORES["aux"],
            height=20,
        )
        self.d_numero.pack(anchor="center")
        self.d_numero.pack_propagate(False)
        ctk.CTkFrame(interior, height=1, fg_color=COLORES["borde_suave"]).pack(
            fill="x", pady=8
        )

        self.d_vals = {}
        for texto, clave in (
            ("Puesto", "puesto"),
            ("Area", "area"),
            ("Estatus", "estatus"),
            ("Correo electrónico", "correo"),
            ("Teléfono", "telefono"),
            ("Fecha de ingreso", "fecha_ingreso"),
            ("Dirección", "direccion"),
        ):
            rotulo = etiqueta(interior, texto, secundario=True, height=18)
            rotulo.pack(anchor="w")
            rotulo.pack_propagate(False)
            valor = ctk.CTkLabel(
                interior,
                text="—",
                font=FUENTES["label_bold"],
                text_color=COLORES["texto"],
                anchor="w",
                wraplength=300,
                justify="left",
                height=20,
            )
            valor.pack(anchor="w", pady=(0, 6))
            valor.pack_propagate(False)
            self.d_vals[clave] = valor

        acciones = ctk.CTkFrame(self.detalle, fg_color="transparent")
        acciones.pack(fill="x", padx=16, pady=(0, 16))
        boton_con_icono(
            acciones,
            "Editar datos",
            "pencil",
            command=self.editar,
            height=36,
            border_width=1,
            border_color=COLORES["borde_input"],
        ).pack(fill="x")

    @staticmethod
    def _num(persona):
        try:
            return int(persona.get("numero_empleado"))
        except Exception:
            return 0

    def cargar_todos(self):
        try:
            self.lista_empleados = sorted(self.empleados.listar(), key=self._num)
        except Exception:
            self.lista_empleados = []
        self._dibujar()

    def _dibujar(self, seleccion=None):
        filas = [
            (
                p.get("numero_empleado", ""),
                _limpio(_nombre_completo(p)),
                _limpio(p.get("puesto") or p.get("area")),
            )
            for p in self.lista_empleados
        ]
        if filas:
            self.tabla.set_filas(filas, seleccion=seleccion)
        else:
            self.tabla.limpiar("No hay personal registrado")
            self.actual = None
            self.d_nombre.configure(text="—")
            self.d_numero.configure(text="Núm. de empleado —")

    def buscar(self):
        consulta = self.numero.get().strip()
        if not consulta:
            self.cargar_todos()
            return
        try:
            persona = self.empleados.obtener(consulta)
        except Exception:
            persona = None
        self.lista_empleados = [persona] if persona else []
        self._dibujar(0 if persona else None)
        if not persona:
            self.d_nombre.configure(text="Sin resultados")

    def mostrar_detalle(self, indice, fila=None):
        if indice is None or indice >= len(self.lista_empleados):
            return
        p = self.lista_empleados[indice]
        self.actual = p
        turno = p.get("estatus") or "—"
        self.d_nombre.configure(text=_limpio(_nombre_completo(p)) or "—")
        self.d_numero.configure(text=f"Núm. de empleado {p.get('numero_empleado', '')}")
        self.d_vals["puesto"].configure(text=_limpio(p.get("puesto")) or "—")
        self.d_vals["area"].configure(text=_limpio(p.get("area")) or "—")
        self.d_vals["estatus"].configure(
            text="Inactivo" if str(turno).lower() == "inactivo" else "Activo"
        )
        self.d_vals["correo"].configure(text=_limpio(p.get("correo")) or "—")
        self.d_vals["telefono"].configure(text=_limpio(p.get("telefono")) or "—")
        ingreso = str(p.get("fecha_ingreso") or "").strip()
        # En la BD local el turno vive en "estatus": nunca se muestra como fecha.
        if ingreso.lower() in ("matutino", "vespertino", "nocturno"):
            ingreso = ""
        self.d_vals["fecha_ingreso"].configure(
            text=_fecha_mostrar(ingreso) if ingreso else "—"
        )
        direccion = " ".join(
            filter(
                None,
                (
                    (
                        f"Calle {str(p.get('calle') or '').strip()}".strip() or None
                        if p.get("calle")
                        else None
                    ),
                    (
                        f"Col. {str(p.get('colonia') or '').strip()}".strip() or None
                        if p.get("colonia")
                        else None
                    ),
                    (
                        f"C.P. {str(p.get('cp') or '').strip()}".strip() or None
                        if p.get("cp")
                        else None
                    ),
                ),
            )
        )
        self.d_vals["direccion"].configure(text=direccion or "—")

    def editar(self):
        persona = getattr(self, "actual", None)
        if not persona:
            return
        numero = str(persona.get("numero_empleado", ""))
        self.app.show_page("p_act")
        try:
            vista = self.app.page_area.winfo_children()[0]
            campo = getattr(vista, "sel_entry", None)
            if campo is not None:
                campo.delete(0, "end")
                campo.insert(0, numero)
                vista.cargar()
        except Exception:
            pass

    def _filas_exportacion(self):
        return [tuple(fila) for fila in self.tabla.filas]

    def exportar(self):
        return exportar_excel(
            self,
            "Personal",
            ["ID EMP", "NOMBRE", "PUESTO"],
            self._filas_exportacion(),
            "personal.xlsx",
            guardar=self.reportes.guardar_excel,
        )

    def exportar_pdf(self):
        filas = self._filas_exportacion()
        nombre = f"lista_personal_{datetime.now().strftime('%Y-%m-%d')}.pdf"
        return exportar_pdf(
            self,
            filas,
            ("ID EMP", "NOMBRE", "PUESTO"),
            nombre,
            guardar=self.reportes.guardar_pdf,
        )
