"""Pantalla Anexo: Tabla de demostración."""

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
            rows = self.checados.listar(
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
            rows = self.empleados.listar(qv)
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
            self.checados.eliminar(cid)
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
            p = self.empleados.obtener(num)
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
                self.empleados.guardar(data, num)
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
            r = self.checados.obtener(cid)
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
                self.checados.actualizar(cid, data)
                self.edit_frame.destroy()
                self.edit_frame = None
                self.refresh()

            boton_primario(f, "Guardar checado", command=save, width=140).pack(
                side="left", padx=6
            )
        except Exception:
            pass
