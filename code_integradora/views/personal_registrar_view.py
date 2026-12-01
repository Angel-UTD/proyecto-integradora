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
from views.components.calendario import asignar_texto, fecha_de
from views.components import dialogos


from controllers import validaciones as val


def _solo_letras(valor):
    texto = str(valor or "").strip()
    return bool(texto) and all(c.isalpha() or c.isspace() for c in texto)


def _correo_valido(valor):
    texto = str(valor or "").strip()
    return bool(texto) and "@" in texto and "." in texto.rsplit("@", 1)[-1]


def _telefono_valido(valor):
    texto = str(valor or "").strip()
    if not texto or not all(c.isdigit() or c.isspace() for c in texto):
        return False
    return len("".join(c for c in texto if c.isdigit())) == val.LONGITUD_TELEFONO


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
        self.bordes = {}
        self.errores = {}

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
            fila = r * 3  # etiqueta, campo y mensaje de error
            etiqueta(g, label, obligatorio=True).grid(
                row=fila,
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
                borde = w
            elif fecha:
                destino = ctk.CTkFrame(g, fg_color="transparent")
                caja, w = campo_fecha(
                    destino,
                    placeholder,
                    ancho=200,
                    formato="%Y/%m/%d",
                    al_cambiar=lambda k=key: self._limpiar_error(k),
                )
                caja.pack(fill="x")
                borde = caja
            elif icono_nombre:
                destino = ctk.CTkFrame(g, fg_color="transparent")
                caja, w = campo_con_icono(destino, icono_nombre, placeholder, ancho=200)
                caja.pack(fill="x")
                borde = caja
            else:
                w = entrada(g, placeholder=placeholder)
                destino = w
                borde = w
            destino.grid(
                row=fila + 1,
                column=c,
                sticky="ew",
                padx=(0, 16),
                pady=(0, 20),
                columnspan=colspan,
            )
            mensaje = ctk.CTkLabel(
                g,
                text="",
                font=FUENTES["detalle_label"],
                text_color=COLORES["obligatorio"],
                anchor="w",
            )
            mensaje.grid(
                row=fila + 2,
                column=c,
                sticky="w",
                padx=(0, 16),
                columnspan=colspan,
            )
            mensaje.grid_remove()
            self.vars[key] = w
            self.bordes[key] = borde
            self.errores[key] = mensaje

            def aviso(_evento=None, k=key):
                self._limpiar_error(k)

            if isinstance(w, ctk.CTkEntry):
                w.bind("<KeyRelease>", aviso)
                interno = getattr(w, "_entry", None)
                if interno is not None:
                    interno.bind("<KeyRelease>", aviso)
            elif hasattr(w, "_variable"):
                w._variable.trace_add(
                    "write", lambda *_e, k=key: self._limpiar_error(k)
                )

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

    # --- validación visible por campo -------------------------------------
    def _limpiar_error(self, clave):
        mensaje = self.errores.get(clave)
        if mensaje is None:
            return
        mensaje.configure(text="")
        mensaje.grid_remove()
        self.bordes[clave].configure(border_color=COLORES["borde_input"])

    def _limpiar_errores(self):
        for clave in list(self.errores):
            self._limpiar_error(clave)

    def _mostrar_errores(self, errores):
        self._limpiar_errores()
        for clave, texto in errores.items():
            self.errores[clave].configure(text=texto)
            self.errores[clave].grid()
            self.bordes[clave].configure(border_color=COLORES["obligatorio"])

    def _validar_campos(self):
        v = {clave: str(self.val(clave)).strip() for clave in self.vars}
        errores = {}
        if not v["numero_empleado"].isdigit():
            errores["numero_empleado"] = "Solo números."
        if not v["puesto"] or v["puesto"].lower().startswith("selecciona"):
            errores["puesto"] = "Selecciona un puesto."
        for clave in ("nombre1", "apellido1"):
            if not _solo_letras(v[clave]):
                errores[clave] = "Solo letras y espacios; no puede estar vacío."
            elif len(v[clave]) > val.MAX_NOMBRE:
                errores[clave] = f"Máximo {val.MAX_NOMBRE} caracteres."
        if v["apellido2"] and not _solo_letras(v["apellido2"]):
            errores["apellido2"] = "Solo letras y espacios."
        elif len(v["apellido2"]) > val.MAX_APELLIDO:
            errores["apellido2"] = f"Máximo {val.MAX_APELLIDO} caracteres."
        if not v["cp"].isdigit() or len(v["cp"]) != val.LONGITUD_CP:
            errores["cp"] = f"Solo números ({val.LONGITUD_CP} dígitos)."
        if not v["calle"]:
            errores["calle"] = "No puede estar vacío."
        elif len(v["calle"]) > val.MAX_CALLE:
            errores["calle"] = f"Máximo {val.MAX_CALLE} caracteres."
        if not v["colonia"]:
            errores["colonia"] = "No puede estar vacío."
        elif len(v["colonia"]) > val.MAX_COLONIA:
            errores["colonia"] = f"Máximo {val.MAX_COLONIA} caracteres."
        if not _correo_valido(v["correo"]):
            errores["correo"] = "Correo electrónico no válido."
        elif len(v["correo"]) > val.MAX_CORREO:
            errores["correo"] = f"Máximo {val.MAX_CORREO} caracteres."
        if not _telefono_valido(v["telefono"]):
            errores["telefono"] = (
                f"El teléfono debe tener {val.LONGITUD_TELEFONO} dígitos."
            )
        if v["estatus"] not in ("Matutino", "Vespertino"):
            errores["estatus"] = "Selecciona un estatus."
        if not v["area"]:
            errores["area"] = "No puede estar vacío."
        elif len(v["area"]) > val.MAX_AREA:
            errores["area"] = f"Máximo {val.MAX_AREA} caracteres."
        fecha = v["fecha_ingreso"]
        if not fecha:
            errores["fecha_ingreso"] = "Selecciona una fecha."
        elif fecha_de(fecha) is None:
            errores["fecha_ingreso"] = "Fecha no válida."
        elif fecha_de(fecha) > datetime.now().date():
            errores["fecha_ingreso"] = "No estamos en esa fecha"
        return errores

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
        self._limpiar_errores()
        self.set_msg("")

    def guardar(self):
        errores = self._validar_campos()
        self._mostrar_errores(errores)
        if errores:
            return
        data = {k: self.val(k) for k in self.vars}
        if not self.empleados.validar_registro(data):
            dialogos.error_guardado(self)
            return
        try:
            self.empleados.guardar(data)
        except Exception as exc:
            dialogos.error_guardado(self, mensaje=str(exc))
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
