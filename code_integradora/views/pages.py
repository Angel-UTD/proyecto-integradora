import customtkinter as ctk
import os
import threading
import tkinter.font as tkfont
from datetime import datetime
import locale
from tkinter import filedialog
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from fpdf import FPDF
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
from views.components import dialogos
from models import data_store

try:
    locale.setlocale(locale.LC_TIME, "es_ES.UTF-8")
except Exception:
    try:
        locale.setlocale(locale.LC_TIME, "Spanish_Spain.1252")
    except Exception:
        pass


def _limpio(txt):
    """Normaliza espacios y mayúscula inicial para mostrar en tablas."""
    texto = " ".join(str(txt or "").split())
    return texto[:1].upper() + texto[1:] if texto else ""


def fecha_es(dt=None):
    dt = dt or datetime.now()
    dias = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
    meses = [
        "enero",
        "febrero",
        "marzo",
        "abril",
        "mayo",
        "junio",
        "julio",
        "agosto",
        "septiembre",
        "octubre",
        "noviembre",
        "diciembre",
    ]
    return f"{dias[dt.weekday()]}, {dt.day} de {meses[dt.month-1]} de {dt.year}"


def hora_12h(dt=None, segundos=False):
    """Hora de 12 h con sufijo; el reloj del panel incluye segundos."""
    dt = dt or datetime.now()
    su = "a. m." if dt.hour < 12 else "p. m."
    formato = "%I:%M:%S" if segundos else "%I:%M"
    return f"{dt.strftime(formato)} {su}"


class BasePage(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=COLORES["fondo"])
        self.app = app


class MenuPrincipal(BasePage):
    def __init__(self, master, app):
        super().__init__(master, app)
        barra_superior(self, app)

        center = ctk.CTkFrame(self, fg_color=COLORES["fondo"])
        center.pack(expand=True, fill="both")
        bloque = ctk.CTkFrame(center, fg_color="transparent")
        bloque.pack(expand=True)

        ctk.CTkLabel(
            bloque,
            text="Bienvenido",
            font=FUENTES["bienvenido"],
            text_color=COLORES["texto"],
        ).pack()
        ctk.CTkLabel(
            bloque,
            text="Selecciona el módulo con el que deseas trabajar",
            font=FUENTES["subtitulo_grande"],
            text_color=COLORES["texto_secundario"],
        ).pack(pady=(8, 0))

        mosaico = ctk.CTkFrame(bloque, fg_color="transparent")
        mosaico.pack(pady=(40, 0))

        self._tarjeta_modulo(
            mosaico,
            0,
            "user",
            "Personal",
            "Da de alta empleados, consulta sus datos y actualízalos cuando sea necesario.",
            (
                ("Registrar", "chip_registrar", "p_reg"),
                ("Actualizar", "chip_actualizar", "p_act"),
                ("Consultar", "chip_consultar", "p_con"),
            ),
            "Entrar a Personal",
            "p_reg",
            app,
        )

        self._tarjeta_modulo(
            mosaico,
            1,
            "clipboard_check",
            "Checados",
            "Registra entradas y salidas, corrige registros, consulta el historial o elimina un checado.",
            (
                ("Registrar", "chip_registrar", "c_reg"),
                ("Actualizar", "chip_actualizar", "c_act"),
                ("Consultar", "chip_consultar", "c_hist"),
                ("Eliminar", "chip_eliminar", "c_del"),
            ),
            "Entrar a Checados",
            "c_reg",
            app,
        )

    def _tarjeta_modulo(
        self,
        padre,
        columna,
        icono_nombre,
        titulo,
        descripcion,
        chips,
        texto_boton,
        clave,
        app,
    ):
        card = tarjeta(padre, width=440, height=336)
        card.pack(side="left", padx=0 if columna == 0 else (32, 0))
        card.pack_propagate(False)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=32, pady=32)

        circulo_icono(inner, icono_nombre).pack(anchor="w")
        ctk.CTkLabel(
            inner,
            text=titulo,
            font=FUENTES["titulo_tarjeta"],
            text_color=COLORES["texto"],
        ).pack(anchor="w", pady=(18, 0))
        ctk.CTkLabel(
            inner,
            text=descripcion,
            font=FUENTES["texto"],
            text_color=COLORES["texto_secundario"],
            wraplength=376,
            justify="left",
            anchor="w",
        ).pack(anchor="w", pady=(16, 0))

        fila_chips = ctk.CTkFrame(inner, fg_color="transparent")
        fila_chips.pack(anchor="w", pady=(16, 0))
        for texto, color, destino in chips:
            chip_boton(
                fila_chips,
                texto,
                COLORES[color],
                command=lambda k=destino: app.show_page(k),
            ).pack(side="left", padx=(0, 8))

        boton_primario(
            inner, texto_boton, command=lambda: app.show_page(clave), height=44
        ).pack(fill="x", side="bottom")


class RegistrarPersonal(BasePage):
    def __init__(self, master, app):
        super().__init__(master, app)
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
        if not data.get("nombre1") or not data.get("apellido1"):
            dialogos.error_guardado(self)
            return
        num = str(data.get("numero_empleado") or "").strip()
        if num and not num.isdigit():
            dialogos.error_guardado(self)
            return
        puesto = str(data.get("puesto") or "").strip()
        area = str(data.get("area") or "").strip()
        correo = str(data.get("correo") or "").strip()
        if not puesto or puesto.lower().startswith("selecciona"):
            dialogos.error_guardado(self)
            return
        if not area or area.lower().startswith("selecciona"):
            dialogos.error_guardado(self)
            return
        if correo and ("@" not in correo or correo.isdigit()):
            dialogos.error_guardado(self)
            return
        try:
            data_store.save_personal(data)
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
            import opencv_face

            ok, msg = opencv_face.capture_faces(num, nombre)
            self.set_msg(msg, ok=ok)
        except Exception as e:
            self.set_msg(f"No se pudo abrir cámara/OpenCV: {e}", ok=False)


class RegistrarChecado(BasePage):
    OBS_PLACEHOLDER = "Escribe una observación..."

    def __init__(self, master, app):
        super().__init__(master, app)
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
        marco_f, self.fecha_e = campo_con_icono(
            colf, "calendar", placeholder="aaaa/mm/dd", ancho=220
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
        self.fecha_e.delete(0, "end")
        self.fecha_e.insert(0, now.strftime("%Y/%m/%d"))
        self.hora_e.delete(0, "end")
        self.hora_e.insert(0, hora_12h(now))

    def autollenar(self):
        num = self.emp_num.get().strip()
        if not num:
            return
        p = data_store.get_personal(num)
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
        rows = data_store.list_checados(limit=3)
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
                text=_recortar(_nombre_checado(registro)),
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
        if not num:
            dialogos.error_guardado(self)
            return
        data = {
            "numero_empleado": num,
            "nombre": nombre,
            "fecha": self.fecha_e.get(),
            "hora": self.hora_e.get(),
            "tipo": self.tipo_var.get(),
            "observacion": self.observable(),
        }
        try:
            data_store.add_checado(data)
        except Exception:
            dialogos.error_guardado(self)
            return
        dialogos.exito_guardado(self)
        self.limpiar()
        self.refresh_list()

    def registrar_camara(self):
        try:
            import opencv_face

            ok, res = opencv_face.recognize_face()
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


class TablaPage(BasePage):
    """Página genérica con tabla para consultar/historial/actualizar/eliminar."""

    def __init__(self, master, app, titulo, subtitulo, modo="consultar"):
        super().__init__(master, app)
        self.modo = modo
        wrap = ctk.CTkFrame(self, fg_color="transparent")
        wrap.pack(fill="both", expand=True)
        encabezado_pagina(wrap, app, titulo, subtitulo)

        card = tarjeta(wrap)
        card.pack(fill="both", expand=True, padx=32, pady=(0, 32))
        top = ctk.CTkFrame(card, fg_color="transparent")
        top.pack(fill="x", padx=20, pady=20)

        marco, self.q = campo_con_icono(
            top, "search", placeholder="Buscar por número o nombre...", ancho=260
        )
        marco.pack(side="left", fill="x", expand=True)
        boton_con_icono(
            top, "Buscar", "search", command=self.refresh, width=130, height=40
        ).pack(side="left", padx=(16, 0))
        if modo in ("actualizar", "eliminar", "c_act"):
            es_checado = modo.startswith("c_")
            etiqueta(
                top, "ID del checado" if es_checado else "Número de empleado", bold=True
            ).pack(anchor="w", pady=(16, 6))
            fila = ctk.CTkFrame(top, fg_color="transparent")
            fila.pack(fill="x")
            marco, self.sel_entry = campo_con_icono(
                fila,
                "clipboard_check" if es_checado else "user",
                placeholder="Ej. 2051" if es_checado else "Ej. 1001",
                ancho=260,
            )
            marco.pack(side="left")
            acciones = ctk.CTkFrame(fila, fg_color="transparent")
            acciones.pack(side="left", padx=(16, 0))
            if es_checado:
                boton_con_icono(
                    acciones,
                    "Cargar checado",
                    "clipboard_check",
                    command=self.cargar_checado,
                    width=170,
                    height=40,
                ).pack(side="left")
                boton_con_icono(
                    acciones,
                    "Eliminar",
                    "trash",
                    command=self.eliminar,
                    width=120,
                    height=40,
                ).pack(side="left", padx=(8, 0))
            else:
                boton_con_icono(
                    acciones,
                    "Cargar para editar",
                    "pencil",
                    command=self.cargar,
                    width=170,
                    height=40,
                ).pack(side="left")

        self.msg = ctk.CTkLabel(
            card, text="", font=FUENTES["texto"], text_color="#059669"
        )
        self.msg.pack(anchor="w", padx=20)

        if self.modo in ("historial", "c_act", "eliminar_checado"):
            columnas = [
                "ID",
                "NÚM. EMPLEADO",
                "NOMBRE",
                "FECHA",
                "HORA",
                "TIPO",
                "ESTADO",
                "OBSERVACIÓN",
            ]
            anchos = [55, 110, 190, 100, 80, 90, 90, 160]
            self.table = TablaDatos(
                card, columnas=columnas, anchos=anchos, columna_pill=5
            )
        else:
            columnas = [
                "NO.",
                "NOMBRE",
                "PUESTO / ÁREA",
                "ESTATUS",
                "CORREO",
                "TELÉFONO",
            ]
            anchos = [60, 220, 180, 110, 220, 120]
            self.table = TablaDatos(card, columnas=columnas, anchos=anchos)
        self.table.pack(fill="both", expand=True, padx=20, pady=(8, 20))
        self.edit_frame = None
        self.refresh()

    def refresh(self):
        qv = self.q.get().strip() if hasattr(self, "q") else ""
        if self.modo in ("historial", "c_act", "eliminar_checado"):
            rows = data_store.list_checados(
                limit=100, include_deleted=(self.modo == "historial")
            )
            filas = [
                (
                    r.get("id", ""),
                    r.get("numero_empleado", ""),
                    _limpio(r.get("nombre")),
                    _fecha_mostrar(r.get("fecha")),
                    _hora_mostrar(r.get("hora")),
                    (
                        "Entrada"
                        if str(r.get("tipo", "")).lower().startswith("e")
                        else "Salida"
                    ),
                    _limpio(r.get("estatus")),
                    _limpio(r.get("observacion")),
                )
                for r in rows
            ]
        else:
            rows = data_store.list_personal(qv)
            filas = []
            for r in rows:
                nombre = _limpio(
                    " ".join(
                        str(r.get(k) or "")
                        for k in ("nombre1", "apellido1", "apellido2")
                    )
                )
                filas.append(
                    (
                        r.get("numero_empleado", ""),
                        nombre,
                        f"{_limpio(r.get('puesto'))} / {_limpio(r.get('area'))}",
                        _limpio(r.get("estatus")),
                        _limpio(r.get("correo")),
                        _limpio(r.get("telefono")),
                    )
                )
        if filas:
            self.table.set_filas(filas)
        else:
            self.table.limpiar("No hay registros para mostrar")

    def eliminar(self):
        try:
            cid = int(self.sel_entry.get().strip())
            data_store.delete_checado(cid)
            self.refresh()
            self.msg.configure(text=f"Checado {cid} eliminado.", text_color="#059669")
        except Exception:
            self.msg.configure(
                text="Ingresa un ID de checado válido.",
                text_color=COLORES["pill_rojo_texto"],
            )

    def cargar(self):
        try:
            num = self.sel_entry.get().strip()
            p = data_store.get_personal(num)
            if not p or self.edit_frame:
                return
            self.edit_frame = tarjeta(self)
            self.edit_frame.pack(fill="x", padx=24, pady=(0, 12))
            f = ctk.CTkFrame(self.edit_frame, fg_color="transparent")
            f.pack(fill="x", padx=12, pady=12)
            self.e_nombre = entrada(f, placeholder="Nombre(s)")
            self.e_nombre.insert(0, p.get("nombre1", ""))
            self.e_nombre.pack(side="left", padx=4)
            self.e_ap1 = entrada(f, placeholder="Apellido paterno")
            self.e_ap1.insert(0, p.get("apellido1", ""))
            self.e_ap1.pack(side="left", padx=4)
            self.e_area = entrada(f, placeholder="Área")
            self.e_area.insert(0, p.get("area", ""))
            self.e_area.pack(side="left", padx=4)
            self.e_puesto = entrada(f, placeholder="Puesto")
            self.e_puesto.insert(0, p.get("puesto", ""))
            self.e_puesto.pack(side="left", padx=4)

            def save():
                data = dict(p)
                data["nombre1"] = self.e_nombre.get()
                data["apellido1"] = self.e_ap1.get()
                data["area"] = self.e_area.get()
                data["puesto"] = self.e_puesto.get()
                data_store.save_personal(data, num)
                self.edit_frame.destroy()
                self.edit_frame = None
                self.refresh()

            boton_primario(f, "Guardar cambios", command=save, width=140).pack(
                side="left", padx=6
            )
        except Exception:
            pass

    def cargar_checado(self):
        try:
            cid = int(self.sel_entry.get().strip())
            r = data_store.get_checado(cid)
            if not r or self.edit_frame:
                return
            self.edit_frame = tarjeta(self)
            self.edit_frame.pack(fill="x", padx=24, pady=(0, 12))
            f = ctk.CTkFrame(self.edit_frame, fg_color="transparent")
            f.pack(fill="x", padx=12, pady=12)
            self.e_fecha = entrada(f, placeholder="Fecha")
            self.e_fecha.insert(0, str(r.get("fecha", "")))
            self.e_fecha.pack(side="left", padx=4)
            self.e_hora = entrada(f, placeholder="Hora")
            self.e_hora.insert(0, str(r.get("hora", "")))
            self.e_hora.pack(side="left", padx=4)
            self.e_tipo = ctk.CTkComboBox(f, values=["Entrada", "Salida"], width=120)
            self.e_tipo.set(r.get("tipo", "Entrada"))
            self.e_tipo.pack(side="left", padx=4)
            self.e_obs = entrada(f, placeholder="Observación", width=260)
            self.e_obs.insert(0, str(r.get("observacion", "")))
            self.e_obs.pack(side="left", padx=4)

            def save():
                data = {
                    "fecha": self.e_fecha.get(),
                    "hora": self.e_hora.get(),
                    "tipo": self.e_tipo.get(),
                    "observacion": self.e_obs.get(),
                }
                data_store.update_checado(cid, data)
                self.edit_frame.destroy()
                self.edit_frame = None
                self.refresh()

            boton_primario(f, "Guardar checado", command=save, width=140).pack(
                side="left", padx=6
            )
        except Exception:
            pass


class EliminarChecado(BasePage):
    """CHECADOS > Eliminar: busca por ID y confirma la baja lógica del checado."""

    def __init__(self, master, app):
        super().__init__(master, app)
        wrap = ctk.CTkFrame(self, fg_color="transparent")
        wrap.pack(fill="both", expand=True)
        encabezado_pagina(
            wrap, app, "Eliminar checado", "Busca el checado por su ID para eliminarlo"
        )

        busqueda = tarjeta_filtros(wrap)
        busqueda.pack(fill="x", padx=32, pady=(24, 24))
        bf = ctk.CTkFrame(busqueda, fg_color="transparent")
        bf.pack(fill="x", padx=20, pady=20)
        etiqueta(bf, "ID del checado", obligatorio=True).grid(
            row=0, column=0, sticky="w", pady=(0, 6)
        )
        marco, self.id_entry = campo_con_icono(
            bf, "clipboard_check", placeholder="Ej. 2051", ancho=260
        )
        marco.grid(row=1, column=0, sticky="w")
        boton_con_icono(
            bf, "Buscar", "search", command=self.buscar, width=130, height=40
        ).grid(row=1, column=1, padx=(16, 0))
        self.id_entry.bind("<Return>", lambda e: self.buscar())

        detalle = tarjeta(wrap)
        detalle.pack(fill="x", padx=32, pady=(0, 24))
        d = ctk.CTkFrame(detalle, fg_color="transparent")
        d.pack(fill="x", padx=28, pady=28)
        for i in range(3):
            d.grid_columnconfigure(i, weight=1, uniform="col")
        ctk.CTkLabel(
            d,
            text="Registro encontrado",
            font=FUENTES["titulo_secundario"],
            text_color=COLORES["texto"],
        ).grid(row=0, column=0, columnspan=3, sticky="w", pady=(0, 20))

        self.campos = {}
        self._solo(d, "ID del checado", "id", 1, 0)
        self._solo(d, "Número de empleado", "numero", 1, 1, icono_nombre="user")
        self._solo(d, "Nombre del empleado", "nombre", 1, 2)
        self._solo(d, "Fecha", "fecha", 3, 0, icono_nombre="calendar")
        self._solo(d, "Hora", "hora", 3, 1, icono_nombre="timer")
        etiqueta(d, "Tipo de registro").grid(row=3, column=2, sticky="w", pady=(0, 6))
        self.tipo_box = ctk.CTkFrame(d, fg_color="transparent")
        self.tipo_box.grid(row=4, column=2, sticky="w", pady=(0, 20))
        self._poner_tipo("—")

        aviso = ctk.CTkFrame(
            wrap,
            fg_color=COLORES["aviso_fondo"],
            corner_radius=6,
            border_width=1,
            border_color=COLORES["aviso_borde"],
        )
        aviso.pack(fill="x", padx=32, pady=(0, 24))
        fila_aviso = ctk.CTkFrame(aviso, fg_color="transparent")
        fila_aviso.pack(fill="x", padx=16, pady=16)
        ctk.CTkLabel(fila_aviso, text="", image=icono("warning_triangle", 24)).pack(
            side="left", padx=(0, 12), anchor="n"
        )
        textos = ctk.CTkFrame(fila_aviso, fg_color="transparent")
        textos.pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(
            textos,
            text="Antes de continuar",
            font=FUENTES["aviso_titulo"],
            text_color=COLORES["texto"],
        ).pack(anchor="w")
        ctk.CTkLabel(
            textos,
            text=(
                "El checado se marcará como eliminado y dejará de mostrarse "
                "en los registros vigentes. Podrás consultarlo en el historial."
            ),
            font=FUENTES["aviso_texto"],
            text_color=COLORES["texto_secundario"],
            anchor="w",
            justify="left",
            wraplength=850,
        ).pack(anchor="w", pady=(4, 0))

        acciones = ctk.CTkFrame(wrap, fg_color="transparent")
        acciones.pack(fill="x", padx=32, pady=(0, 32))
        self.msg = ctk.CTkLabel(
            acciones, text="", font=FUENTES["texto"], text_color="#059669"
        )
        self.msg.pack(side="left")
        btns = ctk.CTkFrame(acciones, fg_color="transparent")
        btns.pack(side="right")
        boton_secundario(btns, "Cancelar", command=self.limpiar, width=120).pack(
            side="left", padx=(0, 12)
        )
        self.btn_eliminar = boton_con_icono(
            btns, "Eliminar checado", "trash", command=self.eliminar, width=190
        )
        self.btn_eliminar.pack(side="left")
        self.btn_eliminar.configure(state="disabled")
        self.actual = None

    def _solo(self, padre, texto, clave, fila, columna, icono_nombre=None):
        padx = (0, 16) if columna < 2 else (0, 0)
        etiqueta(padre, texto).grid(
            row=fila, column=columna, sticky="w", padx=padx, pady=(0, 6)
        )
        if icono_nombre:
            marco, widget = campo_con_icono(padre, icono_nombre, ancho=200)
        else:
            marco = widget = entrada(padre)
        marco.grid(row=fila + 1, column=columna, sticky="ew", padx=padx, pady=(0, 20))
        widget.configure(state="disabled")
        self.campos[clave] = widget

    def _poner(self, clave, valor):
        widget = self.campos[clave]
        widget.configure(state="normal")
        widget.delete(0, "end")
        widget.insert(0, "" if valor is None else str(valor))
        widget.configure(state="disabled")

    def _poner_tipo(self, valor):
        for hijo in self.tipo_box.winfo_children():
            hijo.destroy()
        chip(self.tipo_box, str(valor or "—"), COLORES["chip_tipo"]).pack(anchor="w")

    def _limpiar_campos(self):
        for clave in self.campos:
            self._poner(clave, "")
        self._poner_tipo("—")
        self.actual = None
        self.btn_eliminar.configure(state="disabled")

    def buscar(self):
        texto = self.id_entry.get().strip()
        try:
            cid = int(texto)
        except Exception:
            self._limpiar_campos()
            self.msg.configure(
                text="Ingresa un ID numérico.", text_color=COLORES["pill_rojo_texto"]
            )
            return
        try:
            registro = data_store.get_checado(cid)
        except Exception:
            registro = None
        if not registro:
            self._limpiar_campos()
            self.msg.configure(
                text=f"No existe el checado {cid}.",
                text_color=COLORES["pill_rojo_texto"],
            )
            return
        self.actual = registro
        self._poner("id", cid)
        self._poner("numero", registro.get("numero_empleado", ""))
        try:
            persona = data_store.get_personal(registro.get("numero_empleado"))
        except Exception:
            persona = None
        self._poner(
            "nombre", _nombre_completo(persona) or registro.get("nombre") or "—"
        )
        self._poner("fecha", _fecha_mostrar(registro.get("fecha")))
        self._poner("hora", _hora_am_pm(registro.get("hora")))
        self._poner_tipo(registro.get("tipo"))
        self.btn_eliminar.configure(state="normal")
        self.msg.configure(text=f"Checado {cid} encontrado.", text_color="#059669")

    def eliminar(self):
        registro = getattr(self, "actual", None)
        if not registro:
            self.msg.configure(
                text="Primero busca un checado.", text_color=COLORES["pill_rojo_texto"]
            )
            return
        if not dialogos.confirmar_eliminar(self):
            return
        cid = registro["id"]
        try:
            data_store.delete_checado(cid)
        except Exception:
            dialogos.error_guardado(
                self, titulo=dialogos.TEXTOS["error_eliminar_titulo"]
            )
            return
        dialogos.exito_eliminado(self)
        self._limpiar_campos()
        self.id_entry.delete(0, "end")
        self.msg.configure(text="")

    def limpiar(self):
        self.id_entry.delete(0, "end")
        self._limpiar_campos()
        self.msg.configure(text="")


# ---------------------------------------------------------------------------
# Pantallas de la especificación visual (Consultar / Modificar / Historial)
# ---------------------------------------------------------------------------


def _nombre_completo(persona):
    if not persona:
        return ""
    return " ".join(
        str(persona.get(k) or "").strip()
        for k in ("nombre1", "nombre2", "apellido1", "apellido2")
    ).strip()


def _nombre_checado(registro):
    """Nombre + primer apellido del checado, con fallback al nombre guardado."""
    numero = registro.get("numero_empleado")
    if numero:
        try:
            persona = data_store.get_personal(numero)
        except Exception:
            persona = None
        completo = _nombre_completo(persona)
        if completo:
            return " ".join(completo.split()[:2])
    return " ".join(str(registro.get("nombre") or "").split()[:2])


def _recortar(texto, ancho_maximo=170):
    """Corta con '…' cuando el texto no cabe en el ancho disponible."""
    texto = " ".join(str(texto or "").split())
    fuente = tkfont.Font(font=FUENTES["texto"])
    if fuente.measure(texto) <= ancho_maximo:
        return texto
    while texto and fuente.measure(texto + "…") > ancho_maximo:
        texto = texto[:-1]
    return texto.rstrip() + "…"


def _fecha_mostrar(valor):
    """Devuelve DD/MM/AAAA tanto para fechas SQLite como para MySQL."""
    if not valor:
        return ""
    try:
        norm = data_store._norm_fecha(valor)
        dt = datetime.strptime(norm, "%Y-%m-%d")
        return dt.strftime("%d/%m/%Y")
    except Exception:
        return str(valor)


def _hora_mostrar(valor, segundos=False):
    """Normaliza TIME de MySQL/timedelta a HH:MM (o HH:MM:SS)."""
    texto = str(valor or "").strip().replace(".", ":")
    partes = texto.split(":")
    try:
        h, m = int(partes[0]), int(partes[1])
        s = int(partes[2]) if len(partes) > 2 else 0
        return f"{h:02d}:{m:02d}:{s:02d}" if segundos else f"{h:02d}:{m:02d}"
    except Exception:
        return texto[:8]


def _hora_am_pm(valor):
    """Muestra la hora como 07:02 a. m. / 02:03 p. m. (estilo de la captura)."""
    texto = _hora_mostrar(valor, segundos=False)
    try:
        h, m = (int(x) for x in texto.split(":")[:2])
    except Exception:
        return texto
    return f"{(h % 12) or 12:02d}:{m:02d} {'a. m.' if h < 12 else 'p. m.'}"


def _guardar_excel(ruta, titulo, encabezados, filas):
    """Escribe un .xlsx con el encabezado rosa de la especificación."""
    wb = Workbook()
    ws = wb.active
    ws.title = str(titulo or "Datos")[:31]
    ws.append(list(encabezados))
    for fila in filas:
        ws.append(list(fila))

    borde = Border(bottom=Side(style="thin", color="CFCFCF"))
    for celda in ws[1]:
        celda.fill = PatternFill("solid", fgColor="DF9494")
        celda.font = Font(bold=True, size=10, color="000000")
        celda.alignment = Alignment(vertical="center")
    for fila in ws.iter_rows(min_row=2):
        for celda in fila:
            celda.border = borde
            celda.font = Font(size=11, color="262626")
    for i, enc in enumerate(encabezados, 1):
        valores = [len(str(enc))] + [
            len(str(f[i - 1])) for f in filas if i - 1 < len(f)
        ]
        ws.column_dimensions[ws.cell(row=1, column=i).column_letter].width = min(
            max(max(valores) + 3, 11), 42
        )
    ws.freeze_panes = "A2"
    wb.save(ruta)
    return ruta


def _texto_pdf(valor):
    """Texto seguro para la fuente Helvetica (Latin-1) usada en el PDF."""
    texto = " ".join(str(valor or "").split())
    texto = texto.replace("—", "-").replace("–", "-").replace("·", "·")
    return texto.encode("latin-1", "replace").decode("latin-1")


def _guardar_pdf(ruta, filas, encabezados=("ID EMP", "NOMBRE", "PUESTO")):
    """Escribe el PDF de personal con el estilo de la tabla de la app."""
    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=False)
    pdf.set_margins(16, 14, 16)
    pdf.add_page()

    def titulo():
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 8, "Control de asistencia · Secundaria - Lista de personal", ln=1)
        pdf.set_font("Helvetica", size=9)
        pdf.cell(0, 6, "Generado: " + datetime.now().strftime("%d/%m/%Y %H:%M"), ln=1)
        pdf.ln(4)

    def cabecera_tabla():
        pdf.set_fill_color(223, 148, 148)  # #DF9494
        pdf.set_draw_color(207, 207, 207)  # #CFCFCF
        pdf.set_text_color(0, 0, 0)
        pdf.set_font("Helvetica", "B", 10)
        for ancho, texto in zip(ANCHOS_PDF, encabezados):
            pdf.cell(ancho, 9, " " + _texto_pdf(texto), border=1, fill=True)
        pdf.ln(9)
        pdf.set_font("Helvetica", size=10)

    ANCHOS_PDF = (22, 84, 62)
    titulo()
    cabecera_tabla()
    for fila in filas:
        if pdf.get_y() + 9 > 282:
            pdf.add_page()
            cabecera_tabla()
        for ancho, valor in zip(ANCHOS_PDF, fila):
            pdf.cell(ancho, 8, " " + _texto_pdf(valor), border=1)
        pdf.ln(8)
    pdf.output(ruta)
    return ruta


def _exportar_documento(
    parent, tipo, filas, nombre_archivo, extension, filetypes, titulo_selector, guardar
):
    """Confirma, valida que haya filas y muestra el aviso final de exportación."""
    if not dialogos.confirmar_generar(parent, tipo):
        return None
    if not filas:
        dialogos.error_documento(parent)
        return None
    ruta = filedialog.asksaveasfilename(
        defaultextension=extension,
        filetypes=filetypes,
        initialfile=nombre_archivo,
        title=titulo_selector,
    )
    if not ruta:
        return None
    try:
        guardar(ruta)
    except Exception:
        dialogos.error_documento(parent)
        return None
    dialogos.exito_documento(parent)
    return ruta


def exportar_excel(parent, titulo, encabezados, filas, nombre_archivo):
    return _exportar_documento(
        parent,
        "excel",
        filas,
        nombre_archivo,
        ".xlsx",
        [("Archivo de Excel (*.xlsx)", "*.xlsx"), ("Todos los archivos", "*.*")],
        "Generar Archivo EXCEL",
        lambda ruta: _guardar_excel(ruta, titulo, encabezados, filas),
    )


def exportar_pdf(parent, filas, encabezados, nombre_archivo):
    return _exportar_documento(
        parent,
        "pdf",
        filas,
        nombre_archivo,
        ".pdf",
        [("Archivo PDF (*.pdf)", "*.pdf"), ("Todos los archivos", "*.*")],
        "Generar Archivo PDF",
        lambda ruta: _guardar_pdf(ruta, filas, tuple(encabezados)),
    )


class ConsultarPersonal(BasePage):
    """PERSONAL > Consultar: búsqueda por número, tabla y tarjeta de detalle."""

    def __init__(self, master, app):
        super().__init__(master, app)
        wrap = ctk.CTkFrame(self, fg_color="transparent")
        wrap.pack(fill="both", expand=True)
        encabezado_pagina(
            wrap,
            app,
            "Consultar personal",
            "Busca por número de empleado y consulta sus datos",
        )

        busqueda = tarjeta_filtros(wrap)
        busqueda.pack(fill="x", padx=32, pady=(24, 24))
        bf = ctk.CTkFrame(busqueda, fg_color="transparent")
        bf.pack(fill="x", padx=20, pady=20)
        bf.grid_columnconfigure(0, weight=1)

        etiqueta(bf, "Número de empleado/Nombre").grid(
            row=0, column=0, sticky="w", pady=(0, 6)
        )
        marco, self.numero = campo_con_icono(
            bf, "user", placeholder="Número de empleado o nombre", ancho=260
        )
        marco.grid(row=1, column=0, sticky="ew")
        boton_con_icono(
            bf, "Buscar", "search", command=self.buscar, width=130, height=40
        ).grid(row=1, column=1, padx=(16, 0))
        self.numero.bind("<Return>", lambda e: self.buscar())

        pie = ctk.CTkFrame(wrap, fg_color="transparent")
        pie.pack(fill="x", side="bottom", padx=32, pady=(16, 32))
        boton_excel(pie, command=self.exportar).pack(side="left")
        boton_pdf(pie, command=self.exportar_pdf).pack(side="left", padx=(12, 0))

        cuerpo = ctk.CTkFrame(wrap, fg_color="transparent")
        cuerpo.pack(fill="both", expand=True, padx=32)
        cuerpo.grid_columnconfigure(0, weight=1)
        cuerpo.grid_columnconfigure(1, weight=0, minsize=340)

        self.tabla = TablaDatos(
            cuerpo,
            columnas=["NUM.\nEMPLEADO", "NOMBRE", "PUESTO"],
            anchos=[90, 320, 180],
            on_select=self.mostrar_detalle,
            por_pagina=5,
        )
        self.tabla.grid(row=0, column=0, sticky="nsew", padx=(0, 24))

        self.detalle = ctk.CTkFrame(
            cuerpo,
            fg_color=COLORES["blanco"],
            border_width=1,
            border_color=COLORES["borde_suave"],
            corner_radius=8,
            width=340,
        )
        self.detalle.grid(row=0, column=1, sticky="new")
        self._construir_detalle()

        self.empleados = []
        self.actual = None
        self.cargar_todos()

    def _construir_detalle(self):
        interior = ctk.CTkFrame(self.detalle, fg_color="transparent")
        interior.pack(fill="both", expand=True, padx=16, pady=16)
        self.d_nombre = ctk.CTkLabel(
            interior,
            text="—",
            font=FUENTES["detalle_titulo"],
            text_color=COLORES["texto"],
            wraplength=300,
            justify="center",
            height=26,
        )
        self.d_nombre.pack(anchor="center", pady=(0, 2))
        self.d_nombre.pack_propagate(False)
        self.d_numero = ctk.CTkLabel(
            interior,
            text="Núm. de empleado —",
            font=FUENTES["texto"],
            text_color=COLORES["aux"],
            height=20,
        )
        self.d_numero.pack(anchor="center")
        self.d_numero.pack_propagate(False)
        ctk.CTkFrame(interior, height=1, fg_color=COLORES["borde_suave"]).pack(
            fill="x", pady=8
        )

        self.d_vals = {}
        for texto, clave in (
            ("Puesto", "puesto"),
            ("Area", "area"),
            ("Estatus", "estatus"),
            ("Correo electrónico", "correo"),
            ("Teléfono", "telefono"),
            ("Fecha de ingreso", "fecha_ingreso"),
            ("Dirección", "direccion"),
        ):
            rotulo = etiqueta(interior, texto, secundario=True, height=18)
            rotulo.pack(anchor="w")
            rotulo.pack_propagate(False)
            valor = ctk.CTkLabel(
                interior,
                text="—",
                font=FUENTES["label_bold"],
                text_color=COLORES["texto"],
                anchor="w",
                wraplength=300,
                justify="left",
                height=20,
            )
            valor.pack(anchor="w", pady=(0, 6))
            valor.pack_propagate(False)
            self.d_vals[clave] = valor

        acciones = ctk.CTkFrame(self.detalle, fg_color="transparent")
        acciones.pack(fill="x", padx=16, pady=(0, 16))
        boton_con_icono(
            acciones,
            "Editar datos",
            "pencil",
            command=self.editar,
            height=36,
            border_width=1,
            border_color=COLORES["borde_input"],
        ).pack(fill="x")

    @staticmethod
    def _num(persona):
        try:
            return int(persona.get("numero_empleado"))
        except Exception:
            return 0

    def cargar_todos(self):
        try:
            self.empleados = sorted(data_store.list_personal(), key=self._num)
        except Exception:
            self.empleados = []
        self._dibujar()

    def _dibujar(self, seleccion=None):
        filas = [
            (
                p.get("numero_empleado", ""),
                _limpio(_nombre_completo(p)),
                _limpio(p.get("puesto") or p.get("area")),
            )
            for p in self.empleados
        ]
        if filas:
            self.tabla.set_filas(filas, seleccion=seleccion)
        else:
            self.tabla.limpiar("No hay personal registrado")
            self.actual = None
            self.d_nombre.configure(text="—")
            self.d_numero.configure(text="Núm. de empleado —")

    def buscar(self):
        consulta = self.numero.get().strip()
        if not consulta:
            self.cargar_todos()
            return
        try:
            persona = data_store.get_personal(consulta)
        except Exception:
            persona = None
        self.empleados = [persona] if persona else []
        self._dibujar(0 if persona else None)
        if not persona:
            self.d_nombre.configure(text="Sin resultados")

    def mostrar_detalle(self, indice, fila=None):
        if indice is None or indice >= len(self.empleados):
            return
        p = self.empleados[indice]
        self.actual = p
        turno = p.get("estatus") or "—"
        self.d_nombre.configure(text=_limpio(_nombre_completo(p)) or "—")
        self.d_numero.configure(text=f"Núm. de empleado {p.get('numero_empleado', '')}")
        self.d_vals["puesto"].configure(text=_limpio(p.get("puesto")) or "—")
        self.d_vals["area"].configure(text=_limpio(p.get("area")) or "—")
        self.d_vals["estatus"].configure(
            text="Inactivo" if str(turno).lower() == "inactivo" else "Activo"
        )
        self.d_vals["correo"].configure(text=_limpio(p.get("correo")) or "—")
        self.d_vals["telefono"].configure(text=_limpio(p.get("telefono")) or "—")
        ingreso = str(p.get("fecha_ingreso") or "").strip()
        # En la BD local el turno vive en "estatus": nunca se muestra como fecha.
        if ingreso.lower() in ("matutino", "vespertino", "nocturno"):
            ingreso = ""
        self.d_vals["fecha_ingreso"].configure(
            text=_fecha_mostrar(ingreso) if ingreso else "—"
        )
        direccion = " ".join(
            filter(
                None,
                (
                    (
                        f"Calle {str(p.get('calle') or '').strip()}".strip() or None
                        if p.get("calle")
                        else None
                    ),
                    (
                        f"Col. {str(p.get('colonia') or '').strip()}".strip() or None
                        if p.get("colonia")
                        else None
                    ),
                    (
                        f"C.P. {str(p.get('cp') or '').strip()}".strip() or None
                        if p.get("cp")
                        else None
                    ),
                ),
            )
        )
        self.d_vals["direccion"].configure(text=direccion or "—")

    def editar(self):
        persona = getattr(self, "actual", None)
        if not persona:
            return
        numero = str(persona.get("numero_empleado", ""))
        self.app.show_page("p_act")
        try:
            vista = self.app.page_area.winfo_children()[0]
            campo = getattr(vista, "sel_entry", None)
            if campo is not None:
                campo.delete(0, "end")
                campo.insert(0, numero)
                vista.cargar()
        except Exception:
            pass

    def _filas_exportacion(self):
        return [tuple(fila) for fila in self.tabla.filas]

    def exportar(self):
        return exportar_excel(
            self,
            "Personal",
            ["ID EMP", "NOMBRE", "PUESTO"],
            self._filas_exportacion(),
            "personal.xlsx",
        )

    def exportar_pdf(self):
        filas = self._filas_exportacion()
        nombre = f"lista_personal_{datetime.now().strftime('%Y-%m-%d')}.pdf"
        return exportar_pdf(self, filas, ("ID EMP", "NOMBRE", "PUESTO"), nombre)


class ActualizarPersonal(BasePage):
    """PERSONAL > Actualizar: filtros, TablaDatos y editor en tarjeta."""

    PUESTOS = ["Docente", "Administrativo", "Prefecto", "Intendencia"]
    AREAS = [
        "Matemáticas",
        "Español",
        "Ciencias",
        "Historia",
        "Inglés",
        "Educación Física",
        "General",
    ]

    def __init__(self, master, app):
        super().__init__(master, app)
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
        f = ctk.CTkFrame(filtros, fg_color="transparent")
        f.pack(fill="x", padx=20, pady=20)
        f.grid_columnconfigure(0, weight=1)

        etiqueta(f, "Número de empleado").grid(row=0, column=0, sticky="w", pady=(0, 6))
        marco, self.sel_entry = campo_con_icono(
            f, "user", placeholder="Ej. 1001", ancho=260
        )
        marco.grid(row=1, column=0, sticky="ew")
        boton_con_icono(
            f, "Buscar", "search", command=self.cargar, width=130, height=40
        ).grid(row=1, column=1, padx=(16, 0))
        self.sel_entry.bind("<Return>", lambda e: self.cargar())
        # Compatibilidad con código que aún usa ``q`` como cuadro de búsqueda.
        self.q = self.sel_entry

        self.msg = ctk.CTkLabel(
            wrap, text="", anchor="w", font=FUENTES["texto"], text_color="#059669"
        )
        # Los mensajes aparecen solo cuando hay algo que reportar.

        # El formulario es más alto que el cuerpo: se envuelve en scroll.
        # El padding inferior se aplica al contenedor, no pegado al borde.
        self.edit_zone = ctk.CTkScrollableFrame(wrap, fg_color="transparent")
        self.edit_zone.pack(fill="both", expand=True, pady=(0, 32))

        self.tabla = None
        self.personal = []
        self.filtrados = []
        self.actual = None
        self._construir_formulario()

    def _construir_formulario(self):
        """Formulario persistente de 13 campos (mismo diseño que la pantalla 03)."""
        form = tarjeta(self.edit_zone)
        # 9 px a la derecha compensan el ancho reservado por la barra de scroll.
        form.pack(fill="x", padx=(32, 9), pady=(0, 0))
        g = ctk.CTkFrame(form, fg_color="transparent")
        g.pack(fill="x", padx=28, pady=28)
        # Seis columnas para alternar filas de tercios y de mitades.
        for i in range(6):
            g.grid_columnconfigure(i, weight=1, uniform="col")

        self.editor = {}

        def add(
            label,
            key,
            r,
            c,
            placeholder="",
            widget="entry",
            values=None,
            icono_nombre=None,
            colspan=2,
        ):
            etiqueta(g, label, obligatorio=True).grid(
                row=r * 2,
                column=c,
                sticky="w",
                padx=(0, 16),
                pady=(0, 6),
                columnspan=colspan,
            )
            if widget == "combo":
                opts = list(values or [])
                w = combo(g, opts)
                w.set(opts[0] if opts else "")
                destino = w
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
            self.editor[key] = w

        add(
            "Número de empleado",
            "numero_empleado",
            0,
            0,
            "Ej. 1007",
            icono_nombre="user",
            colspan=3,
        )
        add(
            "Puesto",
            "puesto",
            0,
            3,
            widget="combo",
            colspan=3,
            values=["Selecciona un puesto"] + self.PUESTOS,
        )
        add("Nombre(s)", "nombre1", 1, 0, "Nombre(s)")
        add("Apellido paterno", "apellido1", 1, 2, "Apellido paterno")
        add("Apellido materno", "apellido2", 1, 4, "Apellido materno")
        add("Codigo Postal", "cp", 2, 0, "Codigo postal")
        add("Calle", "calle", 2, 2, "Calle")
        add("Colonia", "colonia", 2, 4, "Colonia")
        add("Correo electrónico", "correo", 3, 0, "correo@secundaria.edu.mx", colspan=3)
        add("Teléfono", "telefono", 3, 3, "618 000 0000", colspan=3)
        add(
            "Estatus",
            "estatus",
            4,
            0,
            widget="combo",
            values=["Selecciona un estatus", "Matutino", "Vespertino"],
        )
        add("Área", "area", 4, 2, "Área")
        add(
            "Fecha de ingreso",
            "fecha_ingreso",
            4,
            4,
            "aaaa/mm/dd",
            icono_nombre="calendar",
        )

        acciones = ctk.CTkFrame(form, fg_color="transparent")
        acciones.pack(fill="x", side="bottom", padx=28, pady=(4, 20))
        btns = ctk.CTkFrame(acciones, fg_color="transparent")
        btns.pack(side="right")
        boton_secundario(btns, "Cancelar", command=self._cerrar_editor, width=120).pack(
            side="left", padx=(0, 12)
        )
        boton_con_icono(
            btns, "Guardar empleado", "check", command=self.guardar, width=190
        ).pack(side="left")

    def set_msg(self, texto, ok=True):
        if not texto:
            self.msg.pack_forget()
            return
        self.msg.configure(
            text=texto, text_color=("#059669" if ok else COLORES["pill_rojo_texto"])
        )
        self.msg.pack(anchor="w", padx=32, pady=(0, 4))

    def cargar_todos(self):
        try:
            self.personal = sorted(
                data_store.list_personal(), key=lambda p: self._num(p)
            )
        except Exception:
            self.personal = []
        self.filtrados = list(self.personal)
        self._dibujar()

    @staticmethod
    def _num(persona):
        try:
            return int(persona.get("numero_empleado"))
        except Exception:
            return 0

    def _dibujar(self):
        filas = [
            (
                p.get("numero_empleado", ""),
                _limpio(
                    " ".join(
                        str(p.get(k) or "")
                        for k in ("nombre1", "apellido1", "apellido2")
                    )
                ),
                _limpio(p.get("puesto")),
                _limpio(p.get("area")),
                _limpio(p.get("estatus")),
                _limpio(p.get("correo")),
                _limpio(p.get("telefono")),
            )
            for p in self.filtrados
        ]
        if self.tabla is None:
            return
        if filas:
            self.tabla.set_filas(filas)
        else:
            self.tabla.limpiar("No hay empleados con esa búsqueda")

    def buscar(self):
        consulta = self.q.get().strip().lower()
        if not consulta:
            self.filtrados = list(self.personal)
        else:
            self.filtrados = [
                p
                for p in self.personal
                if consulta in str(p.get("numero_empleado", "")).lower()
                or consulta in _nombre_completo(p).lower()
            ]
        self._dibujar()

    def _seleccionar(self, indice, fila=None):
        if not fila:
            return
        self.sel_entry.delete(0, "end")
        self.sel_entry.insert(0, str(fila[0]))

    def cargar(self):
        numero = self.sel_entry.get().strip()
        if not numero:
            self.set_msg("Selecciona o escribe un número de empleado.", ok=False)
            return
        try:
            persona = data_store.get_personal(numero)
        except Exception:
            persona = None
        if not persona:
            self.set_msg(f"No existe el empleado {numero}.", ok=False)
            return
        self.actual = persona
        self.set_msg(f"Empleado {numero} cargado.")
        self._mostrar_editor(persona)

    def _mostrar_editor(self, persona):
        """Llena el formulario persistente con los datos del empleado."""
        for clave, widget in self.editor.items():
            valor = str(persona.get(clave) or "")
            try:
                widget.set(valor)
            except Exception:
                widget.delete(0, "end")
                widget.insert(0, valor)

    def _cerrar_editor(self):
        for widget in self.editor.values():
            try:
                widget.set("")
            except Exception:
                widget.delete(0, "end")
        self.actual = None
        self.set_msg("")

    def guardar(self):
        if not dialogos.confirmar_modificar(self):
            return
        persona = getattr(self, "actual", None)
        if not persona:
            dialogos.error_guardado(self)
            return
        datos = dict(persona)
        for clave, widget in self.editor.items():
            datos[clave] = widget.get().strip()
        puesto, area = datos.get("puesto", ""), datos.get("area", "")
        correo = datos.get("correo", "")
        if not puesto or puesto.lower().startswith("selecciona"):
            dialogos.error_guardado(self)
            return
        if not area or area.lower().startswith("selecciona"):
            dialogos.error_guardado(self)
            return
        if correo and ("@" not in correo or correo.isdigit()):
            dialogos.error_guardado(self)
            return
        numero = str(persona.get("numero_empleado", ""))
        try:
            data_store.save_personal(datos, numero)
        except Exception:
            dialogos.error_guardado(self)
            return
        self._cerrar_editor()
        self.cargar_todos()
        dialogos.exito_guardado(self)


class ModificarChecado(BasePage):
    """CHECADOS > Actualizar: busca por ID y corrige fecha/hora/tipo."""

    def __init__(self, master, app):
        super().__init__(master, app)
        wrap = ctk.CTkFrame(self, fg_color="transparent")
        wrap.pack(fill="both", expand=True)
        encabezado_pagina(
            wrap,
            app,
            "Modificar checado",
            "Busca el checado por su ID y corrige la información",
        )

        busqueda = tarjeta_filtros(wrap)
        busqueda.pack(fill="x", padx=32, pady=(24, 24))
        bf = ctk.CTkFrame(busqueda, fg_color="transparent")
        bf.pack(fill="x", padx=20, pady=20)
        bf.grid_columnconfigure(0, weight=1)

        etiqueta(bf, "ID del checado", obligatorio=True).grid(
            row=0, column=0, sticky="w", pady=(0, 6)
        )
        marco, self.id_entry = campo_con_icono(
            bf, "clipboard_check", placeholder="Ej. 2051", ancho=260
        )
        marco.grid(row=1, column=0, sticky="ew")
        boton_con_icono(
            bf, "Buscar", "search", command=self.buscar, width=130, height=40
        ).grid(row=1, column=1, padx=(16, 0))
        self.id_entry.bind("<Return>", lambda e: self.buscar())

        form = tarjeta(wrap)
        form.pack(fill="x", padx=32, pady=(0, 32))
        g = ctk.CTkFrame(form, fg_color="transparent")
        g.pack(fill="x", padx=28, pady=(28, 20))
        for i in range(3):
            g.grid_columnconfigure(i, weight=1, uniform="col")

        self.campos = {}
        self._campo(g, "ID del checado", "id", 0, 0, solo_lectura=True)
        self._campo(g, "Número de empleado", "numero", 0, 1, icono_nombre="user")
        self._campo(g, "Nombre del empleado", "nombre", 0, 2, solo_lectura=True)
        self._campo(g, "Fecha", "fecha", 2, 0, icono_nombre="calendar")
        self._campo(g, "Hora", "hora", 2, 1, icono_nombre="timer")

        etiqueta(g, "Tipo de registro", obligatorio=True).grid(
            row=2, column=2, sticky="w", pady=(0, 6)
        )
        self.tipo_var = ctk.StringVar(value="Entrada")
        self.selector = SelectorTipo(g, variable=self.tipo_var, command=self.set_tipo)
        self.selector.grid(row=3, column=2, sticky="w", pady=(0, 20))

        acciones = ctk.CTkFrame(form, fg_color="transparent")
        acciones.pack(fill="x", padx=28, pady=(0, 28))
        self.msg = ctk.CTkLabel(
            acciones, text="", font=FUENTES["texto"], text_color="#059669"
        )
        self.msg.pack(side="left")
        btns = ctk.CTkFrame(acciones, fg_color="transparent")
        btns.pack(side="right")
        boton_secundario(btns, "Cancelar", command=self.limpiar, width=120).pack(
            side="left", padx=(0, 12)
        )
        boton_con_icono(
            btns, "Guardar cambios", "check", command=self.guardar, width=190
        ).pack(side="left")

        self.campos["numero"].bind("<FocusOut>", self.autollenar)
        self.actual = None

    def _campo(
        self, padre, texto, clave, fila, columna, icono_nombre=None, solo_lectura=False
    ):
        padx = (0, 16) if columna < 2 else (0, 0)
        etiqueta(padre, texto, obligatorio=True).grid(
            row=fila, column=columna, sticky="w", padx=padx, pady=(0, 6)
        )
        if icono_nombre:
            contenedor, widget = campo_con_icono(padre, icono_nombre, ancho=200)
        else:
            contenedor = widget = entrada(padre)
        contenedor.grid(
            row=fila + 1, column=columna, sticky="ew", padx=padx, pady=(0, 20)
        )
        if solo_lectura:
            widget.configure(state="disabled")
        self.campos[clave] = widget

    def _valor(self, clave):
        w = self.campos[clave]
        try:
            return w.get()
        except Exception:
            return ""

    def _poner(self, clave, valor):
        w = self.campos[clave]
        try:
            w.configure(state="normal")
            w.delete(0, "end")
            w.insert(0, "" if valor is None else str(valor))
            if clave in ("id", "nombre"):
                w.configure(state="disabled")
        except Exception:
            pass

    def set_tipo(self, tipo):
        self.tipo_var.set(tipo)
        self.selector.set(tipo)

    def buscar(self):
        texto = self.id_entry.get().strip()
        try:
            cid = int(texto)
        except Exception:
            self.msg.configure(
                text="Ingresa un ID numérico.", text_color=COLORES["pill_rojo_texto"]
            )
            return
        try:
            registro = data_store.get_checado(cid)
        except Exception:
            registro = None
        if not registro:
            self.msg.configure(
                text=f"No existe el checado {cid}.",
                text_color=COLORES["pill_rojo_texto"],
            )
            return
        self.actual = registro
        self._poner("id", cid)
        self._poner("numero", registro.get("numero_empleado", ""))
        persona = data_store.get_personal(registro.get("numero_empleado"))
        self._poner(
            "nombre", _nombre_completo(persona) or registro.get("nombre") or "—"
        )
        self._poner("fecha", _fecha_mostrar(registro.get("fecha")))
        self._poner("hora", _hora_am_pm(registro.get("hora")))
        self.set_tipo(registro.get("tipo", "Entrada"))
        self.msg.configure(text=f"Checado {cid} cargado.", text_color="#059669")

    def autollenar(self, event=None):
        numero = self._valor("numero").strip()
        if not numero:
            self._poner("nombre", "")
            return
        try:
            persona = data_store.get_personal(numero)
        except Exception:
            persona = None
        self._poner("nombre", _nombre_completo(persona) or "No encontrado")

    def guardar(self):
        if not dialogos.confirmar_modificar(self):
            return
        registro = getattr(self, "actual", None)
        if not registro:
            dialogos.error_guardado(self)
            return
        datos = {
            "fecha": self._valor("fecha").strip(),
            "hora": self._valor("hora").strip(),
            "tipo": self.tipo_var.get(),
            "observacion": registro.get("observacion", ""),
        }
        numero = self._valor("numero").strip()
        if numero and numero != str(registro.get("numero_empleado", "")):
            if not data_store.get_personal(numero):
                dialogos.error_guardado(self)
                return
            datos["numero_empleado"] = numero
        try:
            data_store.update_checado(registro["id"], datos)
            self.actual = data_store.get_checado(registro["id"]) or registro
        except Exception:
            dialogos.error_guardado(self)
            return
        dialogos.exito_guardado(self)

    def limpiar(self):
        self.actual = None
        for clave in ("numero", "nombre", "fecha", "hora"):
            self._poner(clave, "")
        self.campos["id"].configure(state="normal")
        self.campos["id"].delete(0, "end")
        self.campos["id"].configure(state="disabled")
        self.id_entry.delete(0, "end")
        self.set_tipo("Entrada")
        self.msg.configure(text="")


class HistorialChecados(BasePage):
    """CHECADOS > Historial: filtros, tabla con píldoras, paginación y Excel."""

    PAGE_SIZE = 8

    def __init__(self, master, app):
        super().__init__(master, app)
        wrap = ctk.CTkFrame(self, fg_color="transparent")
        wrap.pack(fill="both", expand=True)
        encabezado_pagina(
            wrap,
            app,
            "Historial de checados",
            "Consulta los registros de entrada y salida",
        )

        filtros = tarjeta_filtros(wrap)
        filtros.pack(fill="x", padx=32, pady=(24, 24))
        f = ctk.CTkFrame(filtros, fg_color="transparent")
        f.pack(fill="x", padx=20, pady=20)
        for i in range(4):
            f.grid_columnconfigure(i, weight=1, minsize=145)
        f.grid_columnconfigure(4, weight=0)

        self.numero = self._filtro(
            f, "Número de empleado", "user", 0, placeholder="Todos"
        )
        hoy = datetime.now().strftime("%Y/%m/%d")
        self.desde = self._filtro(f, "Fecha inicial", "calendar_up", 1, placeholder=hoy)
        self.hasta = self._filtro(f, "Fecha final", "calendar_down", 2, placeholder=hoy)
        etiqueta(f, "Tipo", obligatorio=True).grid(
            row=0, column=3, sticky="w", padx=(0, 16), pady=(0, 6)
        )
        self.tipo = combo(f, ["Todos", "Entrada", "Salida"])
        self.tipo.set("Todos")
        self.tipo.grid(row=1, column=3, sticky="ew", padx=(0, 16))
        boton_con_icono(
            f, "Buscar", "search", command=self.buscar, width=130, height=40
        ).grid(row=1, column=4, sticky="w")

        pie = ctk.CTkFrame(wrap, fg_color="transparent")
        pie.pack(fill="x", side="bottom", padx=32, pady=(12, 32))
        boton_excel(pie, command=self.exportar).pack(side="left")
        boton_pdf(pie, command=self.exportar_pdf).pack(side="left", padx=(27, 0))

        cuerpo = ctk.CTkFrame(wrap, fg_color="transparent")
        cuerpo.pack(fill="both", expand=True, padx=32)
        self.tabla = TablaDatos(
            cuerpo,
            columnas=["ID", "NÚM. EMPLEADO", "NOMBRE", "FECHA", "HORA", "TIPO"],
            anchos=[80, 130, 230, 120, 90, 110],
            columna_pill=5,
            columna_flexible=2,
            por_pagina=10,
            paginas_visibles=3,
            fila_alto=42,
            corner_radius=10,
        )
        self.tabla.pack(fill="both", expand=True)

        self.todos = []
        self.filtrados = []
        self.pagina = 1
        self.cargar()

    def _filtro(self, padre, texto, nombre_icono, columna, placeholder=""):
        etiqueta(padre, texto, obligatorio=True).grid(
            row=0, column=columna, sticky="w", padx=(0, 16), pady=(0, 6)
        )
        marco, entry = campo_con_icono(
            padre, nombre_icono, placeholder=placeholder, ancho=180
        )
        marco.grid(row=1, column=columna, sticky="ew", padx=(0, 16))
        entry.bind("<Return>", lambda e: self.buscar())
        return entry

    @staticmethod
    def _id(registro):
        try:
            return int(registro.get("id"))
        except Exception:
            return 0

    def cargar(self):
        try:
            registros = data_store.list_checados(limit=10000, include_deleted=True)
        except Exception:
            registros = []
        self.todos = []
        for r in registros:
            self.todos.append(
                {
                    "id": r.get("id", ""),
                    "numero": r.get("numero_empleado", ""),
                    "nombre": _limpio(r.get("nombre")),
                    "fecha": _fecha_mostrar(r.get("fecha")),
                    "hora": _hora_mostrar(r.get("hora")),
                    "tipo": (
                        "Entrada"
                        if str(r.get("tipo", "")).lower().startswith("e")
                        else "Salida"
                    ),
                }
            )
        self.todos.sort(key=self._id)
        fechas = [
            datetime.strptime(r["fecha"], "%d/%m/%Y") for r in self.todos if r["fecha"]
        ]
        if fechas:
            self.desde.delete(0, "end")
            self.desde.insert(0, min(fechas).strftime("%Y/%m/%d"))
            self.hasta.delete(0, "end")
            self.hasta.insert(0, max(fechas).strftime("%Y/%m/%d"))
        self.filtrados = list(self.todos)
        self.pagina = 1
        self._dibujar()

    def buscar(self):
        numero = self.numero.get().strip().lower()
        tipo = self.tipo.get().strip().lower()
        desde = self._fecha_filtro(self.desde.get().strip())
        hasta = self._fecha_filtro(self.hasta.get().strip())
        salida = []
        for r in self.todos:
            if (
                numero
                and numero not in str(r["numero"])
                and numero not in str(r["nombre"]).lower()
            ):
                continue
            if tipo in ("entrada", "salida") and str(r["tipo"]).lower() != tipo:
                continue
            fecha = self._fecha_filtro(r["fecha"])
            if desde and (fecha is None or fecha < desde):
                continue
            if hasta and (fecha is None or fecha > hasta):
                continue
            salida.append(r)
        self.filtrados = salida
        self.pagina = 1
        self._dibujar()

    @staticmethod
    def _fecha_filtro(texto):
        for formato in ("%Y/%m/%d", "%d/%m/%Y"):
            try:
                return datetime.strptime(texto, formato).date()
            except Exception:
                continue
        return None

    def _dibujar(self):
        filas = [
            (r["id"], r["numero"], r["nombre"], r["fecha"], r["hora"], r["tipo"])
            for r in self.filtrados
        ]
        if filas:
            self.tabla.set_filas(filas)
        else:
            self.tabla.limpiar("No hay checados con esos filtros")

    def _boton_pagina(self, padre, comando, texto="", imagen=None, activo=False):
        b = ctk.CTkButton(
            padre,
            text=texto,
            image=icono(imagen, 16) if imagen else None,
            width=32,
            height=32,
            corner_radius=4,
            command=comando,
            font=FUENTES["label_bold"],
            fg_color=COLORES["amarillo"] if activo else COLORES["blanco"],
            hover_color=COLORES["amarillo_hover"] if activo else COLORES["fila_hover"],
            text_color=COLORES["chip_texto"] if activo else COLORES["texto"],
            border_width=1,
            border_color=COLORES["borde_input"],
        )
        b.pack(side="left", padx=(3, 0))

    def ir_a(self, pagina):
        self.pagina = pagina
        self._dibujar()

    def pagina_anterior(self):
        self.ir_a(max(1, self.pagina - 1))

    def pagina_siguiente(self):
        self.ir_a(self.pagina + 1)

    def exportar(self):
        encabezados = ["ID", "NÚM. EMPLEADO", "NOMBRE", "FECHA", "HORA", "TIPO"]
        filas = [
            (r["id"], r["numero"], r["nombre"], r["fecha"], r["hora"], r["tipo"])
            for r in self.filtrados
        ]
        return exportar_excel(
            self, "Historial de checados", encabezados, filas, "historial_checados.xlsx"
        )

    def exportar_pdf(self):
        encabezados = ["ID", "NÚM. EMPLEADO", "NOMBRE", "FECHA", "HORA", "TIPO"]
        filas = [
            (r["id"], r["numero"], r["nombre"], r["fecha"], r["hora"], r["tipo"])
            for r in self.filtrados
        ]
        nombre = f"historial_checados_{datetime.now().strftime('%Y-%m-%d')}.pdf"
        return exportar_pdf(self, filas, encabezados, nombre)
