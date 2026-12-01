"""Pantalla 04: Actualizar personal."""

import customtkinter as ctk
from datetime import datetime

from views.theme import COLORES, FUENTES
from controllers import validaciones as val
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


class ActualizarPersonal(BasePage):
    """PERSONAL > Actualizar: filtros, TablaDatos y editor en tarjeta."""

    PUESTOS = ["Docente", "Administrativo", "Prefecto", "Intendencia"]
    AREAS = [
        "Matemáticas",
        "Español",
        "Ciencias",
        "Historia",
        "Inglés",
        "Educación Física",
        "General",
    ]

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
            "Actualizar personal",
            "Busca al empleado por su número y modifica sus datos",
        )

        filtros = tarjeta_filtros(wrap)
        filtros.pack(fill="x", padx=32, pady=(24, 24))
        f = ctk.CTkFrame(filtros, fg_color="transparent")
        f.pack(fill="x", padx=20, pady=20)
        f.grid_columnconfigure(0, weight=1)

        etiqueta(f, "Número de empleado").grid(row=0, column=0, sticky="w", pady=(0, 6))
        marco, self.sel_entry = campo_con_icono(
            f, "user", placeholder="Ej. 1001", ancho=260
        )
        marco.grid(row=1, column=0, sticky="ew")
        boton_con_icono(
            f, "Buscar", "search", command=self.cargar, width=130, height=40
        ).grid(row=1, column=1, padx=(16, 0))
        self.sel_entry.bind("<Return>", lambda e: self.cargar())
        # Compatibilidad con código que aún usa ``q`` como cuadro de búsqueda.
        self.q = self.sel_entry

        self.msg = ctk.CTkLabel(
            wrap, text="", anchor="w", font=FUENTES["texto"], text_color="#059669"
        )
        # Los mensajes aparecen solo cuando hay algo que reportar.

        # El formulario es más alto que el cuerpo: se envuelve en scroll.
        # El padding inferior se aplica al contenedor, no pegado al borde.
        self.edit_zone = ctk.CTkScrollableFrame(wrap, fg_color="transparent")
        self.edit_zone.pack(fill="both", expand=True, pady=(0, 32))

        self.tabla = None
        self.personal = []
        self.filtrados = []
        self.actual = None
        self._construir_formulario()

    def _construir_formulario(self):
        """Formulario persistente de 13 campos (mismo diseño que la pantalla 03)."""
        form = tarjeta(self.edit_zone)
        # 9 px a la derecha compensan el ancho reservado por la barra de scroll.
        form.pack(fill="x", padx=(32, 9), pady=(0, 0))
        g = ctk.CTkFrame(form, fg_color="transparent")
        g.pack(fill="x", padx=28, pady=28)
        # Seis columnas para alternar filas de tercios y de mitades.
        for i in range(6):
            g.grid_columnconfigure(i, weight=1, uniform="col")

        self.editor = {}

        def add(
            label,
            key,
            r,
            c,
            placeholder="",
            widget="entry",
            values=None,
            icono_nombre=None,
            colspan=2,
            fecha=False,
        ):
            etiqueta(g, label, obligatorio=True).grid(
                row=r * 2,
                column=c,
                sticky="w",
                padx=(0, 16),
                pady=(0, 6),
                columnspan=colspan,
            )
            if widget == "combo":
                opts = list(values or [])
                w = combo(g, opts)
                w.set(opts[0] if opts else "")
                destino = w
            elif fecha:
                destino = ctk.CTkFrame(g, fg_color="transparent")
                caja, w = campo_fecha(
                    destino, placeholder, ancho=200, formato="%Y/%m/%d"
                )
                caja.pack(fill="x")
            elif icono_nombre:
                destino = ctk.CTkFrame(g, fg_color="transparent")
                caja, w = campo_con_icono(destino, icono_nombre, placeholder, ancho=200)
                caja.pack(fill="x")
            else:
                w = entrada(g, placeholder=placeholder)
                destino = w
            destino.grid(
                row=r * 2 + 1,
                column=c,
                sticky="ew",
                padx=(0, 16),
                pady=(0, 20),
                columnspan=colspan,
            )
            self.editor[key] = w

        add(
            "Número de empleado",
            "numero_empleado",
            0,
            0,
            "Ej. 1007",
            icono_nombre="user",
            colspan=3,
        )
        add(
            "Puesto",
            "puesto",
            0,
            3,
            widget="combo",
            colspan=3,
            values=["Selecciona un puesto"] + self.PUESTOS,
        )
        add("Nombre(s)", "nombre1", 1, 0, "Nombre(s)")
        add("Apellido paterno", "apellido1", 1, 2, "Apellido paterno")
        add("Apellido materno", "apellido2", 1, 4, "Apellido materno")
        add("Codigo Postal", "cp", 2, 0, "Codigo postal")
        add("Calle", "calle", 2, 2, "Calle")
        add("Colonia", "colonia", 2, 4, "Colonia")
        add("Correo electrónico", "correo", 3, 0, "correo@secundaria.edu.mx", colspan=3)
        add("Teléfono", "telefono", 3, 3, "618 000 0000", colspan=3)
        add(
            "Estatus",
            "estatus",
            4,
            0,
            widget="combo",
            values=["Selecciona un estatus", "Matutino", "Vespertino"],
        )
        add("Área", "area", 4, 2, "Área")
        add(
            "Fecha de ingreso",
            "fecha_ingreso",
            4,
            4,
            "aaaa/mm/dd",
            icono_nombre="calendar",
            fecha=True,
        )

        acciones = ctk.CTkFrame(form, fg_color="transparent")
        acciones.pack(fill="x", side="bottom", padx=28, pady=(4, 20))
        btns = ctk.CTkFrame(acciones, fg_color="transparent")
        btns.pack(side="right")
        boton_secundario(btns, "Cancelar", command=self._cerrar_editor, width=120).pack(
            side="left", padx=(0, 12)
        )
        boton_con_icono(
            btns, "Guardar empleado", "check", command=self.guardar, width=190
        ).pack(side="left")

    def set_msg(self, texto, ok=True):
        if not texto:
            self.msg.pack_forget()
            return
        self.msg.configure(
            text=texto, text_color=("#059669" if ok else COLORES["pill_rojo_texto"])
        )
        self.msg.pack(anchor="w", padx=32, pady=(0, 4))

    def cargar_todos(self):
        try:
            self.personal = sorted(self.empleados.listar(), key=lambda p: self._num(p))
        except Exception:
            self.personal = []
        self.filtrados = list(self.personal)
        self._dibujar()

    @staticmethod
    def _num(persona):
        try:
            return int(persona.get("numero_empleado"))
        except Exception:
            return 0

    def _dibujar(self):
        filas = [
            (
                p.get("numero_empleado", ""),
                _limpio(
                    " ".join(
                        str(p.get(k) or "")
                        for k in ("nombre1", "apellido1", "apellido2")
                    )
                ),
                _limpio(p.get("puesto")),
                _limpio(p.get("area")),
                _limpio(p.get("estatus")),
                _limpio(p.get("correo")),
                _limpio(p.get("telefono")),
            )
            for p in self.filtrados
        ]
        if self.tabla is None:
            return
        if filas:
            self.tabla.set_filas(filas)
        else:
            self.tabla.limpiar("No hay empleados con esa búsqueda")

    def buscar(self):
        consulta = self.q.get().strip().lower()
        if not consulta:
            self.filtrados = list(self.personal)
        else:
            self.filtrados = [
                p
                for p in self.personal
                if consulta in str(p.get("numero_empleado", "")).lower()
                or consulta in _nombre_completo(p).lower()
            ]
        self._dibujar()

    def _seleccionar(self, indice, fila=None):
        if not fila:
            return
        self.sel_entry.delete(0, "end")
        self.sel_entry.insert(0, str(fila[0]))

    def cargar(self):
        numero = self.sel_entry.get().strip()
        if not numero:
            self.set_msg("Selecciona o escribe un número de empleado.", ok=False)
            return
        try:
            persona = self.empleados.obtener(numero)
        except Exception:
            persona = None
        if not persona:
            self.set_msg(f"No existe el empleado {numero}.", ok=False)
            return
        self.actual = persona
        self.set_msg(f"Empleado {numero} cargado.")
        self._mostrar_editor(persona)

    def _mostrar_editor(self, persona):
        """Llena el formulario persistente con los datos del empleado."""
        for clave, widget in self.editor.items():
            valor = str(persona.get(clave) or "")
            if clave == "fecha_ingreso":
                asignar_texto(widget, valor)
                continue
            try:
                widget.set(valor)
            except Exception:
                widget.delete(0, "end")
                widget.insert(0, valor)

    def _cerrar_editor(self):
        for clave, widget in self.editor.items():
            if clave == "fecha_ingreso":
                asignar_texto(widget, "")
                continue
            try:
                widget.set("")
            except Exception:
                widget.delete(0, "end")
        self.actual = None
        self.set_msg("")

    def guardar(self):
        if not dialogos.confirmar_modificar(self):
            return
        persona = getattr(self, "actual", None)
        if not persona:
            dialogos.error_guardado(self)
            return
        datos = dict(persona)
        for clave, widget in self.editor.items():
            datos[clave] = widget.get().strip()
        errores = val.errores_longitud_personal(datos)
        if errores:
            dialogos.error_guardado(self, mensaje=" ".join(errores.values()))
            return
        if not self.empleados.validar_actualizacion(datos):
            dialogos.error_guardado(self)
            return
        numero = str(persona.get("numero_empleado", ""))
        try:
            self.empleados.guardar(datos, numero)
        except Exception as exc:
            dialogos.error_guardado(self, mensaje=str(exc))
            return
        self._cerrar_editor()
        self.cargar_todos()
        dialogos.exito_guardado(self)
