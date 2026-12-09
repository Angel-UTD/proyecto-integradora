"""Pantalla 05: Consultar personal."""

from datetime import datetime
import customtkinter as ctk

from conexionBD import ErrorBD
from views.components.campo_validado import CampoValidado
from views.components.helpers import (
    BasePage,
    _fecha_mostrar,
    _limpio,
    _nombre_completo,
    exportar_excel,
    exportar_pdf,
)
from views.components.tabla import TablaDatos
from views.components.ui import (
    boton_con_icono,
    boton_excel,
    boton_pdf,
    encabezado_pagina,
    etiqueta,
    tarjeta_filtros,
)
from views.theme import COLORES, FUENTES


class ConsultarPersonal(BasePage):
    """PERSONAL > Consultar: búsqueda por número o nombre, tabla y tarjeta de detalle."""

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
            "Busca por número de empleado o nombre y consulta sus datos",
        )

        busqueda = tarjeta_filtros(wrap)
        busqueda.pack(fill="x", padx=32, pady=(24, 24))
        bf = ctk.CTkFrame(busqueda, fg_color="transparent")
        bf.pack(fill="x", padx=20, pady=20)
        bf.grid_columnconfigure(0, weight=1)

        self.busqueda = CampoValidado(
            bf,
            "busqueda",
            "Número de empleado/Nombre",
            formulario=self,
            tipo="icono",
            icono="user",
            placeholder="Número de empleado o nombre",
            ancho=260,
            al_enter=self.buscar,
        )
        self.busqueda.grid(row=0, column=0, sticky="ew")
        boton_con_icono(
            bf, "Buscar", "search", command=self.buscar, width=130, height=40
        ).grid(row=0, column=1, sticky="s", padx=(16, 0))
        boton_con_icono(
            bf, "Mostrar todos", "refresh", command=self.limpiar_filtro, width=140, height=40
        ).grid(row=0, column=2, sticky="s", padx=(10, 0))

        self.cuerpo = ctk.CTkFrame(wrap, fg_color="transparent")
        self.cuerpo.pack(fill="x", padx=32)
        self.cuerpo.grid_columnconfigure(0, weight=1)
        self.cuerpo.grid_columnconfigure(1, weight=0, minsize=340)

        self.col_izq = ctk.CTkFrame(self.cuerpo, fg_color="transparent")
        self.col_izq.grid(row=0, column=0, sticky="new", padx=(0, 24))
        self.col_izq.grid_columnconfigure(0, weight=1)
        self.col_izq.grid_rowconfigure(0, weight=0)

        self.tabla = TablaDatos(
            self.col_izq,
            columnas=["NÚMERO DE EMPLEADO", "NOMBRE", "PUESTO"],
            anchos=[250, 320, 220],
            distribucion_uniforme=True,
            on_select=self.mostrar_detalle,
            por_pagina=10,
            fila_alto=42,
            texto_accion_vacio="Registrar personal",
            on_accion_vacio=lambda: self.app.show_page("p_reg"),
            icono_accion_vacio="user_plus",
        )
        self.tabla.grid(row=0, column=0, sticky="new")

        pie = ctk.CTkFrame(self.col_izq, fg_color="transparent")
        pie.grid(row=1, column=0, sticky="ew", pady=(14, 0))
        boton_excel(pie, command=self.exportar).pack(side="left")
        boton_pdf(pie, command=self.exportar_pdf).pack(side="left", padx=(16, 0))

        self.detalle = ctk.CTkFrame(
            self.cuerpo,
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
        self.after(100, self.busqueda.enfocar)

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

    def _alternar_detalle(self, visible):
        if visible:
            self.cuerpo.grid_columnconfigure(1, weight=0, minsize=340)
            self.col_izq.grid_configure(padx=(0, 24))
            self.detalle.grid(row=0, column=1, sticky="new")
        else:
            self.detalle.grid_remove()
            self.cuerpo.grid_columnconfigure(1, weight=0, minsize=0)
            self.col_izq.grid_configure(padx=(0, 0))

    def _obtener_filtrados(self, consulta=""):
        texto = str(consulta or "").strip().lower()
        try:
            todos = self.empleados.listar()
        except TypeError:
            todos = self.empleados.listar("")
        if not texto:
            return sorted(list(todos or []), key=self._num)

        filtrados = []
        for p in todos or []:
            num_emp = str(p.get("numero_empleado") or "").strip()

            if texto.isdigit():
                if num_emp.isdigit() and int(num_emp) == int(texto):
                    filtrados.append(p)
                continue

            campos_texto = (
                num_emp,
                _nombre_completo(p),
                p.get("nombre1", ""),
                p.get("nombre2", ""),
                p.get("apellido1", ""),
                p.get("apellido2", ""),
                p.get("puesto", ""),
                p.get("tipo", ""),
                p.get("area", ""),
                p.get("correo", ""),
            )
            if any(texto in str(v or "").lower() for v in campos_texto):
                filtrados.append(p)
        return sorted(filtrados, key=self._num)

        filtrados = []
        for p in todos or []:
            num_emp = str(p.get("numero_empleado") or "").strip()
            if texto.isdigit():
                coincide_numero = num_emp.isdigit() and int(num_emp) == int(texto)
            else:
                coincide_numero = texto in num_emp.lower()

            campos_texto = (
                _nombre_completo(p),
                p.get("nombre1", ""),
                p.get("nombre2", ""),
                p.get("apellido1", ""),
                p.get("apellido2", ""),
                p.get("puesto", ""),
                p.get("tipo", ""),
                p.get("area", ""),
                p.get("correo", ""),
            )
            coincide_texto = any(texto in str(v or "").lower() for v in campos_texto)

            if coincide_numero or coincide_texto:
                filtrados.append(p)
        return sorted(filtrados, key=self._num)

    def cargar_todos(self):
        try:
            self.lista_empleados = self._obtener_filtrados("")
        except ErrorBD as exc:
            self.lista_empleados = []
            self.busqueda.marcar_error_externo(str(exc))
        self._dibujar()
    def on_show(self):
        self.cargar_todos()

    def limpiar_filtro(self):
        self.busqueda.set("")
        self.busqueda.limpiar_error()
        self.cargar_todos()
        self.busqueda.enfocar()

    def _limpiar_detalle(self, texto="—"):
        self.actual = None
        self.d_nombre.configure(text=texto)
        self.d_numero.configure(text="Núm. de empleado —")
        for valor in self.d_vals.values():
            valor.configure(text="—")

    def _buscar_indice_actual(self):
        if not self.actual:
            return 0 if self.lista_empleados else None
        num_buscado = str(self.actual.get("numero_empleado") or "").strip()
        for i, persona in enumerate(self.lista_empleados):
            if str(persona.get("numero_empleado") or "").strip() == num_buscado:
                return i
        return 0 if self.lista_empleados else None

    def _dibujar(self, seleccion=None):
        filas = [
            (
                p.get("numero_empleado", ""),
                _limpio(_nombre_completo(p)),
                _limpio(p.get("puesto") or p.get("tipo") or p.get("area")),
            )
            for p in self.lista_empleados
        ]
        if filas:
            self._alternar_detalle(True)
            idx = self._buscar_indice_actual() if seleccion is None else seleccion
            if idx is not None and (idx < 0 or idx >= len(filas)):
                idx = 0
            self.tabla.set_filas(filas, seleccion=idx)
            if idx is not None:
                self.mostrar_detalle(idx, filas[idx])
        else:
            self._alternar_detalle(False)
            self.tabla.limpiar("No hay personal registrado", mostrar_boton=True)
            self._limpiar_detalle()

    def buscar(self):
        if not self.busqueda.marcar_si_invalido():
            self.busqueda.enfocar()
            return
        consulta = self.busqueda.get()
        if not consulta:
            self.cargar_todos()
            return
        try:
            self.lista_empleados = self._obtener_filtrados(consulta)
        except ErrorBD as exc:
            self.busqueda.marcar_error_externo(str(exc))
            return
        self._dibujar()
        if not self.lista_empleados:
            self.tabla.limpiar("Sin resultados para esa búsqueda", mostrar_boton=False)
            self._limpiar_detalle("Sin resultados")

    def mostrar_detalle(self, indice, fila=None):
        if indice is None or indice < 0 or indice >= len(self.lista_empleados):
            return
        p = self.lista_empleados[indice]
        self.actual = p
        estatus = str(p.get("estatus") or "").strip()
        puesto = p.get("puesto") or p.get("tipo")
        cp = p.get("cp") or p.get("CP")
        self.d_nombre.configure(text=_limpio(_nombre_completo(p)) or "—")
        self.d_numero.configure(text=f"Núm. de empleado {p.get('numero_empleado', '')}")
        self.d_vals["puesto"].configure(text=_limpio(puesto) or "—")
        self.d_vals["area"].configure(text=_limpio(p.get("area")) or "—")
        self.d_vals["estatus"].configure(
            text="Inactivo" if estatus.lower() == "inactivo" else (estatus.capitalize() or "Activo")
        )
        self.d_vals["correo"].configure(text=_limpio(p.get("correo")) or "—")
        self.d_vals["telefono"].configure(text=_limpio(p.get("telefono")) or "—")
        ingreso = str(p.get("fecha_ingreso") or "").strip()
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
                        f"C.P. {str(cp).strip()}".strip() or None
                        if cp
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
        numero = str(persona.get("numero_empleado", "")).strip()
        if not numero:
            return

        self.app.show_page("p_act")

        def _cargar_en_actualizar():
            candidatos = []
            page_area = getattr(self.app, "page_area", None)
            if page_area is not None:
                try:
                    candidatos.extend(reversed(page_area.winfo_children()))
                except Exception:
                    pass
            for attr in ("pages", "vistas", "views", "_pages"):
                mapa = getattr(self.app, attr, None)
                if isinstance(mapa, dict):
                    candidatos.extend(mapa.values())

            for vista in candidatos:
                if vista is None or vista is self:
                    continue
                es_actualizar = (
                    vista.__class__.__name__ == "ActualizarPersonal"
                    or hasattr(vista, "busqueda")
                )
                if not es_actualizar:
                    continue
                campo = getattr(vista, "busqueda", None)
                if campo is not None and hasattr(campo, "set"):
                    campo.set(numero)
                for metodo in ("cargar", "buscar_empleado", "buscar"):
                    fn = getattr(vista, metodo, None)
                    if callable(fn):
                        fn()
                        return

        self.after(50, _cargar_en_actualizar)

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