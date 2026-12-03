"""Pantalla 03: Registrar personal."""

import customtkinter as ctk

from controllers import validaciones as val
from views.components import dialogos
from views.components.campo_validado import CampoValidado
from views.components.helpers import BasePage
from views.components.ui import (
    boton_con_icono,
    boton_secundario,
    encabezado_pagina,
    tarjeta,
)
from views.theme import COLORES, FUENTES


def _encabezado_seccion(master, titulo, subtitulo):
    fila = ctk.CTkFrame(master, fg_color="transparent")
    pill = ctk.CTkFrame(
        fila,
        fg_color=COLORES.get("fondo", "#F8F9FA"),
        border_width=1,
        border_color=COLORES.get("borde", "#E5E7EB"),
        corner_radius=6,
    )
    pill.pack(side="left")
    ctk.CTkLabel(
        pill,
        text=titulo.upper(),
        font=FUENTES.get("pill", FUENTES["texto"]),
        text_color="#111827",
    ).pack(padx=12, pady=4)
    ctk.CTkLabel(
        fila,
        text=subtitulo,
        font=FUENTES["texto"],
        text_color="#4B5563",
    ).pack(side="left", padx=(12, 0))
    return fila


class RegistrarPersonal(BasePage):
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
            wrap, app, "Registrar personal", "Agrega a un nuevo empleado al sistema"
        )

        form = tarjeta(wrap)
        form.pack(fill="x", padx=32, pady=(24, 32))
        g = ctk.CTkFrame(form, fg_color="transparent")
        g.pack(fill="x", padx=28, pady=28)
        for i in range(6):
            g.grid_columnconfigure(i, weight=1, uniform="col")

        self.campos = {}
        self.orden = []
        self._guardando = False
        self._consultas = {}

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

        # ── DATOS PERSONALES ─────────────────────────────────────────────
        _encabezado_seccion(
            g, "Datos personales", "Identificación, contacto y domicilio del empleado"
        ).grid(row=0, column=0, columnspan=6, sticky="ew", padx=(0, 16), pady=(0, 16))

        add("Primer nombre", "nombre1", 1, 0, "Ej. María (solo letras)", colspan=3)
        add(
            "Segundo nombre (opcional)",
            "nombre2",
            1,
            3,
            "Ej. Fernanda (opcional)",
            colspan=3,
        )
        add("Apellido paterno", "apellido1", 2, 0, "Ej. Hernández", colspan=2)
        add("Apellido materno", "apellido2", 2, 2, "Ej. López", colspan=2)
        add("Teléfono", "telefono", 2, 4, "Ej. 618 123 4567 (10 dígitos)", colspan=2)
        add("Código Postal", "cp", 3, 0, "Ej. 34000 (5 dígitos)", colspan=2)
        add("Calle", "calle", 3, 2, "Ej. Av. 20 de Noviembre #120", colspan=2)
        add("Colonia", "colonia", 3, 4, "Ej. Zona Centro", colspan=2)

        # ── DATOS LABORALES ──────────────────────────────────────────────
        _encabezado_seccion(
            g, "Datos laborales", "Asignación institucional y cuenta de acceso"
        ).grid(row=4, column=0, columnspan=6, sticky="ew", padx=(0, 16), pady=(8, 16))

        add(
            "Número de empleado",
            "numero_empleado",
            5,
            0,
            "Ej. 1007 (solo números)",
            colspan=3,
            tipo="icono",
            icono="user",
        )
        add(
            "Puesto",
            "puesto",
            5,
            3,
            colspan=3,
            tipo="combo",
            values=["Selecciona un puesto", "Docente", "Administrativo"],
        )
        add(
            "Correo electrónico",
            "correo",
            6,
            0,
            "Ej. usuario@secundaria.edu.mx",
            colspan=3,
        )
        add(
            "Estatus",
            "estatus",
            6,
            3,
            colspan=3,
            tipo="combo",
            values=["Selecciona un estatus", "Activo", "Inactivo"],
        )
        add("Área", "area", 7, 0, "Ej. Ciencias / Control Escolar", colspan=3)
        add(
            "Fecha de ingreso",
            "fecha_ingreso",
            7,
            3,
            "aaaa/mm/dd (Ej. 2026/08/15)",
            colspan=3,
            tipo="fecha",
            icono="calendar",
        )

        acciones = ctk.CTkFrame(form, fg_color="transparent")
        self.acciones = acciones
        acciones.pack(fill="x", padx=28, pady=(4, 28))
        boton_con_icono(
            acciones,
            "Capturar rostro (opcional)",
            "user",
            command=self.capturar_rostro,
            primario=False,
            width=224,
            height=40,
        ).pack(side="left")
        btns = ctk.CTkFrame(acciones, fg_color="transparent")
        btns.pack(side="right")
        boton_secundario(btns, "Cancelar", command=self.limpiar, width=120).pack(
            side="left", padx=(0, 12)
        )
        self.btn_guardar = boton_con_icono(
            btns, "Guardar empleado", "check", command=self.guardar, width=190
        )
        self.btn_guardar.pack(side="left")

        self.msg = ctk.CTkLabel(
            form,
            text="",
            font=FUENTES["texto"],
            text_color="#059669",
            height=18,
            anchor="e",
        )
        self.msg.pack_propagate(False)
        self._recalcular_boton()
        self.after(100, self._enfocar_primero)

    # ------------------------------------------------------------------ estado
    def _recalcular_boton(self):
        if not hasattr(self, "btn_guardar"):
            return
        if self._guardando:
            self.btn_guardar.configure(state="disabled")
            return
        valido = all(campo.valido_para_boton() for campo in self.campos.values())
        self.btn_guardar.configure(state="normal" if valido else "disabled")

    def _enfocar_primero(self):
        if self.orden:
            self.orden[0].enfocar()

    def campo_cambiado(self, campo):
        clave = campo.campo
        if clave in ("numero_empleado", "correo"):
            anterior = self._consultas.pop(clave, None)
            if anterior is not None:
                try:
                    self.after_cancel(anterior)
                except Exception:
                    pass
            if not campo.es_vacio() and campo.valido_para_boton():
                self._consultas[clave] = self.after(
                    300, lambda k=clave: self._consultar_duplicado(k)
                )
        self._recalcular_boton()

    def campo_salio(self, campo):
        clave = campo.campo
        if clave not in ("numero_empleado", "correo"):
            return
        anterior = self._consultas.pop(clave, None)
        if anterior is not None:
            try:
                self.after_cancel(anterior)
            except Exception:
                pass
        if not campo.es_vacio() and campo.valido_para_boton():
            self._consultas[clave] = self.after(
                10, lambda k=clave: self._consultar_duplicado(k)
            )

    def _consultar_duplicado(self, clave):
        self._consultas.pop(clave, None)
        campo = self.campos.get(clave)
        if campo is None or self._guardando:
            return
        if campo.es_vacio() or not campo.valido_para_boton():
            return
        try:
            if clave == "numero_empleado":
                if self.empleados.existe_numero(campo.get()):
                    campo.marcar_error_externo(val.MSG_YA_EXISTE_NUMERO)
            else:
                if self.empleados.correo_registrado(campo.get()):
                    campo.marcar_error_externo(val.MSG_CORREO_DUPLICADO)
        except Exception:
            pass
        self._recalcular_boton()

    def enter_en(self, campo):
        try:
            indice = self.orden.index(campo)
        except ValueError:
            return
        if indice + 1 < len(self.orden):
            self.orden[indice + 1].enfocar()
        else:
            self.guardar()

    def val(self, clave):
        campo = self.campos.get(clave)
        return campo.get() if campo is not None else ""

    def _datos(self):
        return {clave: campo.get() for clave, campo in self.campos.items()}

    # ------------------------------------------------------------------ acciones
    def set_msg(self, texto, ok=True):
        if not texto:
            self.msg.pack_forget()
            self.acciones.pack_configure(pady=(4, 28))
            return
        self.acciones.pack_configure(pady=(4, 0))
        self.msg.configure(
            text=texto, text_color=("#059669" if ok else COLORES["pill_rojo_texto"])
        )
        self.msg.pack(fill="x", padx=28, pady=(0, 8))

    def limpiar(self):
        for clave in self._consultas:
            try:
                self.after_cancel(self._consultas[clave])
            except Exception:
                pass
        self._consultas = {}
        for campo in self.campos.values():
            campo.set("")
            campo.limpiar_error()
        self.set_msg("")
        self._recalcular_boton()
        self._enfocar_primero()

    def guardar(self):
        if self._guardando:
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

        self._guardando = True
        self._recalcular_boton()
        try:
            ok, mensaje, errores = self.empleados.guardar_formulario(self._datos())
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
        for clave in list(self._consultas):
            try:
                self.after_cancel(self._consultas.pop(clave))
            except Exception:
                pass

        self.limpiar()
        dialogos.exito_guardado(self)

    def capturar_rostro(self):
        num = self.val("numero_empleado").strip()
        nombre = (
            self.val("nombre1") + " " + self.val("apellido1")
        ).strip() or "Empleado"
        if not num:
            self.set_msg(
                "Ingresa o guarda el número de empleado antes de capturar el rostro.",
                ok=False,
            )
            return
        try:
            ok, msg = self.camara.capturar_rostro(num, nombre)
            self.set_msg(msg, ok=ok)
        except Exception as e:
            self.set_msg(f"No se pudo abrir cámara/OpenCV: {e}", ok=False)