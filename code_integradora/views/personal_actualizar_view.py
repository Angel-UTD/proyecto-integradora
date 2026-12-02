"""Pantalla 04: Actualizar personal."""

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
    tarjeta,
    tarjeta_filtros,
)
from views.theme import COLORES, FUENTES


class ActualizarPersonal(BasePage):
    """PERSONAL > Actualizar: busca por número y edita en una tarjeta."""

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
        self.filtros = filtros
        f = ctk.CTkFrame(filtros, fg_color="transparent")
        f.pack(fill="x", padx=20, pady=20)
        f.grid_columnconfigure(0, weight=1)

        self.busqueda = CampoValidado(
            f,
            "numero_empleado",
            "Número de empleado",
            placeholder="Ej. 1001",
            tipo="icono",
            icono="user",
            ancho=260,
            al_enter=self.cargar,
        )
        self.busqueda.grid(row=0, column=0, sticky="ew")
        boton_con_icono(
            f, "Buscar", "search", command=self.cargar, width=130, height=40
        ).grid(row=0, column=1, sticky="s", padx=(16, 0))

        self.msg = ctk.CTkLabel(
            wrap, text="", anchor="w", font=FUENTES["texto"], text_color="#059669"
        )
        # Los mensajes aparecen solo cuando hay algo que reportar.

        # El formulario es más alto que el cuerpo: se envuelve en scroll.
        self.edit_zone = ctk.CTkScrollableFrame(wrap, fg_color="transparent")
        self.edit_zone.pack(fill="both", expand=True, pady=(0, 32))

        self.actual = None
        self._guardando = False
        self._consulta_correo = None
        self.campos = {}
        self.orden = []
        self._construir_formulario()
        self._recalcular_boton()
        self.after(100, self.busqueda.enfocar)

    # ------------------------------------------------------------------ form
    def _construir_formulario(self):
        """Formulario de 13 campos, con el mismo diseño que la pantalla 03."""
        form = tarjeta(self.edit_zone)
        # 9 px a la derecha compensan el ancho reservado por la barra de scroll.
        form.pack(fill="x", padx=(32, 9), pady=(0, 0))
        g = ctk.CTkFrame(form, fg_color="transparent")
        g.pack(fill="x", padx=28, pady=28)
        # Seis columnas para alternar filas de tercios y de mitades.
        for i in range(6):
            g.grid_columnconfigure(i, weight=1, uniform="col")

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
                pady=(0, 18),
                columnspan=colspan,
            )
            self.campos[key] = campo
            self.orden.append(campo)
            return campo

        add(
            "Número de empleado",
            "numero_empleado",
            0,
            0,
            "Ej. 1007",
            colspan=3,
            tipo="icono",
            icono="user",
            solo_lectura=True,
        )
        add(
            "Puesto",
            "puesto",
            0,
            3,
            colspan=3,
            tipo="combo",
            values=["Selecciona un puesto", "Docente", "Administrativo"],
        )
        add("Nombre(s)", "nombre", 1, 0, "Nombre(s)", colspan=2)
        add("Apellido paterno", "apellido1", 1, 2, "Apellido paterno", colspan=2)
        add("Apellido materno", "apellido2", 1, 4, "Apellido materno", colspan=2)
        add("Codigo Postal", "cp", 2, 0, "Codigo postal", colspan=2)
        add("Calle", "calle", 2, 2, "Calle", colspan=2)
        add("Colonia", "colonia", 2, 4, "Colonia", colspan=2)
        add(
            "Correo electrónico",
            "correo",
            3,
            0,
            "correo@secundaria.edu.mx",
            colspan=3,
        )
        add("Teléfono", "telefono", 3, 3, "618 000 0000", colspan=3)
        add(
            "Estatus",
            "estatus",
            4,
            0,
            colspan=2,
            tipo="combo",
            values=["Selecciona un estatus", "Activo", "Inactivo"],
        )
        add("Área", "area", 4, 2, "Área", colspan=2)
        add(
            "Fecha de ingreso",
            "fecha_ingreso",
            4,
            4,
            "aaaa/mm/dd",
            colspan=2,
            tipo="fecha",
            icono="calendar",
        )

        acciones = ctk.CTkFrame(form, fg_color="transparent")
        acciones.pack(fill="x", padx=28, pady=(4, 20))
        btns = ctk.CTkFrame(acciones, fg_color="transparent")
        btns.pack(side="right")
        boton_secundario(btns, "Cancelar", command=self.limpiar, width=120).pack(
            side="left", padx=(0, 12)
        )
        self.btn_guardar = boton_con_icono(
            btns, "Guardar empleado", "check", command=self.guardar, width=190
        )
        self.btn_guardar.pack(side="left")

    # ------------------------------------------------------------------ estado
    def _recalcular_boton(self):
        if not hasattr(self, "btn_guardar"):
            return
        if self._guardando or self.actual is None:
            self.btn_guardar.configure(state="disabled")
            return
        valido = all(campo.valido_para_boton() for campo in self.campos.values())
        self.btn_guardar.configure(state="normal" if valido else "disabled")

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

    def _datos(self):
        datos = {clave: campo.get() for clave, campo in self.campos.items()}
        if self.actual is not None:
            datos["numero_empleado"] = str(self.actual.get("numero_empleado") or "")
        return datos

    def enter_en(self, campo):
        try:
            indice = self.orden.index(campo)
        except ValueError:
            return
        if indice + 1 < len(self.orden):
            self.orden[indice + 1].enfocar()
        else:
            self.guardar()

    # ------------------------------------------------------------------ búsqueda
    def cargar(self):
        if not self.busqueda.marcar_si_invalido():
            self.limpiar(False)
            if self.busqueda.es_vacio():
                self.set_msg("Escribe el número de empleado.", ok=False)
            self.busqueda.enfocar()
            return
        numero = self.busqueda.get()
        try:
            persona = self.empleados.obtener(numero)
        except ErrorBD as exc:
            self.busqueda.marcar_error_externo(str(exc))
            self.limpiar(False)
            return
        if not persona:
            self.busqueda.marcar_error_externo(val.MSG_NO_EXISTE_EMPLEADO)
            self.limpiar(False)
            self.set_msg(f"No existe el empleado {numero}.", ok=False)
            return
        self.busqueda.limpiar_error()
        self.actual = persona
        self._mostrar_editor(persona)
        self.set_msg(f"Empleado {numero} cargado.")
        self._recalcular_boton()

    def _mostrar_editor(self, persona):
        """Llena el formulario persistente con los datos del empleado."""
        for clave, campo in self.campos.items():
            campo.set(str(persona.get(clave) or ""))
        self.campos["numero_empleado"].set(str(persona.get("numero_empleado") or ""))
        self._recalcular_boton()

    def limpiar(self, borrar_busqueda=True):
        """Vacía el editor y desactiva el guardado hasta cargar otro empleado."""
        self._cancelar_consulta()
        for campo in self.campos.values():
            campo.set("")
            campo.limpiar_error()
        self.actual = None
        if borrar_busqueda:
            self.busqueda.set("")
            self.busqueda.limpiar_error()
        self.set_msg("")
        self._recalcular_boton()
        if borrar_busqueda:
            self.busqueda.enfocar()

    # ------------------------------------------------------------------ correo
    def campo_cambiado(self, campo):
        if campo.campo != "correo":
            self._recalcular_boton()
            return
        self._cancelar_consulta()
        if (
            self.actual is not None
            and not campo.es_vacio()
            and campo.valido_para_boton()
        ):
            self._consulta_correo = self.after(300, self._consultar_correo)
        self._recalcular_boton()

    def campo_salio(self, campo):
        if campo.campo != "correo" or self.actual is None:
            return
        self._cancelar_consulta()
        if not campo.es_vacio() and campo.valido_para_boton():
            self._consulta_correo = self.after(10, self._consultar_correo)

    def _cancelar_consulta(self):
        if self._consulta_correo is not None:
            try:
                self.after_cancel(self._consulta_correo)
            except Exception:
                pass
            self._consulta_correo = None

    def _consultar_correo(self):
        self._consulta_correo = None
        if self.actual is None or self._guardando:
            return
        campo = self.campos.get("correo")
        if campo is None or campo.es_vacio() or not campo.valido_para_boton():
            return
        try:
            if self.empleados.correo_registrado(
                campo.get(), excluir_numero=self.actual.get("numero_empleado")
            ):
                campo.marcar_error_externo(val.MSG_CORREO_DUPLICADO)
        except ErrorBD:
            # Si MySQL no responde, el guardado mostrará el error.
            pass
        self._recalcular_boton()

    # ------------------------------------------------------------------ guardar
    def guardar(self):
        if self._guardando:
            return
        if self.actual is None:
            self.busqueda.marcar_error_externo(val.MSG_NO_EXISTE_EMPLEADO)
            self.set_msg("Busca y carga un empleado antes de guardar.", ok=False)
            self.busqueda.enfocar()
            return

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

        if not dialogos.confirmar_modificar(self):
            return

        numero = str(self.actual.get("numero_empleado") or "")
        self._guardando = True
        self._recalcular_boton()
        try:
            ok, mensaje, errores = self.empleados.guardar_formulario(
                self._datos(), editar=True, numero_original=numero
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

        dialogos.exito_guardado(self)
        self.limpiar()
