"""Pantalla 07: Modificar checado."""

import customtkinter as ctk

from conexionBD import ErrorBD
from controllers import validaciones as val
from views.components import dialogos
from views.components.campo_validado import CampoValidado
from views.components.helpers import BasePage, _nombre_completo
from views.components.ui import (
    SelectorTipo,
    boton_con_icono,
    boton_secundario,
    encabezado_pagina,
    encabezado_seccion,
    tarjeta,
    tarjeta_filtros,
)
from views.theme import COLORES, FUENTES


class ModificarChecado(BasePage):
    """CHECADOS > Actualizar: busca por ID y corrige fecha/hora/tipo."""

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
        self._consulta = None
        self._consultando = False
        self._guardando = False
        self.actual = None
        self.campos = {}
        self.orden = []

        wrap = ctk.CTkFrame(self, fg_color="transparent")
        wrap.pack(fill="both", expand=True)
        encabezado_pagina(
            wrap,
            app,
            "Modificar checado",
            "Busca el checado por su ID y corrige la información",
        )

        filtros = tarjeta_filtros(wrap)
        filtros.pack(fill="x", padx=32, pady=(16, 16))
        self.filtros = filtros
        bf = ctk.CTkFrame(filtros, fg_color="transparent")
        bf.pack(fill="x", padx=20, pady=14)
        bf.grid_columnconfigure(0, weight=1)

        self.busqueda = CampoValidado(
            bf,
            "id_checado",
            "ID del checado",
            formulario=self,
            tipo="icono",
            icono="clipboard_check",
            placeholder="Ej. 2051",
            ancho=260,
            al_enter=self.buscar,
        )
        self.busqueda.grid(row=0, column=0, sticky="ew")
        boton_con_icono(
            bf, "Buscar", "search", command=self.buscar, width=130, height=40
        ).grid(row=0, column=1, sticky="s", padx=(16, 0))

        self.msg = ctk.CTkLabel(
            wrap, text="", anchor="w", font=FUENTES["texto"], text_color="#059669"
        )

        self.form = tarjeta(wrap)
        self.form.pack(fill="x", padx=32, pady=(0, 28))
        g = ctk.CTkFrame(self.form, fg_color="transparent")
        g.pack(fill="x", padx=24, pady=(20, 12))
        for i in range(6):
            g.grid_columnconfigure(i, weight=1, uniform="col")

        # ── SECCIÓN 1: EMPLEADO ──────────────────────────────────────────
        encabezado_seccion(
            g, "Datos del empleado", "Colaborador asociado al registro seleccionado"
        ).grid(row=0, column=0, columnspan=6, sticky="ew", pady=(0, 12))

        self.campos["numero_empleado"] = CampoValidado(
            g,
            "numero_empleado",
            "Número de empleado",
            formulario=self,
            tipo="icono",
            icono="user",
            placeholder="Ej. 1007",
        )
        self.campos["numero_empleado"].grid(
            row=1, column=0, columnspan=2, sticky="ew", padx=(0, 16), pady=(0, 16)
        )
        self.orden.append(self.campos["numero_empleado"])

        self.campos["nombre"] = CampoValidado(
            g,
            "nombre",
            "Nombre del empleado",
            formulario=self,
            placeholder="Se rellena automáticamente",
            solo_lectura=True,
        )
        self.campos["nombre"].grid(
            row=1, column=2, columnspan=4, sticky="ew", pady=(0, 16)
        )

        # ── SECCIÓN 2: DETALLE DEL REGISTRO ──────────────────────────────
        encabezado_seccion(
            g, "Detalle del registro", "Fecha, hora y tipo de movimiento"
        ).grid(row=2, column=0, columnspan=6, sticky="ew", pady=(4, 12))

        self.campos["fecha"] = CampoValidado(
            g,
            "fecha",
            "Fecha",
            formulario=self,
            tipo="fecha",
            placeholder="aaaa/mm/dd",
        )
        self.campos["fecha"].grid(
            row=3, column=0, columnspan=2, sticky="ew", padx=(0, 16), pady=(0, 14)
        )
        self.orden.append(self.campos["fecha"])

        self.campos["hora"] = CampoValidado(
            g,
            "hora",
            "Hora",
            formulario=self,
            tipo="icono",
            icono="timer",
            placeholder="07:02 a. m.",
        )
        self.campos["hora"].grid(
            row=3, column=2, columnspan=2, sticky="ew", padx=(0, 16), pady=(0, 14)
        )
        self.orden.append(self.campos["hora"])

        tipo_box = ctk.CTkFrame(g, fg_color="transparent")
        tipo_box.grid(row=3, column=4, columnspan=2, sticky="ew", pady=(0, 14))
        ctk.CTkLabel(
            tipo_box,
            text="Tipo de registro",
            font=FUENTES["label"],
            text_color=COLORES["texto"],
            anchor="w",
        ).pack(anchor="w", pady=(0, 6))
        self.tipo_var = ctk.StringVar(value="Entrada")
        self.selector = SelectorTipo(
            tipo_box, variable=self.tipo_var, command=self.set_tipo
        )
        self.selector.pack(anchor="w")

        acciones = ctk.CTkFrame(self.form, fg_color="transparent")
        acciones.pack(fill="x", padx=24, pady=(4, 20))
        btns = ctk.CTkFrame(acciones, fg_color="transparent")
        btns.pack(side="right")
        boton_secundario(btns, "Cancelar", command=self.limpiar, width=120).pack(
            side="left", padx=(0, 12)
        )
        self.btn_guardar = boton_con_icono(
            btns, "Guardar cambios", "check", command=self.guardar, width=190
        )
        self.btn_guardar.pack(side="left")

        self._recalcular_boton()
        self.after(100, self.busqueda.enfocar)

    # ---------------------------------------------------------------- helpers
    def set_msg(self, texto, ok=True):
        if not texto:
            self.msg.pack_forget()
            return
        self.msg.configure(
            text=texto, text_color=("#059669" if ok else COLORES["pill_rojo_texto"])
        )
        self.msg.pack(anchor="w", padx=32, pady=(0, 4), after=self.filtros)

    def val(self, clave):
        campo = self.campos.get(clave)
        return campo.get() if campo is not None else ""

    def enter_en(self, campo):
        try:
            indice = self.orden.index(campo)
        except ValueError:
            return
        if indice + 1 < len(self.orden):
            self.orden[indice + 1].enfocar()
        else:
            self.guardar()

    def _recalcular_boton(self):
        if not hasattr(self, "btn_guardar"):
            return
        if self._guardando or self.actual is None:
            self.btn_guardar.configure(state="disabled")
            return
        valido = all(campo.valido_para_boton() for campo in self.campos.values())
        self.btn_guardar.configure(state="normal" if valido else "disabled")

    def campo_cambiado(self, campo):
        if self._consultando:
            return
        if campo.campo == "numero_empleado" and self.actual is not None:
            self.campos["nombre"].set("")
            self._cancelar_consulta()
            if (
                not campo.es_vacio()
                and not campo._externo
                and campo.valido_para_boton()
            ):
                self._consulta = self.after(300, self._consultar_empleado)
        self._recalcular_boton()

    def campo_salio(self, campo):
        if (
            campo.campo == "numero_empleado"
            and self.actual is not None
            and not self._consultando
        ):
            self._cancelar_consulta()
            if not campo.es_vacio() and campo.valido_para_boton():
                self._consultar_empleado()
        self._recalcular_boton()

    def _cancelar_consulta(self):
        if self._consulta is not None:
            try:
                self.after_cancel(self._consulta)
            except Exception:
                pass
            self._consulta = None

    def _consultar_empleado(self):
        self._consulta = None
        campo = self.campos.get("numero_empleado")
        if (
            self._consultando
            or campo is None
            or campo.es_vacio()
            or not campo.valido_para_boton()
        ):
            return
        self._consultando = True
        try:
            persona = self.empleados.obtener(campo.get())
            if persona:
                if campo._externo:
                    campo.marcar_error_externo("")
                self.campos["nombre"].set(_nombre_completo(persona))
            else:
                self.campos["nombre"].set("")
                campo.marcar_error_externo(val.MSG_NO_EXISTE_EMPLEADO)
        except ErrorBD as exc:
            self.campos["nombre"].set("")
            campo.marcar_error_externo(str(exc))
        finally:
            self._consultando = False
        self._recalcular_boton()

    def set_tipo(self, tipo):
        self.tipo_var.set(tipo)
        self.selector.set(tipo)
        self._recalcular_boton()

    # ---------------------------------------------------------------- búsqueda
    def buscar(self):
        self._cancelar_consulta()
        if not self.busqueda.marcar_si_invalido():
            self.limpiar(False)
            if self.busqueda.es_vacio():
                self.set_msg("Escribe el ID del checado.", ok=False)
            self.busqueda.enfocar()
            return
        cid = self.busqueda.get()
        try:
            registro = self.checados.obtener(int(cid))
        except ErrorBD as exc:
            self.busqueda.marcar_error_externo(str(exc))
            self.limpiar(False)
            return
        except (TypeError, ValueError):
            registro = None
        if not registro:
            self.busqueda.marcar_error_externo(val.MSG_NO_EXISTE_CHECADO)
            self.limpiar(False)
            self.set_msg(f"No existe el checado {cid}.", ok=False)
            return
        self.busqueda.limpiar_error()
        self.actual = registro
        self._mostrar_editor(registro)
        self.set_msg(f"Checado {cid} cargado.")
        self._recalcular_boton()

    def _mostrar_editor(self, registro):
        self.campos["numero_empleado"].set(str(registro.get("numero_empleado") or ""))
        self.campos["fecha"].set(str(registro.get("fecha") or ""))
        self.campos["hora"].set(val.normalizar_hora(registro.get("hora") or ""))
        self.set_tipo(registro.get("tipo", "Entrada"))
        numero = str(registro.get("numero_empleado") or "")
        nombre = registro.get("nombre") or ""
        try:
            persona = self.empleados.obtener(numero)
            nombre = _nombre_completo(persona) or nombre
        except ErrorBD:
            pass
        self.campos["nombre"].set(nombre)
        self._recalcular_boton()

    def limpiar(self, borrar_busqueda=True):
        self._cancelar_consulta()
        for campo in self.campos.values():
            campo.set("")
            campo.limpiar_error()
        self.actual = None
        if borrar_busqueda:
            self.busqueda.set("")
            self.busqueda.limpiar_error()
        self.set_tipo("Entrada")
        self.set_msg("")
        self._recalcular_boton()
        if borrar_busqueda:
            self.busqueda.enfocar()

    # ---------------------------------------------------------------- guardar
    def guardar(self):
        if self._guardando:
            return
        if self.actual is None:
            self.busqueda.marcar_error_externo(val.MSG_NO_EXISTE_CHECADO)
            self.set_msg("Busca y carga un checado antes de guardar.", ok=False)
            self.busqueda.enfocar()
            return
        self._cancelar_consulta()
        for campo in self.campos.values():
            campo.normalizar()

        primero = None
        hay_errores = False
        for clave in ("numero_empleado", "fecha", "hora"):
            campo = self.campos[clave]
            if not campo.marcar_si_invalido():
                hay_errores = True
                if primero is None:
                    primero = campo

        ok_tipo, mensaje_tipo = val.validar("tipo", self.tipo_var.get())
        if not ok_tipo:
            hay_errores = True
            self.set_msg(mensaje_tipo, ok=False)

        numero = self.val("numero_empleado")
        if not hay_errores:
            try:
                persona = self.empleados.obtener(numero)
            except ErrorBD as exc:
                self.campos["numero_empleado"].marcar_error_externo(str(exc))
                self._recalcular_boton()
                dialogos.error_guardado(self, mensaje=str(exc))
                return
            if not persona:
                campo = self.campos["numero_empleado"]
                campo.marcar_error_externo(val.MSG_NO_EXISTE_EMPLEADO)
                hay_errores = True
                if primero is None:
                    primero = campo
            else:
                self.campos["nombre"].set(_nombre_completo(persona))

        if hay_errores:
            if primero is not None:
                primero.enfocar()
            self._recalcular_boton()
            dialogos.error_guardado(self)
            return

        if not dialogos.confirmar_modificar(self):
            return

        cid_actual = self.actual.get("id")
        data = {
            "numero_empleado": numero,
            "fecha": self.val("fecha"),
            "hora": self.val("hora"),
            "tipo": self.tipo_var.get(),
            "observacion": self.actual.get("observacion", ""),
        }

        self._guardando = True
        self._recalcular_boton()
        try:
            ok, mensaje, errores = self.checados.guardar_formulario(
                data, editar=True, cid=cid_actual
            )
        finally:
            self._guardando = False

        if not ok:
            for clave, texto in errores.items():
                campo = self.campos.get(clave)
                if campo is not None:
                    campo.marcar_error_externo(texto)
            primero = next((self.campos[k] for k in errores if k in self.campos), None)
            if primero is not None:
                primero.enfocar()
            self._recalcular_boton()
            dialogos.error_guardado(self, mensaje=mensaje or None)
            return

        self._cancelar_consulta()
        self.actual = self.checados.obtener(cid_actual) or self.actual
        self._mostrar_editor(self.actual)
        self.set_msg(f"Checado {cid_actual} actualizado.")
        self._recalcular_boton()
        dialogos.exito_guardado(self)

    def destroy(self):
        self._cancelar_consulta()
        super().destroy()