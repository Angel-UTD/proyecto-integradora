"""Pantalla 03: Registrar personal."""

import customtkinter as ctk

from conexionBD import ErrorBD
from controllers import validaciones as val
from views.components import dialogos
from views.components.campo_validado import CampoValidado
from views.components.helpers import BasePage
from views.components.ui import (
    boton_con_icono,
    boton_secundario,
    encabezado_pagina,
    encabezado_seccion,
    tarjeta,
)
from views.theme import COLORES, FUENTES


class RegistrarPersonal(BasePage):
    """PERSONAL > Registrar: alta completa con área desplegable y número autoincrementable."""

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
        self._guardando = False
        self._consulta_correo = None

        wrap = ctk.CTkFrame(self, fg_color="transparent")
        wrap.pack(fill="both", expand=True)
        encabezado_pagina(
            wrap,
            app,
            "Registrar personal",
            "Registra un nuevo colaborador en el sistema",
        )

        self.scroll_zone = ctk.CTkScrollableFrame(wrap, fg_color="transparent")
        self.scroll_zone.pack(fill="both", expand=True, padx=32, pady=(16, 20))

        card = tarjeta(self.scroll_zone)
        card.pack(fill="x", padx=(0, 8), pady=(0, 8))

        g = ctk.CTkFrame(card, fg_color="transparent")
        g.pack(fill="x", padx=24, pady=(20, 8))
        for i in range(6):
            g.grid_columnconfigure(i, weight=1, uniform="col")

        self.campos = {}
        self.orden = []

        def add(
            label,
            key,
            r,
            c,
            placeholder="",
            colspan=1,
            tipo="texto",
            values=None,
            icono=None,
            solo_lectura=False,
        ):
            campo = CampoValidado(
                g,
                key,
                label,
                formulario=self,
                tipo=tipo,
                valores=values,
                placeholder=placeholder,
                icono=icono,
                solo_lectura=solo_lectura,
            )
            campo.grid(
                row=r,
                column=c,
                sticky="ew",
                padx=(0, 16),
                pady=(0, 12),
                columnspan=colspan,
            )
            self.campos[key] = campo
            if not solo_lectura:
                self.orden.append(campo)
            return campo

        opciones_area = ["Selecciona un área"] + self._obtener_areas()

        # ── DATOS PERSONALES ─────────────────────────────────────────────
        encabezado_seccion(
            g,
            "Datos personales",
            "Información general, contacto y domicilio del colaborador",
        ).grid(row=0, column=0, columnspan=6, sticky="ew", padx=(0, 16), pady=(0, 12))

        add("Primer nombre", "nombre1", 1, 0, "Ej. Ana", colspan=3)
        add("Segundo nombre (opcional)", "nombre2", 1, 3, "Ej. María", colspan=3)

        add("Apellido paterno", "apellido1", 2, 0, "Ej. López", colspan=2)
        add("Apellido materno", "apellido2", 2, 2, "Ej. Hernández", colspan=2)
        add("Teléfono", "telefono", 2, 4, "618 000 0000", colspan=2)

        add("Código Postal", "cp", 3, 0, "34000", colspan=2)
        add("Calle", "calle", 3, 2, "Calle principal", colspan=2)
        add("Colonia", "colonia", 3, 4, "Colonia o fraccionamiento", colspan=2)

        # ── DATOS LABORALES ──────────────────────────────────────────────
        encabezado_seccion(
            g,
            "Datos laborales",
            "Número de empleado autoincrementable, puesto, área y acceso",
        ).grid(row=4, column=0, columnspan=6, sticky="ew", padx=(0, 16), pady=(6, 12))

        # Hasta arriba de Datos laborales: Número de empleado autoincrementable y solo lectura
        add(
            "Número de empleado",
            "numero_empleado",
            5,
            0,
            placeholder="Asignación automática",
            colspan=2,
            tipo="icono",
            icono="user",
            solo_lectura=True,
        )
        add(
            "Puesto",
            "puesto",
            5,
            2,
            colspan=2,
            tipo="combo",
            values=[
                "Selecciona un puesto",
                "Docente",
                "Administrativo",
            ],
        )
        add(
            "Correo electrónico",
            "correo",
            5,
            4,
            "correo@secundaria.edu.mx",
            colspan=2,
        )

        add(
            "Estatus",
            "estatus",
            6,
            0,
            colspan=2,
            tipo="combo",
            values=["Selecciona un estatus", "Activo", "Inactivo"],
        )
        add(
            "Área",
            "area",
            6,
            2,
            colspan=2,
            tipo="combo",
            values=opciones_area,
        )
        add(
            "Fecha de ingreso",
            "fecha_ingreso",
            6,
            4,
            "aaaa/mm/dd",
            colspan=2,
            tipo="fecha",
            icono="calendar",
        )

        acciones = ctk.CTkFrame(card, fg_color="transparent")
        acciones.pack(fill="x", padx=24, pady=(4, 18))

        self.btn_rostro = boton_con_icono(
            acciones,
            "Capturar rostro (opcional)",
            "user",
            command=self.capturar_rostro,
            primario=False,
            width=224,
            height=40,
        )
        self.btn_rostro.pack(side="left", padx=(0, 14))

        self.msg = ctk.CTkLabel(
            acciones,
            text="",
            font=FUENTES["texto"],
            text_color="#059669",
            wraplength=250,
            justify="left",
        )
        self.msg.pack(side="left")

        btns = ctk.CTkFrame(acciones, fg_color="transparent")
        btns.pack(side="right")
        boton_secundario(btns, "Cancelar", command=self.limpiar, width=110).pack(
            side="left", padx=(0, 12)
        )
        self.btn_guardar = boton_con_icono(
            btns, "Guardar empleado", "check", command=self.registrar, width=190
        )
        self.btn_guardar.pack(side="left")

        self._resetear_combos()
        self._asignar_numero_autoincrementable()
        self._recalcular_boton()
        self.after(100, self.campos["nombre1"].enfocar)

    # ---------------------------------------------------------------- helpers
    def _obtener_areas(self):
        if self.empleados is not None and hasattr(self.empleados, "listar_areas"):
            try:
                areas = self.empleados.listar_areas() or []
                if areas:
                    return [str(a) for a in areas]
            except Exception:
                pass
        return ["Académica", "Administración", "Dirección", "Servicios generales"]

    def _resetear_combos(self):
        if "puesto" in self.campos:
            self.campos["puesto"].set("Selecciona un puesto")
        if "estatus" in self.campos:
            self.campos["estatus"].set("Selecciona un estatus")
        if "area" in self.campos:
            self.campos["area"].set("Selecciona un área")

    def _siguiente_numero_autoincrementable(self):
        if self.empleados is not None and hasattr(
            self.empleados, "siguiente_numero_empleado"
        ):
            try:
                valor = str(self.empleados.siguiente_numero_empleado() or "").strip()
                if valor.isdigit():
                    return valor
            except Exception:
                pass
        return "1"

    def _asignar_numero_autoincrementable(self):
        siguiente = self._siguiente_numero_autoincrementable()
        campo = self.campos.get("numero_empleado")
        if campo is not None:
            campo.set(siguiente)
            campo.limpiar_error()

    def set_msg(self, texto, ok=True):
        if not texto:
            self.msg.configure(text="")
            return
        self.msg.configure(
            text=texto, text_color=("#059669" if ok else COLORES["pill_rojo_texto"])
        )

    def val(self, clave):
        campo = self.campos.get(clave)
        return campo.get() if campo is not None else ""

    def _datos(self):
        datos = {clave: campo.get() for clave, campo in self.campos.items()}
        datos["numero_empleado"] = self._siguiente_numero_autoincrementable()
        return datos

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

    # ------------------------------------------------------------------ correo
    def campo_cambiado(self, campo):
        if campo.campo == "correo":
            self._cancelar_consulta()
            if not campo.es_vacio() and campo.valido_para_boton():
                self._consulta_correo = self.after(300, self._consultar_correo)
        self._recalcular_boton()

    def campo_salio(self, campo):
        if campo.campo == "correo":
            self._cancelar_consulta()
            if not campo.es_vacio() and campo.valido_para_boton():
                self._consulta_correo = self.after(10, self._consultar_correo)
        self._recalcular_boton()

    def _cancelar_consulta(self):
        if self._consulta_correo is not None:
            try:
                self.after_cancel(self._consulta_correo)
            except Exception:
                pass
            self._consulta_correo = None

    def _consultar_correo(self):
        self._consulta_correo = None
        if self._guardando or self.empleados is None:
            return
        campo = self.campos.get("correo")
        if campo is None or campo.es_vacio() or not campo.valido_para_boton():
            return
        try:
            if hasattr(
                self.empleados, "correo_registrado"
            ) and self.empleados.correo_registrado(campo.get()):
                campo.marcar_error_externo(val.MSG_CORREO_DUPLICADO)
        except ErrorBD:
            pass
        self._recalcular_boton()

    # ---------------------------------------------------------------- acciones
    def limpiar(self):
        self._cancelar_consulta()
        for campo in self.campos.values():
            campo.set("")
            campo.limpiar_error()
        self._resetear_combos()
        self._asignar_numero_autoincrementable()
        self.set_msg("")
        self._recalcular_boton()
        if "nombre1" in self.campos:
            self.campos["nombre1"].enfocar()

    def capturar_rostro(self):
        self._asignar_numero_autoincrementable()
        numero = self.val("numero_empleado").strip()
        nombre = (
            self.val("nombre1") + " " + self.val("apellido1")
        ).strip() or "Empleado"
        if not numero:
            self.set_msg(
                "No fue posible asignar el número de empleado antes de capturar el rostro.",
                ok=False,
            )
            return
        if self.camara is None or not hasattr(self.camara, "capturar_rostro"):
            self.set_msg(
                "La captura de rostro no está disponible en este equipo. "
                "Por favor revisa la instalación con soporte técnico.",
                ok=False,
            )
            return
        self.set_msg("Abriendo la cámara, por favor espera un momento.", ok=True)
        self.update_idletasks()
        try:
            ok, mensaje = self.camara.capturar_rostro(numero, nombre)
            self.set_msg(mensaje, ok=ok)
        except Exception as exc:
            self.set_msg(
                f"No fue posible abrir la cámara en este momento: {exc}",
                ok=False,
            )

    def registrar(self):
        if self._guardando:
            return
        self._cancelar_consulta()
        self._asignar_numero_autoincrementable()

        for campo in self.campos.values():
            campo.normalizar()

        primero = None
        hay_errores = False
        for campo in self.orden:
            if not campo.marcar_si_invalido():
                hay_errores = True
                if primero is None:
                    primero = campo

        if hay_errores:
            if primero is not None:
                primero.enfocar()
            self._recalcular_boton()
            dialogos.error_guardado(self)
            return

        self._guardando = True
        self._recalcular_boton()
        try:
            datos = self._datos()
            if hasattr(self.empleados, "guardar_formulario"):
                ok, mensaje, errores = self.empleados.guardar_formulario(datos)
            else:
                self.empleados.crear(datos)
                ok, mensaje, errores = True, "", {}
        except ErrorBD as exc:
            ok = False
            mensaje = exc.mensaje or str(exc)
            errores = {}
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

        self.limpiar()
        dialogos.exito_guardado(self)

    def destroy(self):
        self._cancelar_consulta()
        super().destroy()