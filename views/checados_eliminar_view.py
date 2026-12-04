"""Pantalla 09: Eliminar checado."""

import customtkinter as ctk

from conexionBD import ErrorBD
from controllers import validaciones as val
from views.components import dialogos
from views.components.campo_validado import CampoValidado
from views.components.helpers import (
    BasePage,
    _fecha_mostrar,
    _hora_am_pm,
    _nombre_completo,
)
from views.components.ui import (
    boton_con_icono,
    boton_secundario,
    campo_con_icono,
    chip,
    encabezado_pagina,
    encabezado_seccion,
    entrada,
    icono,
    tarjeta,
    tarjeta_filtros,
)
from views.theme import COLORES, FUENTES


class EliminarChecado(BasePage):
    """CHECADOS > Eliminar: busca por ID y confirma la baja lógica del checado."""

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
        self.actual = None
        self._eliminando = False
        self.campos = {}
        self._marcos = {}

        wrap = ctk.CTkFrame(self, fg_color="transparent")
        wrap.pack(fill="both", expand=True)
        encabezado_pagina(
            wrap, app, "Eliminar checado", "Busca el checado por su ID para eliminarlo"
        )

        busqueda = tarjeta_filtros(wrap)
        busqueda.pack(fill="x", padx=32, pady=(16, 16))
        bf = ctk.CTkFrame(busqueda, fg_color="transparent")
        bf.pack(fill="x", padx=20, pady=14)
        bf.grid_columnconfigure(0, weight=1)

        self.busqueda = CampoValidado(
            bf,
            "id_checado",
            "ID del checado",
            formulario=self,
            tipo="icono",
            icono="clipboard_check",
            placeholder="Ej. 2051 (solo números)",
            ancho=260,
            al_enter=self.buscar,
        )
        self.busqueda.grid(row=0, column=0, sticky="ew")
        boton_con_icono(
            bf, "Buscar", "search", command=self.buscar, width=130, height=40
        ).grid(row=0, column=1, sticky="s", padx=(16, 0))

        detalle = tarjeta(wrap)
        detalle.pack(fill="x", padx=32, pady=(0, 16))
        d = ctk.CTkFrame(detalle, fg_color="transparent")
        d.pack(fill="x", padx=24, pady=20)
        for i in range(6):
            d.grid_columnconfigure(i, weight=1, uniform="col")

        # ── ENCABEZADO DE SECCIÓN Y ESTADO DINÁMICO ───────────────────────
        encabezado_seccion(
            d,
            "Detalle del checado",
            "Verifica los datos del registro antes de darlo de baja",
        ).grid(row=0, column=0, columnspan=6, sticky="ew", pady=(0, 12))

        fila_estado = ctk.CTkFrame(d, fg_color="transparent")
        fila_estado.grid(row=1, column=0, columnspan=6, sticky="ew", pady=(0, 14))
        self.pill_estado = ctk.CTkFrame(
            fila_estado,
            fg_color="#F3F4F6",
            border_width=1,
            border_color="#E5E7EB",
            corner_radius=6,
        )
        self.pill_estado.pack(side="left")
        self.lbl_pill = ctk.CTkLabel(
            self.pill_estado,
            text="SIN REGISTRO SELECCIONADO",
            font=FUENTES.get("pill", FUENTES["texto"]),
            text_color="#6B7280",
        )
        self.lbl_pill.pack(padx=12, pady=4)
        self.lbl_subestado = ctk.CTkLabel(
            fila_estado,
            text="Busca un ID válido para ver los datos del checado",
            font=FUENTES["texto"],
            text_color="#6B7280",
        )
        self.lbl_subestado.pack(side="left", padx=(12, 0))

        self._solo(
            d, "Número de empleado", "numero", 2, 0, colspan=2, icono_nombre="user"
        )
        self._solo(
            d, "Nombre del empleado", "nombre", 2, 2, colspan=4, sin_margen=True
        )
        self._solo(d, "Fecha", "fecha", 4, 0, colspan=2, icono_nombre="calendar")
        self._solo(d, "Hora", "hora", 4, 2, colspan=2, icono_nombre="timer")
        ctk.CTkLabel(
            d,
            text="Tipo de registro",
            font=FUENTES["label_bold"],
            text_color="#111827",
            anchor="w",
        ).grid(row=4, column=4, columnspan=2, sticky="w", pady=(0, 6))
        self.tipo_box = ctk.CTkFrame(d, fg_color="transparent")
        self.tipo_box.grid(row=5, column=4, columnspan=2, sticky="w", pady=(0, 12))
        self._poner_tipo("—")

        aviso = ctk.CTkFrame(
            wrap,
            fg_color=COLORES["aviso_fondo"],
            corner_radius=6,
            border_width=1,
            border_color=COLORES["aviso_borde"],
        )
        aviso.pack(fill="x", padx=32, pady=(0, 18))
        fila_aviso = ctk.CTkFrame(aviso, fg_color="transparent")
        fila_aviso.pack(fill="x", padx=16, pady=14)
        ctk.CTkLabel(fila_aviso, text="", image=icono("warning_triangle", 24)).pack(
            side="left", padx=(0, 12), anchor="n"
        )
        textos = ctk.CTkFrame(fila_aviso, fg_color="transparent")
        textos.pack(side="left", fill="x", expand=True)
        encabezado_seccion(
            textos,
            "Antes de continuar",
            "Acción reversible en historial",
        ).pack(fill="x", pady=(0, 6))
        ctk.CTkLabel(
            textos,
            text=(
                "El checado se marcará como eliminado y dejará de mostrarse "
                "en los registros vigentes. Podrás consultarlo en el historial."
            ),
            font=FUENTES["aviso_texto"],
            text_color="#4B5563",
            anchor="w",
            justify="left",
            wraplength=850,
        ).pack(anchor="w", pady=(2, 0))

        acciones = ctk.CTkFrame(wrap, fg_color="transparent")
        acciones.pack(fill="x", padx=32, pady=(0, 28))
        self.msg = ctk.CTkLabel(
            acciones, text="", font=FUENTES["texto"], text_color="#059669"
        )
        self.msg.pack(side="left")
        btns = ctk.CTkFrame(acciones, fg_color="transparent")
        btns.pack(side="right")
        boton_secundario(btns, "Cancelar", command=self.limpiar, width=120).pack(
            side="left", padx=(0, 12)
        )
        self.btn_eliminar = boton_con_icono(
            btns, "Eliminar checado", "trash", command=self.eliminar, width=190
        )
        self.btn_eliminar.pack(side="left")

        self._actualizar_estado_visual(encontrado=False)
        self._recalcular_boton()
        self.after(100, self.busqueda.enfocar)

    # ------------------------------------------------------------------ detalle
    def _solo(
        self,
        padre,
        texto,
        clave,
        fila,
        columna,
        colspan=2,
        icono_nombre=None,
        sin_margen=False,
    ):
        padx = (0, 0) if sin_margen else (0, 16)
        ctk.CTkLabel(
            padre,
            text=texto,
            font=FUENTES["label_bold"],
            text_color="#111827",
            anchor="w",
        ).grid(
            row=fila,
            column=columna,
            columnspan=colspan,
            sticky="w",
            padx=padx,
            pady=(0, 6),
        )
        if icono_nombre:
            marco, widget = campo_con_icono(padre, icono_nombre, ancho=200)
        else:
            marco = widget = entrada(padre)
        marco.grid(
            row=fila + 1,
            column=columna,
            columnspan=colspan,
            sticky="ew",
            padx=padx,
            pady=(0, 14),
        )
        widget.configure(state="disabled")
        self.campos[clave] = widget
        self._marcos[clave] = marco

    def _actualizar_estado_visual(self, encontrado):
        if encontrado:
            self.pill_estado.configure(fg_color="#ECFDF5", border_color="#6EE7B7")
            self.lbl_pill.configure(
                text="✓ REGISTRO ENCONTRADO", text_color="#059669"
            )
            self.lbl_subestado.configure(
                text="Verifica los datos antes de confirmar la baja",
                text_color="#065F46",
            )
            fondo_campo = COLORES.get("blanco", "#FFFFFF")
        else:
            self.pill_estado.configure(fg_color="#F3F4F6", border_color="#E5E7EB")
            self.lbl_pill.configure(
                text="SIN REGISTRO SELECCIONADO", text_color="#6B7280"
            )
            self.lbl_subestado.configure(
                text="Busca un ID válido para ver los datos del checado",
                text_color="#6B7280",
            )
            fondo_campo = "#F9FAFB"

        for clave, marco in self._marcos.items():
            widget = self.campos[clave]
            try:
                marco.configure(fg_color=fondo_campo)
                if widget is not marco:
                    widget.configure(fg_color=fondo_campo)
            except Exception:
                pass

    def _poner(self, clave, valor):
        widget = self.campos[clave]
        widget.configure(state="normal")
        widget.delete(0, "end")
        widget.insert(0, "" if valor is None else str(valor))
        widget.configure(state="disabled")

    def _poner_tipo(self, valor):
        for hijo in self.tipo_box.winfo_children():
            hijo.destroy()
        chip(self.tipo_box, str(valor or "—"), COLORES["chip_tipo"]).pack(anchor="w")

    def _limpiar_campos(self):
        for clave in self.campos:
            self._poner(clave, "")
        self._poner_tipo("—")
        self.actual = None
        self._actualizar_estado_visual(encontrado=False)
        self._recalcular_boton()

    # ------------------------------------------------------------------ estado
    def set_msg(self, texto, ok=True):
        if not texto:
            self.msg.configure(text="")
            return
        self.msg.configure(
            text=texto, text_color=("#059669" if ok else COLORES["pill_rojo_texto"])
        )

    def _recalcular_boton(self):
        if not hasattr(self, "btn_eliminar"):
            return
        if self._eliminando or self.actual is None:
            self.btn_eliminar.configure(state="disabled")
        else:
            self.btn_eliminar.configure(state="normal")

    # ---------------------------------------------------------------- búsqueda
    def buscar(self):
        if not self.busqueda.marcar_si_invalido():
            self._limpiar_campos()
            if self.busqueda.es_vacio():
                self.set_msg("Escribe el ID del checado.", ok=False)
            self.busqueda.enfocar()
            return
        cid = self.busqueda.get()
        try:
            registro = self.checados.obtener(int(cid))
        except ErrorBD as exc:
            self.busqueda.marcar_error_externo(str(exc))
            self._limpiar_campos()
            return
        if not registro or str(registro.get("estado") or "").lower() == "eliminado":
            self.busqueda.marcar_error_externo(val.MSG_NO_EXISTE_CHECADO)
            self._limpiar_campos()
            self.set_msg(f"No existe el checado {cid}.", ok=False)
            return
        self.busqueda.limpiar_error()
        self.actual = registro
        self._mostrar(registro)
        self._actualizar_estado_visual(encontrado=True)
        self.set_msg(f"Checado {cid} encontrado.")
        self._recalcular_boton()

    def _mostrar(self, registro):
        numero = registro.get("numero_empleado")
        self._poner("numero", numero)
        try:
            persona = self.empleados.obtener(numero)
        except ErrorBD:
            persona = None
        self._poner(
            "nombre", _nombre_completo(persona) or registro.get("nombre") or "—"
        )
        self._poner("fecha", _fecha_mostrar(registro.get("fecha")))
        self._poner("hora", _hora_am_pm(registro.get("hora")))
        self._poner_tipo(registro.get("tipo"))

    # ----------------------------------------------------------------- eliminar
    def eliminar(self):
        if self._eliminando:
            return
        if self.actual is None:
            self.busqueda.marcar_error_externo(val.MSG_NO_EXISTE_CHECADO)
            self.set_msg("Busca un checado antes de eliminar.", ok=False)
            self.busqueda.enfocar()
            return
        if not dialogos.confirmar_eliminar(self):
            return

        cid = self.actual.get("id")
        self._eliminando = True
        self._recalcular_boton()
        try:
            borrados = self.checados.eliminar(cid)
        except ErrorBD as exc:
            self._eliminando = False
            self._recalcular_boton()
            dialogos.error_guardado(
                self,
                titulo=dialogos.TEXTOS["error_eliminar_titulo"],
                mensaje=str(exc),
            )
            return
        self._eliminando = False

        if not borrados:
            self.busqueda.marcar_error_externo(val.MSG_NO_EXISTE_CHECADO)
            self._limpiar_campos()
            self.set_msg(f"No existe el checado {cid}.", ok=False)
            return

        self.limpiar()
        dialogos.exito_eliminado(self)

    def limpiar(self):
        self.busqueda.set("")
        self.busqueda.limpiar_error()
        self._limpiar_campos()
        self.set_msg("")
        self._recalcular_boton()
        self.busqueda.enfocar()