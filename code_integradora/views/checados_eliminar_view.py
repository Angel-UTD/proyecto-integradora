"""Pantalla 09: Eliminar checado."""

import customtkinter as ctk
from datetime import datetime

from views.theme import COLORES, FUENTES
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


class EliminarChecado(BasePage):
    """CHECADOS > Eliminar: busca por ID y confirma la baja lógica del checado."""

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
            registro = self.checados.obtener(cid)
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
            persona = self.empleados.obtener(registro.get("numero_empleado"))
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
            self.checados.eliminar(cid)
        except Exception as exc:
            dialogos.error_guardado(
                self,
                titulo=dialogos.TEXTOS["error_eliminar_titulo"],
                mensaje=str(exc),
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
