"""Pantalla 06: Registrar checado."""

import customtkinter as ctk
from datetime import datetime

from views.theme import COLORES, FUENTES, f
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
from views.components.calendario import asignar_texto, fecha_de
from views.components import dialogos


def _hora_valida(texto):
    """Acepta 07:02 a. m., 2:03 p. m., 14:00 y 14:00:00 sin depender del idioma."""
    valor = str(texto or "").strip().lower()
    for original, corto in (
        ("a. m.", "am"),
        ("p. m.", "pm"),
        ("a.m.", "am"),
        ("p.m.", "pm"),
    ):
        valor = valor.replace(original, corto)
    valor = " ".join(valor.split())
    meridiano = ""
    if valor.endswith(" am"):
        valor, meridiano = valor[:-3].strip(), "am"
    elif valor.endswith(" pm"):
        valor, meridiano = valor[:-3].strip(), "pm"
    partes = valor.split(":")
    try:
        horas, minutos = int(partes[0]), int(partes[1])
        segundos = int(partes[2]) if len(partes) > 2 else 0
    except (ValueError, IndexError):
        return False
    if len(partes) > 3 or not (0 <= minutos <= 59 and 0 <= segundos <= 59):
        return False
    if meridiano:
        if not 1 <= horas <= 12:
            return False
        if meridiano == "pm" and horas != 12:
            horas += 12
        elif meridiano == "am" and horas == 12:
            horas = 0
    return 0 <= horas <= 23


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


class RegistrarChecado(BasePage):
    OBS_PLACEHOLDER = "Escribe una observación..."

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
        wrap = ctk.CTkFrame(self, fg_color="transparent")
        wrap.pack(fill="both", expand=True)
        encabezado_pagina(
            wrap,
            app,
            "Registrar checado",
            "Registra la entrada o salida de un empleado",
        )

        body = ctk.CTkFrame(wrap, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=32, pady=(24, 32))
        body.grid_columnconfigure(0, weight=1)
        body.grid_columnconfigure(1, weight=0, minsize=340)
        body.grid_rowconfigure(0, weight=1)

        left = tarjeta(body)
        left.grid(row=0, column=0, sticky="new", padx=(0, 24))
        right = tarjeta(body)
        right.grid(row=0, column=1, sticky="new")

        lf = ctk.CTkFrame(left, fg_color="transparent")
        lf.pack(fill="both", expand=True, padx=28, pady=28)

        self.bordes = {}
        self.errores = {}

        def mensaje_error(padre, clave):
            etiqueta_error = ctk.CTkLabel(
                padre,
                text="",
                font=FUENTES["detalle_label"],
                text_color=COLORES["obligatorio"],
                anchor="w",
            )
            etiqueta_error.pack(anchor="w", pady=(0, 8))
            etiqueta_error.pack_forget()
            self.errores[clave] = etiqueta_error

        etiqueta(lf, "Número de empleado", obligatorio=True).pack(anchor="w")
        marco_num, self.emp_num = campo_con_icono(
            lf, "user", placeholder="Ej. 1007", ancho=300
        )
        marco_num.pack(fill="x", pady=(0, 14))
        self.bordes["numero"] = marco_num
        mensaje_error(lf, "numero")
        self.emp_num.bind("<FocusOut>", lambda e: self.autollenar())
        self.emp_num.bind("<KeyRelease>", lambda e: self._limpiar_error("numero"))

        etiqueta(lf, "Nombre del empleado", obligatorio=True).pack(anchor="w")
        self.emp_nom = entrada(lf, placeholder="Se rellena automáticamente")
        self.emp_nom.pack(fill="x", pady=(0, 14))

        fila = ctk.CTkFrame(lf, fg_color="transparent")
        fila.pack(fill="x")
        fila.grid_columnconfigure(0, weight=1, uniform="fecha_hora")
        fila.grid_columnconfigure(1, weight=1, uniform="fecha_hora")
        colf = ctk.CTkFrame(fila, fg_color="transparent")
        colh = ctk.CTkFrame(fila, fg_color="transparent")
        colf.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        colh.grid(row=0, column=1, sticky="ew", padx=(8, 0))
        etiqueta(colf, "Fecha", obligatorio=True).pack(anchor="w")
        marco_f, self.fecha_e = campo_fecha(
            colf,
            placeholder="aaaa/mm/dd",
            ancho=220,
            formato="%Y/%m/%d",
            al_cambiar=lambda: self._limpiar_error("fecha"),
        )
        marco_f.pack(fill="x", pady=(0, 14))
        self.bordes["fecha"] = marco_f
        mensaje_error(colf, "fecha")
        etiqueta(colh, "Hora", obligatorio=True).pack(anchor="w")
        marco_h, self.hora_e = campo_con_icono(
            colh, "timer", placeholder="07:02 a. m.", ancho=220
        )
        marco_h.pack(fill="x", pady=(0, 14))
        self.bordes["hora"] = marco_h
        mensaje_error(colh, "hora")
        self.hora_e.bind("<KeyRelease>", lambda e: self._limpiar_error("hora"))
        for entry, clave in ((self.emp_num, "numero"), (self.hora_e, "hora")):
            interno = getattr(entry, "_entry", None)
            if interno is not None:
                interno.bind("<KeyRelease>", lambda e, k=clave: self._limpiar_error(k))
        self.set_now()

        etiqueta(lf, "Tipo de registro", obligatorio=True).pack(anchor="w")
        self.tipo_var = ctk.StringVar(value="Entrada")
        self.selector = SelectorTipo(lf, variable=self.tipo_var, command=self.set_tipo)
        self.selector.pack(anchor="w", pady=(6, 14))

        etiqueta(lf, "Observaciones (opcional)").pack(anchor="w")
        self.obs = ctk.CTkTextbox(
            lf,
            height=80,
            border_width=1,
            border_color=COLORES["borde_input"],
            fg_color=COLORES["blanco"],
            corner_radius=4,
            font=FUENTES["texto"],
            text_color=COLORES["texto"],
        )
        self.obs.pack(fill="x", pady=(6, 16))
        self.bordes["observacion"] = self.obs
        mensaje_error(lf, "observacion")
        self.obs.bind("<KeyRelease>", lambda e: self._limpiar_error("observacion"))
        self._poner_placeholder_obs()
        self.obs.bind("<FocusIn>", self._obs_focus_in)
        self.obs.bind("<FocusOut>", self._obs_focus_out)
        try:
            self.obs._textbox.configure(insertbackground=COLORES["texto"])
        except Exception:
            pass

        acciones = ctk.CTkFrame(lf, fg_color="transparent")
        acciones.pack(fill="x")
        acciones.grid_columnconfigure(0, weight=0)
        acciones.grid_columnconfigure(1, weight=1)
        acciones.grid_columnconfigure(2, weight=0)
        acciones.grid_columnconfigure(3, weight=0)
        # OpenCV: se conserva el reconocimiento facial en la misma fila.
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
        boton_con_icono(
            acciones,
            "Registrar checado",
            "check",
            command=self.registrar,
            width=189,
            height=40,
        ).grid(row=0, column=3, sticky="e")
        # Los mensajes de OpenCV se muestran debajo solo cuando existen.
        self.msg = ctk.CTkLabel(
            lf, text="", font=FUENTES["texto"], text_color="#059669"
        )

        rf = ctk.CTkFrame(right, fg_color="transparent")
        rf.pack(fill="both", expand=True, padx=20, pady=20)
        ctk.CTkLabel(
            rf,
            text="Hora actual",
            font=FUENTES["label_bold"],
            text_color=COLORES["texto"],
        ).pack(anchor="w")
        self.clock_lbl = ctk.CTkLabel(
            rf,
            text="--:--:-- --",
            font=FUENTES["reloj"],
            text_color=COLORES["texto_fuerte"],
        )
        self.clock_lbl.pack(anchor="w", pady=(4, 0))
        self.date_lbl = ctk.CTkLabel(
            rf,
            text=fecha_es(),
            font=f(13, "regular"),
            text_color=COLORES["texto_secundario"],
        )
        self.date_lbl.pack(anchor="w", pady=(0, 16))
        ctk.CTkFrame(rf, height=1, fg_color=COLORES["borde_claro"]).pack(
            fill="x", pady=16
        )
        ctk.CTkLabel(
            rf,
            text="Últimos registros",
            font=FUENTES["label_bold"],
            text_color=COLORES["texto"],
        ).pack(anchor="w")
        self.list_frame = ctk.CTkFrame(rf, fg_color="transparent")
        self.list_frame.pack(fill="x", pady=(6, 0))
        self.refresh_list()
        self.tick()

    # ------------------------------------------------------------- helpers
    def set_msg(self, texto, ok=True):
        if not texto:
            self.msg.pack_forget()
            return
        self.msg.configure(
            text=texto, text_color=("#059669" if ok else COLORES["pill_rojo_texto"])
        )
        self.msg.pack(anchor="w", fill="x", pady=(8, 0))

    def _poner_placeholder_obs(self):
        self.obs.delete("1.0", "end")
        self.obs.insert("1.0", self.OBS_PLACEHOLDER)
        self.obs.configure(text_color=COLORES["aux"])

    def _obs_focus_in(self, _evento=None):
        if self.obs.get("1.0", "end").strip() == self.OBS_PLACEHOLDER:
            self.obs.delete("1.0", "end")
            self.obs.configure(text_color=COLORES["texto"])

    def _obs_focus_out(self, _evento=None):
        if not self.obs.get("1.0", "end").strip():
            self._poner_placeholder_obs()

    def observable(self):
        texto = self.obs.get("1.0", "end").strip()
        return "" if texto == self.OBS_PLACEHOLDER else texto

    # --- validación visible por campo -------------------------------------
    def _limpiar_error(self, clave):
        mensaje = self.errores.get(clave)
        if mensaje is None:
            return
        mensaje.configure(text="")
        mensaje.pack_forget()
        self.bordes[clave].configure(border_color=COLORES["borde_input"])

    def _limpiar_errores(self):
        for clave in list(self.errores):
            self._limpiar_error(clave)

    def _mostrar_errores(self, errores):
        self._limpiar_errores()
        for clave, texto in errores.items():
            self.errores[clave].configure(text=texto)
            self.errores[clave].pack(anchor="w", pady=(0, 8))
            self.bordes[clave].configure(border_color=COLORES["obligatorio"])

    def _validar_campos(self):
        errores = {}
        numero = self.emp_num.get().strip()
        if not numero:
            errores["numero"] = "Ingresa el número de empleado."
        elif not numero.isdigit():
            errores["numero"] = "Solo números."

        fecha = self.fecha_e.get().strip()
        if not fecha:
            errores["fecha"] = "Selecciona una fecha."
        elif fecha_de(fecha) is None:
            errores["fecha"] = "Fecha no válida."
        elif fecha_de(fecha) > datetime.now().date():
            errores["fecha"] = "No estamos en esa fecha"

        if not _hora_valida(self.hora_e.get().strip()):
            errores["hora"] = "Hora no válida."

        if len(self.observable()) > val.MAX_OBSERVACION:
            errores["observacion"] = f"Máximo {val.MAX_OBSERVACION} caracteres."
        return errores

    # -------------------------------------------------------------- acciones
    def set_tipo(self, tipo):
        self.tipo_var.set(tipo)
        self.selector.set(tipo)

    def set_now(self):
        now = datetime.now()
        asignar_texto(self.fecha_e, now.strftime("%Y/%m/%d"))
        self.hora_e.delete(0, "end")
        self.hora_e.insert(0, hora_12h(now))

    def autollenar(self):
        num = self.emp_num.get().strip()
        if not num:
            return
        p = self.empleados.obtener(num)
        if p:
            nombre = f"{p.get('nombre1', '')} {p.get('apellido1', '')}".strip()
            self.emp_nom.delete(0, "end")
            self.emp_nom.insert(0, nombre)

    def tick(self):
        now = datetime.now()
        self.clock_lbl.configure(text=hora_12h(now, segundos=True))
        self.date_lbl.configure(text=fecha_es(now))
        self._tick_id = self.after(1000, self.tick)

    def refresh_list(self):
        for w in self.list_frame.winfo_children():
            w.destroy()
        rows = self.checados.listar(limit=3)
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
            item.grid_columnconfigure(1, weight=1)
            tipo = (
                "Entrada"
                if str(registro.get("tipo", "")).lower().startswith("e")
                else "Salida"
            )
            tagbg = (
                COLORES["activo_menu"] if tipo == "Entrada" else COLORES["chip_tipo"]
            )
            chip_tipo_fijo(item, tipo, tagbg).grid(row=0, column=0)
            ctk.CTkLabel(
                item,
                text=_recortar(_nombre_checado(registro, self.empleados.obtener)),
                font=FUENTES["texto"],
                text_color=COLORES["texto"],
                anchor="w",
            ).grid(row=0, column=1, sticky="w", padx=(12, 0))
            ctk.CTkLabel(
                item,
                text=_hora_mostrar(registro.get("hora")),
                font=FUENTES["texto"],
                text_color=COLORES["aux"],
                anchor="e",
            ).grid(row=0, column=2, sticky="e")

    def limpiar(self):
        self.emp_num.delete(0, "end")
        self.emp_nom.delete(0, "end")
        self._poner_placeholder_obs()
        self.set_now()
        self._limpiar_errores()
        self.set_msg("")

    def registrar(self):
        errores = self._validar_campos()
        self._mostrar_errores(errores)
        if errores:
            return
        num = self.emp_num.get().strip()
        nombre = self.emp_nom.get().strip() or "(sin nombre)"
        data = {
            "numero_empleado": num,
            "nombre": nombre,
            "fecha": self.fecha_e.get(),
            "hora": self.hora_e.get(),
            "tipo": self.tipo_var.get(),
            "observacion": self.observable(),
        }
        if not self.checados.validar_registro(data):
            dialogos.error_guardado(self)
            return
        try:
            self.checados.registrar(data)
        except Exception as exc:
            dialogos.error_guardado(self, mensaje=str(exc))
            return
        dialogos.exito_guardado(self)
        self.limpiar()
        self.refresh_list()

    def registrar_camara(self):
        try:
            ok, res = self.camara.reconocer()
            if ok and isinstance(res, dict):
                self.emp_num.delete(0, "end")
                self.emp_num.insert(0, str(res.get("numero_empleado", "")))
                self.emp_nom.delete(0, "end")
                self.emp_nom.insert(0, res.get("nombre", ""))
                self.set_now()
                self.set_msg("Rostro reconocido: verifica Entrada/Salida y confirma.")
            else:
                self.set_msg(str(res), ok=False)
        except Exception as e:
            self.set_msg(f"No se pudo usar la cámara/OpenCV: {e}", ok=False)

    def destroy(self):
        if self._tick_id is not None:
            try:
                self.after_cancel(self._tick_id)
            except Exception:
                pass
        super().destroy()
