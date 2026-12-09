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
    encabezado_seccion,
    tarjeta,
    tarjeta_filtros,
)
from views.theme import COLORES, FUENTES


class ActualizarPersonal(BasePage):
    """PERSONAL > Actualizar: busca por número, permite capturar rostro o editar datos."""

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
            "Busca al empleado por su número, captura su rostro o modifica sus datos",
        )

        filtros = tarjeta_filtros(wrap)
        filtros.pack(fill="x", padx=32, pady=(16, 14))
        self.filtros = filtros
        f = ctk.CTkFrame(filtros, fg_color="transparent")
        f.pack(fill="x", padx=20, pady=14)
        f.grid_columnconfigure(0, weight=1)

        self.busqueda = CampoValidado(
            f,
            "numero_empleado",
            "Número de empleado",
            placeholder="Ej. 2",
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

        self.edit_zone = ctk.CTkScrollableFrame(wrap, fg_color="transparent")
        self.edit_zone.pack(fill="both", expand=True, pady=(0, 16))

        self.actual = None
        self._guardando = False
        self._consulta_correo = None
        self.campos = {}
        self.orden = []
        self._construir_formulario()
        self._establecer_campos_editables(False)
        self._recalcular_boton()
        self.after(100, self.busqueda.enfocar)

    # ------------------------------------------------------------------ form
    def _obtener_areas(self):
        if self.empleados is not None and hasattr(self.empleados, "listar_areas"):
            try:
                areas = self.empleados.listar_areas() or []
                if areas:
                    return [str(a) for a in areas]
            except Exception:
                pass
        return ["Académica", "Administración", "Dirección", "Servicios generales"]

    def _construir_formulario(self):
        form = tarjeta(self.edit_zone)
        form.pack(fill="x", padx=(32, 9), pady=(0, 0))
        g = ctk.CTkFrame(form, fg_color="transparent")
        g.pack(fill="x", padx=24, pady=(18, 8))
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
                pady=(0, 12),
                columnspan=colspan,
            )
            self.campos[key] = campo
            self.orden.append(campo)
            return campo

        # ── DATOS PERSONALES ─────────────────────────────────────────────
        encabezado_seccion(
            g, "Datos personales", "Identificación, contacto y domicilio del empleado"
        ).grid(row=0, column=0, columnspan=6, sticky="ew", padx=(0, 16), pady=(0, 10))

        add("Primer nombre", "nombre1", 1, 0, "Primer nombre", colspan=3)
        add(
            "Segundo nombre (opcional)",
            "nombre2",
            1,
            3,
            "Segundo nombre",
            colspan=3,
        )
        add("Apellido paterno", "apellido1", 2, 0, "Apellido paterno", colspan=2)
        add("Apellido materno", "apellido2", 2, 2, "Apellido materno", colspan=2)
        add("Teléfono", "telefono", 2, 4, "618 000 0000", colspan=2)
        add("Código Postal", "cp", 3, 0, "Código postal", colspan=2)
        add("Calle", "calle", 3, 2, "Calle", colspan=2)
        add("Colonia", "colonia", 3, 4, "Colonia", colspan=2)

        # ── DATOS LABORALES ──────────────────────────────────────────────
        encabezado_seccion(
            g, "Datos laborales", "Asignación institucional y cuenta de acceso"
        ).grid(row=4, column=0, columnspan=6, sticky="ew", padx=(0, 16), pady=(4, 10))

        add(
            "Puesto",
            "puesto",
            5,
            0,
            colspan=3,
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
            3,
            "correo@secundaria.edu.mx",
            colspan=3,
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
            values=["Selecciona un área"] + self._obtener_areas(),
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

        acciones = ctk.CTkFrame(form, fg_color="transparent")
        acciones.pack(fill="x", padx=24, pady=(4, 16))

        self.btn_rostro = boton_con_icono(
            acciones,
            "Capturar rostro",
            "user",
            command=self.capturar_rostro,
            primario=False,
            width=200,
            height=40,
        )
        self.btn_rostro.pack(side="left")

        btns = ctk.CTkFrame(acciones, fg_color="transparent")
        btns.pack(side="right")
        self.btn_limpiar = boton_secundario(
            btns, "Cancelar", command=self.limpiar, width=120
        )
        self.btn_limpiar.pack(side="left", padx=(0, 12))
        self.btn_guardar = boton_con_icono(
            btns, "Guardar empleado", "check", command=self.guardar, width=190
        )
        self.btn_guardar.pack(side="left")

    # ------------------------------------------------------------------ estado
    def _es_admin(self):
        if self.actual is None:
            return False
        num = str(self.actual.get("numero_empleado") or "").strip()
        user = str(self.actual.get("usuario") or "").strip().lower()
        return num == "1" or user == "admin"

    def _establecer_campos_editables(self, editable: bool):
        """Bloquea o habilita los campos de edición según haya empleado cargado."""
        estado = "normal" if editable else "disabled"
        for campo in self.campos.values():
            try:
                if hasattr(campo, "set_readonly"):
                    campo.set_readonly(not editable)
            except Exception:
                pass
            for widget in (
                campo,
                getattr(campo, "entrada", None),
                getattr(campo, "_entry", None),
                getattr(campo, "combo", None),
            ):
                if widget is not None and hasattr(widget, "configure"):
                    try:
                        widget.configure(state=estado)
                    except Exception:
                        pass
            for hijo in campo.winfo_children():
                if hasattr(hijo, "configure"):
                    try:
                        hijo.configure(state=estado)
                    except Exception:
                        pass
                for nieto in hijo.winfo_children():
                    if hasattr(nieto, "configure"):
                        try:
                            nieto.configure(state=estado)
                        except Exception:
                            pass

    def _recalcular_boton(self):
        if hasattr(self, "btn_rostro"):
            puede_rostro = (not self._guardando) and (self.actual is not None)
            self.btn_rostro.configure(state="normal" if puede_rostro else "disabled")
        if not hasattr(self, "btn_guardar"):
            return
        if self._guardando or self.actual is None:
            self.btn_guardar.configure(state="disabled")
            return
        if self._es_admin():
            self.btn_guardar.configure(state="normal")
            return
        valido = all(campo.valido_para_boton() for campo in self.campos.values())
        self.btn_guardar.configure(state="normal" if valido else "disabled")

    def set_msg(self, texto, ok=True):
        if not texto:
            self.msg.pack_forget()
            return
        texto_limpio = str(texto).replace("!", "").replace("¡", "").strip()
        self.msg.configure(
            text=texto_limpio,
            text_color=("#059669" if ok else COLORES["pill_rojo_texto"]),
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
                self.set_msg("Escribe el número de empleado para buscar.", ok=False)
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
        self._establecer_campos_editables(True)
        self._mostrar_editor(persona)
        self.set_msg(
            f"Empleado {numero} cargado. Puedes capturar su rostro o editar sus datos."
        )
        self._recalcular_boton()

    def _mostrar_editor(self, persona):
        for clave, campo in self.campos.items():
            valor = str(persona.get(clave) or "")
            if clave == "area" and not valor:
                valor = "Selecciona un área"
            campo.set(valor)
            campo.limpiar_error()
        self._recalcular_boton()

    def limpiar(self, borrar_busqueda=True):
        self._cancelar_consulta()
        for campo in self.campos.values():
            campo.set("")
            campo.limpiar_error()
        if "puesto" in self.campos:
            self.campos["puesto"].set("Selecciona un puesto")
        if "estatus" in self.campos:
            self.campos["estatus"].set("Selecciona un estatus")
        if "area" in self.campos:
            self.campos["area"].set("Selecciona un área")
        self.actual = None
        self._establecer_campos_editables(False)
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
            pass
        self._recalcular_boton()

    # ------------------------------------------------------------------ rostro
    def _resolver_datos_rostro(self):
        """Obtiene número y nombre del empleado cargado para su carpeta en Faces."""
        if self.actual is None:
            return "", ""
        numero = str(self.actual.get("numero_empleado") or "").strip()
        nombre_campo = f"{self.val('nombre1')} {self.val('apellido1')}".strip()
        nombre_actual = (
            f"{self.actual.get('nombre1') or ''} {self.actual.get('apellido1') or ''}"
        ).strip()
        nombre = nombre_campo or nombre_actual or "Empleado"
        return numero, nombre

    def capturar_rostro(self):
        """Captura el rostro del empleado cargado sin exigir guardar el formulario."""
        if self.actual is None:
            self.set_msg(
                "Primero busca y carga un empleado para capturar su rostro.",
                ok=False,
            )
            return
        numero, nombre = self._resolver_datos_rostro()
        if not numero:
            self.set_msg(
                "No se encontró el número de empleado para capturar el rostro.",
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
        finally:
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

        if not self._es_admin():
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

        self._cancelar_consulta()
        self.limpiar()
        dialogos.exito_guardado(self)

    def destroy(self):
        self._cancelar_consulta()
        super().destroy()