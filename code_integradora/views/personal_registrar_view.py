"""Pantalla 03: Registrar personal."""

import customtkinter as ctk
from datetime import datetime

from views.theme import COLORES, FUENTES, f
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
        # Seis columnas: una fila de tercios ocupa 2 columnas y una de mitades, 3.
        for i in range(6):
            g.grid_columnconfigure(i, weight=1, uniform="col")

        self.vars = {}

        def add(
            label,
            key,
            r,
            c,
            placeholder="",
            colspan=1,
            widget="entry",
            values=None,
            icono_nombre=None,
            fecha=False,
        ):
            etiqueta(g, label, obligatorio=True).grid(
                row=r * 2,
                column=c,
                sticky="w",
                padx=(0, 16),
                columnspan=colspan,
                pady=(0, 6),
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
            self.vars[key] = w

        add(
            "Número de empleado",
            "numero_empleado",
            0,
            0,
            "Ej. 1007",
            colspan=3,
            icono_nombre="user",
        )
        add(
            "Puesto",
            "puesto",
            0,
            3,
            widget="combo",
            colspan=3,
            values=[
                "Selecciona un puesto",
                "Docente",
                "Administrativo",
                "Prefecto",
                "Intendencia",
            ],
        )
        add("Nombre(s)", "nombre1", 1, 0, "Nombre(s)", colspan=2)
        add("Apellido paterno", "apellido1", 1, 2, "Apellido paterno", colspan=2)
        add("Apellido materno", "apellido2", 1, 4, "Apellido materno", colspan=2)
        add("Codigo Postal", "cp", 2, 0, "Codigo postal", colspan=2)
        add("Calle", "calle", 2, 2, "Calle", colspan=2)
        add("Colonia", "colonia", 2, 4, "Colonia", colspan=2)
        add("Correo electrónico", "correo", 3, 0, "correo@secundaria.edu.mx", colspan=3)
        add("Teléfono", "telefono", 3, 3, "618 000 0000", colspan=3)
        add(
            "Estatus",
            "estatus",
            4,
            0,
            widget="combo",
            colspan=2,
            values=["Selecciona un estatus", "Matutino", "Vespertino"],
        )
        add("Área", "area", 4, 2, "Área", colspan=2)
        add(
            "Fecha de ingreso",
            "fecha_ingreso",
            4,
            4,
            "aaaa/mm/dd",
            colspan=2,
            icono_nombre="calendar",
            fecha=True,
        )

        acciones = ctk.CTkFrame(form, fg_color="transparent")
        self.acciones = acciones
        acciones.pack(fill="x", padx=28, pady=(4, 28))
        # OpenCV: se conserva el acceso a la cámara, movido a la misma fila.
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
        boton_con_icono(
            btns, "Guardar empleado", "check", command=self.guardar, width=190
        ).pack(side="left")

        # El mensaje solo aparece cuando hay algo que reportar (OpenCV).
        self.msg = ctk.CTkLabel(
            form,
            text="",
            font=FUENTES["texto"],
            text_color="#059669",
            height=18,
            anchor="e",
        )
        self.msg.pack_propagate(False)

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

    def val(self, k):
        w = self.vars[k]
        return w.get() if hasattr(w, "get") else ""

    def limpiar(self):
        for k, w in self.vars.items():
            if k == "fecha_ingreso":
                asignar_texto(w, "")
                continue
            try:
                w.delete(0, "end")
            except Exception:
                try:
                    w.set("")
                except Exception:
                    pass
        self.set_msg("")

    def guardar(self):
        data = {k: self.val(k) for k in self.vars}
        if not self.empleados.validar_registro(data):
            dialogos.error_guardado(self)
            return
        try:
            self.empleados.guardar(data)
        except Exception:
            dialogos.error_guardado(self)
            return
        self.set_msg("")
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
