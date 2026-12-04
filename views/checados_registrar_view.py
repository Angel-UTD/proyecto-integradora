"""Pantalla 06: Registrar checado."""

import customtkinter as ctk
from datetime import datetime

from conexionBD import ErrorBD
from controllers import validaciones as val
from views.components import dialogos
from views.components.campo_validado import CampoValidado
from views.components.helpers import (
    BasePage,
    fecha_es,
    hora_12h,
    _nombre_completo,
    _nombre_checado,
    _recortar,
    _hora_mostrar,
)
from views.components.ui import (
    SelectorTipo,
    boton_con_icono,
    boton_secundario,
    chip_tipo_fijo,
    encabezado_pagina,
    tarjeta,
)
from views.personal_registrar_view import _encabezado_seccion
from views.theme import COLORES, FUENTES


class RegistrarChecado(BasePage):
    """CHECADOS > Registrar: empleado, fecha, hora, tipo y observación."""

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
        self._tick_id = None
        self._consulta = None
        self._consultando = False
        self._guardando = False

        wrap = ctk.CTkFrame(self, fg_color="transparent")
        wrap.pack(fill="both", expand=True)
        encabezado_pagina(
            wrap,
            app,
            "Registrar checado",
            "Registra la entrada o salida de un empleado",
        )

        body = ctk.CTkFrame(wrap, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=32, pady=(20, 28))
        body.grid_columnconfigure(0, weight=1)
        body.grid_columnconfigure(1, weight=0, minsize=340)
        body.grid_rowconfigure(0, weight=1)

        left = tarjeta(body)
        left.grid(row=0, column=0, sticky="new", padx=(0, 24))
        right = tarjeta(body)
        right.grid(row=0, column=1, sticky="new")

        lf = ctk.CTkFrame(left, fg_color="transparent")
        lf.pack(fill="both", expand=True, padx=24, pady=22)

        self.campos = {}
        self.orden = []

        # ── SECCIÓN 1: EMPLEADO ──────────────────────────────────────────
        _encabezado_seccion(
            lf, "Datos del empleado", "Identificación del colaborador que registra"
        ).pack(fill="x", pady=(0, 12))

        fila_emp = ctk.CTkFrame(lf, fg_color="transparent")
        fila_emp.pack(fill="x", pady=(0, 14))
        fila_emp.grid_columnconfigure(0, weight=2, uniform="emp")
        fila_emp.grid_columnconfigure(1, weight=3, uniform="emp")

        self.campos["numero_empleado"] = CampoValidado(
            fila_emp,
            "numero_empleado",
            "Número de empleado",
            formulario=self,
            tipo="icono",
            icono="user",
            placeholder="Ej. 1007 (solo números)",
        )
        self.campos["numero_empleado"].grid(row=0, column=0, sticky="ew", padx=(0, 14))
        self.orden.append(self.campos["numero_empleado"])

        self.campos["nombre"] = CampoValidado(
            fila_emp,
            "nombre",
            "Nombre del empleado",
            formulario=self,
            placeholder="Se completa automáticamente al escribir el número",
            solo_lectura=True,
        )
        self.campos["nombre"].grid(row=0, column=1, sticky="ew")

        # ── SECCIÓN 2: DETALLE DEL REGISTRO ──────────────────────────────
        _encabezado_seccion(
            lf, "Detalle del registro", "Fecha, hora, movimiento y observaciones"
        ).pack(fill="x", pady=(4, 12))

        fila = ctk.CTkFrame(lf, fg_color="transparent")
        fila.pack(fill="x")
        fila.grid_columnconfigure(0, weight=1, uniform="fecha_hora")
        fila.grid_columnconfigure(1, weight=1, uniform="fecha_hora")
        colf = ctk.CTkFrame(fila, fg_color="transparent")
        colh = ctk.CTkFrame(fila, fg_color="transparent")
        colf.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        colh.grid(row=0, column=1, sticky="ew", padx=(8, 0))

        self.campos["fecha"] = CampoValidado(
            colf,
            "fecha",
            "Fecha",
            formulario=self,
            tipo="fecha",
            placeholder="aaaa/mm/dd (Ej. 2026/12/03)",
            ancho=220,
        )
        self.campos["fecha"].pack(fill="x")
        self.orden.append(self.campos["fecha"])

        self.campos["hora"] = CampoValidado(
            colh,
            "hora",
            "Hora",
            formulario=self,
            tipo="icono",
            icono="timer",
            placeholder="Ej. 07:30 a. m.",
            ancho=220,
        )
        self.campos["hora"].pack(fill="x")
        self.orden.append(self.campos["hora"])

        ctk.CTkLabel(
            lf,
            text="Tipo de registro",
            font=FUENTES["label"],
            text_color="#111827",
            anchor="w",
        ).pack(anchor="w", pady=(14, 0))
        self.tipo_var = ctk.StringVar(value="Entrada")
        self.selector = SelectorTipo(lf, variable=self.tipo_var, command=self.set_tipo)
        self.selector.pack(anchor="w", pady=(6, 12))

        self.campos["observacion"] = CampoValidado(
            lf,
            "observacion",
            "Observaciones (opcional)",
            formulario=self,
            tipo="texto_largo",
            placeholder="Ej. Retardo justificado, comisión externa o nota adicional...",
            contador=True,
            alto=72,
        )
        self.campos["observacion"].pack(fill="x", pady=(0, 14))
        self.orden.append(self.campos["observacion"])

        acciones = ctk.CTkFrame(lf, fg_color="transparent")
        acciones.pack(fill="x")
        acciones.grid_columnconfigure(0, weight=0)
        acciones.grid_columnconfigure(1, weight=1)
        acciones.grid_columnconfigure(2, weight=0)
        acciones.grid_columnconfigure(3, weight=0)
        boton_con_icono(
            acciones,
            "Registrar con cámara",
            "user",
            command=self.registrar_camara,
            primario=False,
            width=216,
            height=40,
        ).grid(row=0, column=0, sticky="w")
        boton_secundario(
            acciones, "Cancelar", command=self.limpiar, width=100, height=40
        ).grid(row=0, column=2, sticky="e", padx=(0, 12))
        self.btn_guardar = boton_con_icono(
            acciones,
            "Registrar checado",
            "check",
            command=self.registrar,
            width=189,
            height=40,
        )
        self.btn_guardar.grid(row=0, column=3, sticky="e")

        self.msg = ctk.CTkLabel(
            lf, text="", font=FUENTES["texto"], text_color="#059669"
        )

        self._construir_panel_derecho(right)
        self.set_now()
        self._recalcular_boton()
        self.after(100, self.campos["numero_empleado"].enfocar)
        self.tick()

    # ------------------------------------------------------------------ panel
    def _construir_panel_derecho(self, right):
        rf = ctk.CTkFrame(right, fg_color="transparent")
        rf.pack(fill="both", expand=True, padx=20, pady=20)
        ctk.CTkLabel(
            rf,
            text="Hora actual",
            font=FUENTES["label_bold"],
            text_color="#111827",
        ).pack(anchor="w")
        self.clock_lbl = ctk.CTkLabel(
            rf,
            text="--:--:-- --",
            font=FUENTES["reloj"],
            text_color="#111827",
        )
        self.clock_lbl.pack(anchor="w", pady=(4, 0))
        self.date_lbl = ctk.CTkLabel(
            rf,
            text=fecha_es(),
            font=FUENTES["detalle_label"],
            text_color="#4B5563",
        )
        self.date_lbl.pack(anchor="w", pady=(0, 16))
        ctk.CTkFrame(rf, height=1, fg_color=COLORES["borde_claro"]).pack(
            fill="x", pady=16
        )
        ctk.CTkLabel(
            rf,
            text="Últimos registros",
            font=FUENTES["label_bold"],
            text_color="#111827",
        ).pack(anchor="w")
        self.list_frame = ctk.CTkFrame(rf, fg_color="transparent")
        self.list_frame.pack(fill="x", pady=(6, 0))
        self.list_frame.grid_columnconfigure(0, weight=1)
        self.refresh_list()

    # ---------------------------------------------------------------- helpers
    def set_msg(self, texto, ok=True):
        if not texto:
            self.msg.pack_forget()
            return
        self.msg.configure(
            text=texto, text_color=("#059669" if ok else COLORES["pill_rojo_texto"])
        )
        self.msg.pack(anchor="w", fill="x", pady=(8, 0))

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
            self.registrar()

    def _recalcular_boton(self):
        if not hasattr(self, "btn_guardar"):
            return
        if self._guardando:
            self.btn_guardar.configure(state="disabled")
            return
        valido = all(campo.valido_para_boton() for campo in self.campos.values())
        self.btn_guardar.configure(state="normal" if valido else "disabled")

    def campo_cambiado(self, campo):
        if self._consultando:
            return
        if campo.campo == "numero_empleado":
            if "nombre" in self.campos:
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
        if campo.campo == "numero_empleado" and not self._consultando:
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
        campo = self.campos["numero_empleado"]
        if self._consultando or campo.es_vacio() or not campo.valido_para_boton():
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
            campo.marcar_error_externo(exc.mensaje or str(exc))
        finally:
            self._consultando = False
        self._recalcular_boton()

    def set_tipo(self, tipo):
        self.tipo_var.set(tipo)
        self.selector.set(tipo)
        self._recalcular_boton()

    def set_now(self):
        now = datetime.now()
        self.campos["fecha"].set(now.strftime("%Y/%m/%d"))
        self.campos["hora"].set(hora_12h(now))
        self._recalcular_boton()

    def tick(self):
        now = datetime.now()
        self.clock_lbl.configure(text=hora_12h(now, segundos=True))
        self.date_lbl.configure(text=fecha_es(now))
        self._tick_id = self.after(1000, self.tick)

    def refresh_list(self):
        for w in self.list_frame.winfo_children():
            w.destroy()
        try:
            rows = self.checados.listar(limit=3)
        except Exception:
            rows = []
        if not rows:
            ctk.CTkLabel(
                self.list_frame,
                text="Sin registros aún",
                font=FUENTES["texto"],
                text_color=COLORES["aux"],
            ).grid(row=0, column=0, sticky="w")
            return
        for fila, registro in enumerate(rows):
            item = ctk.CTkFrame(self.list_frame, fg_color="transparent")
            item.grid(row=fila, column=0, sticky="ew", pady=(0, 12))
            item.grid_columnconfigure(0, weight=0)
            item.grid_columnconfigure(1, weight=1)
            item.grid_columnconfigure(2, weight=0)
            tipo = (
                "Entrada"
                if str(registro.get("tipo", "")).lower().startswith("e")
                else "Salida"
            )
            tagbg = (
                COLORES["activo_menu"] if tipo == "Entrada" else COLORES["chip_tipo"]
            )
            chip_tipo_fijo(item, tipo, tagbg).grid(row=0, column=0, sticky="w")
            ctk.CTkLabel(
                item,
                text=_recortar(_nombre_checado(registro, self.empleados.obtener), 18),
                font=FUENTES["texto"],
                text_color="#111827",
                anchor="w",
            ).grid(row=0, column=1, sticky="ew", padx=(12, 16))
            ctk.CTkLabel(
                item,
                text=_hora_mostrar(registro.get("hora")),
                font=FUENTES["texto"],
                text_color="#4B5563",
                anchor="e",
            ).grid(row=0, column=2, sticky="e", padx=(0, 4))

    # ---------------------------------------------------------------- acciones
    def limpiar(self):
        self._cancelar_consulta()
        for campo in self.campos.values():
            campo.limpiar_error()
        self.campos["numero_empleado"].set("")
        self.campos["nombre"].set("")
        self.campos["observacion"].set("")
        self.set_tipo("Entrada")
        self.set_now()
        self.set_msg("")
        self._recalcular_boton()
        self.campos["numero_empleado"].enfocar()

    def _num_actual(self):
        return self.campos["numero_empleado"].get()

    def registrar(self):
        if self._guardando:
            return
        self._cancelar_consulta()
        for campo in self.campos.values():
            campo.normalizar()

        primero = None
        hay_errores = False
        for clave in ("numero_empleado", "fecha", "hora", "observacion"):
            campo = self.campos[clave]
            if not campo.marcar_si_invalido():
                hay_errores = True
                if primero is None:
                    primero = campo

        ok_tipo, mensaje_tipo = val.validar("tipo", self.tipo_var.get())
        if not ok_tipo:
            hay_errores = True
            self.set_msg(mensaje_tipo, ok=False)

        if hay_errores:
            if primero is not None:
                primero.enfocar()
            self._recalcular_boton()
            dialogos.error_guardado(self)
            return

        numero = self._num_actual()
        try:
            persona = self.empleados.obtener(numero)
        except ErrorBD as exc:
            self.campos["numero_empleado"].marcar_error_externo(exc.mensaje or str(exc))
            self.campos["numero_empleado"].enfocar()
            self._recalcular_boton()
            dialogos.error_guardado(self, mensaje=exc.mensaje or str(exc))
            return
        if not persona:
            campo = self.campos["numero_empleado"]
            campo.marcar_error_externo(val.MSG_NO_EXISTE_EMPLEADO)
            campo.enfocar()
            self._recalcular_boton()
            dialogos.error_guardado(self)
            return
        self.campos["nombre"].set(_nombre_completo(persona))

        data = {
            "numero_empleado": numero,
            "nombre": self.val("nombre"),
            "fecha": self.val("fecha"),
            "hora": self.val("hora"),
            "tipo": self.tipo_var.get(),
            "observacion": self.val("observacion"),
        }

        self._guardando = True
        self._recalcular_boton()
        try:
            ok, mensaje, errores = self.checados.guardar_formulario(data)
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
        self.limpiar()
        self.refresh_list()
        dialogos.exito_guardado(self)

    def registrar_camara(self):
        try:
            ok, res = self.camara.reconocer()
            if ok and isinstance(res, dict):
                self.campos["numero_empleado"].set(str(res.get("numero_empleado", "")))
                self.campos["nombre"].set(res.get("nombre", ""))
                self.campos["numero_empleado"].limpiar_error()
                self.set_now()
                self.set_msg("Rostro reconocido: verifica Entrada/Salida y confirma.")
            else:
                texto = str(res or "").strip() or "No se pudo reconocer el rostro."
                self.set_msg(texto, ok=False)
        except Exception:
            self.set_msg(
                "No se pudo iniciar la cámara. Verifica que esté conectada y disponible.",
                ok=False,
            )
        self._recalcular_boton()

    def destroy(self):
        if self._tick_id is not None:
            try:
                self.after_cancel(self._tick_id)
            except Exception:
                pass
        self._cancelar_consulta()
        super().destroy()