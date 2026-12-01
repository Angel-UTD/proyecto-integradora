"""Pantalla 07: Modificar checado."""

import customtkinter as ctk
from datetime import datetime

from views.theme import COLORES, FUENTES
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


class ModificarChecado(BasePage):
    """CHECADOS > Actualizar: busca por ID y corrige fecha/hora/tipo."""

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
        self._campo(g, "Fecha", "fecha", 2, 0, fecha=True)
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
        self,
        padre,
        texto,
        clave,
        fila,
        columna,
        icono_nombre=None,
        solo_lectura=False,
        fecha=False,
    ):
        padx = (0, 16) if columna < 2 else (0, 0)
        etiqueta(padre, texto, obligatorio=True).grid(
            row=fila, column=columna, sticky="w", padx=padx, pady=(0, 6)
        )
        if fecha:
            contenedor, widget = campo_fecha(
                padre, placeholder="", ancho=200, formato="%d/%m/%Y"
            )
        elif icono_nombre:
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
        if clave == "fecha":
            asignar_texto(w, valor)
            return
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
            registro = self.checados.obtener(cid)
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
        persona = self.empleados.obtener(registro.get("numero_empleado"))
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
            persona = self.empleados.obtener(numero)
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
            if not self.empleados.obtener(numero):
                dialogos.error_guardado(self)
                return
            datos["numero_empleado"] = numero
        comprobacion = {
            **datos,
            "numero_empleado": numero or registro.get("numero_empleado", ""),
        }
        errores = val.errores_longitud_checado(comprobacion)
        if errores:
            dialogos.error_guardado(self, mensaje=" ".join(errores.values()))
            return
        if not self.checados.validar_actualizacion(comprobacion):
            dialogos.error_guardado(self)
            return
        try:
            self.checados.actualizar(registro["id"], datos)
            self.actual = self.checados.obtener(registro["id"]) or registro
        except Exception as exc:
            dialogos.error_guardado(self, mensaje=str(exc))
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
