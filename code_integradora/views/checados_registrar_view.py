"""Pantalla 06: Registrar checado."""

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

        etiqueta(lf, "Número de empleado", obligatorio=True).pack(anchor="w")
        marco_num, self.emp_num = campo_con_icono(
            lf, "user", placeholder="Ej. 1007", ancho=300
        )
        marco_num.pack(fill="x", pady=(0, 14))
        self.emp_num.bind("<FocusOut>", lambda e: self.autollenar())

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
            colf, placeholder="aaaa/mm/dd", ancho=220, formato="%Y/%m/%d"
        )
        marco_f.pack(fill="x", pady=(0, 14))
        etiqueta(colh, "Hora", obligatorio=True).pack(anchor="w")
        marco_h, self.hora_e = campo_con_icono(
            colh, "timer", placeholder="07:02 a. m.", ancho=220
        )
        marco_h.pack(fill="x", pady=(0, 14))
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
        self.set_msg("")

    def registrar(self):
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
        except Exception:
            dialogos.error_guardado(self)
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
