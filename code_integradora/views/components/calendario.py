"""Campo de fecha de solo lectura + calendario emergente.

El usuario nunca escribe la fecha: hace clic en el campo y elige un día.
Todos los colores y fuentes vienen de ``views.theme`` para no cambiar el
diseño del mockup.
"""

import calendar
from datetime import date, datetime

import customtkinter as ctk

from views.components.ui import icono
from views.theme import COLORES, FUENTES

FORMATOS = ("%Y/%m/%d", "%d/%m/%Y", "%Y-%m-%d")
DIAS = ("Lu", "Ma", "Mi", "Ju", "Vi", "Sá", "Do")
MESES = (
    "Enero",
    "Febrero",
    "Marzo",
    "Abril",
    "Mayo",
    "Junio",
    "Julio",
    "Agosto",
    "Septiembre",
    "Octubre",
    "Noviembre",
    "Diciembre",
)


def fecha_de(texto):
    """Convierte la fecha mostrada a date; devuelve None si no es válida."""
    valor = str(texto or "").strip()
    for formato in FORMATOS:
        try:
            return datetime.strptime(valor, formato).date()
        except (TypeError, ValueError):
            continue
    return None


def asignar_texto(entry, texto):
    """Escribe en un entry aunque esté en modo solo lectura/deshabilitado."""
    try:
        estado = str(entry.cget("state"))
    except Exception:
        estado = "normal"
    bloqueado = estado in ("readonly", "disabled")
    if bloqueado:
        entry.configure(state="normal")
    entry.delete(0, "end")
    valor = "" if texto is None else str(texto)
    if valor:
        entry.insert(0, valor)
    if bloqueado:
        entry.configure(state=estado)


class Calendario(ctk.CTkToplevel):
    """Calendario modal pequeño que escribe en el entry indicado."""

    def __init__(self, master, entry, formato="%Y/%m/%d", al_cambiar=None):
        super().__init__(master)
        self._entry = entry
        self._formato = formato
        self._al_cambiar = al_cambiar
        inicial = fecha_de(entry.get()) or date.today()
        self._anio, self._mes = inicial.year, inicial.month

        self.withdraw()
        self.title("Seleccionar fecha")
        self.resizable(False, False)
        self.transient(master)
        self.configure(fg_color=COLORES["blanco"])
        self.protocol("WM_DELETE_WINDOW", self._cerrar)

        self._cuerpo = None
        self._dibujar()
        self.deiconify()
        self._colocar(master)
        self.lift()
        self.grab_set()
        self.focus_set()

    def _colocar(self, master):
        self.update_idletasks()
        try:
            x = self._entry.winfo_rootx()
            y = self._entry.winfo_rooty() + self._entry.winfo_height() + 4
        except Exception:
            x = master.winfo_rootx() + 40
            y = master.winfo_rooty() + 80
        ancho = self.winfo_width()
        pantalla = self.winfo_screenwidth()
        self.geometry(f"+{max(0, min(x, pantalla - ancho))}+{max(0, y)}")

    def _dibujar(self):
        if self._cuerpo is not None:
            self._cuerpo.destroy()
        self._cuerpo = ctk.CTkFrame(
            self,
            fg_color=COLORES["blanco"],
            border_width=1,
            border_color=COLORES["borde_input"],
            corner_radius=8,
        )
        self._cuerpo.pack(padx=8, pady=8)

        cabecera = ctk.CTkFrame(self._cuerpo, fg_color="transparent")
        cabecera.pack(fill="x", padx=8, pady=(8, 4))
        ctk.CTkButton(
            cabecera,
            text="",
            image=icono("chevron_left", 18),
            width=28,
            height=28,
            fg_color="transparent",
            hover_color=COLORES["fila_hover"],
            command=self._mes_anterior,
        ).pack(side="left")
        ctk.CTkLabel(
            cabecera,
            text=f"{MESES[self._mes - 1]} {self._anio}",
            font=FUENTES["label_bold"],
            text_color=COLORES["texto"],
        ).pack(side="left", expand=True)
        ctk.CTkButton(
            cabecera,
            text="",
            image=icono("chevron_right", 18),
            width=28,
            height=28,
            fg_color="transparent",
            hover_color=COLORES["fila_hover"],
            command=self._mes_siguiente,
        ).pack(side="right")

        rejilla = ctk.CTkFrame(self._cuerpo, fg_color="transparent")
        rejilla.pack(padx=8, pady=4)
        for columna, nombre in enumerate(DIAS):
            ctk.CTkLabel(
                rejilla,
                text=nombre,
                font=FUENTES["detalle_label"],
                text_color=COLORES["aux"],
                width=30,
            ).grid(row=0, column=columna, padx=1, pady=1)

        primero = date(self._anio, self._mes, 1)
        columna = (primero.weekday() + 1) % 7  # Lu=0, Do=6
        total = calendar.monthrange(self._anio, self._mes)[1]
        fila = 1
        hoy = date.today()
        for dia in range(1, total + 1):
            actual = date(self._anio, self._mes, dia)
            futuro = actual > hoy
            ctk.CTkButton(
                rejilla,
                text=str(dia),
                width=30,
                height=28,
                corner_radius=6,
                font=FUENTES["detalle_label"],
                fg_color=COLORES["activo_menu"] if actual == hoy else "transparent",
                text_color=COLORES["aux"] if futuro else COLORES["texto_fuerte"],
                hover_color=COLORES["fila_hover"],
                state="disabled" if futuro else "normal",
                command=lambda elegida=actual: self._elegir(elegida),
            ).grid(row=fila, column=columna, padx=1, pady=1)
            columna += 1
            if columna == 7:
                columna = 0
                fila += 1

        pie = ctk.CTkFrame(self._cuerpo, fg_color="transparent")
        pie.pack(fill="x", padx=8, pady=(4, 8))
        ctk.CTkButton(
            pie,
            text="Hoy",
            width=64,
            height=28,
            font=FUENTES["detalle_label"],
            fg_color=COLORES["chip_tipo"],
            text_color=COLORES["texto"],
            hover_color=COLORES["fila_hover"],
            command=lambda: self._elegir(date.today()),
        ).pack(side="left")
        ctk.CTkButton(
            pie,
            text="Cancelar",
            width=76,
            height=28,
            font=FUENTES["detalle_label"],
            fg_color="transparent",
            text_color=COLORES["texto"],
            hover_color=COLORES["fila_hover"],
            command=self._cerrar,
        ).pack(side="right")

    def _mes_anterior(self):
        self._mes -= 1
        if self._mes == 0:
            self._mes, self._anio = 12, self._anio - 1
        self._dibujar()

    def _mes_siguiente(self):
        anio, mes = (
            (self._anio + 1, 1) if self._mes == 12 else (self._anio, self._mes + 1)
        )
        hoy = date.today()
        if (anio, mes) > (hoy.year, hoy.month):
            return
        self._anio, self._mes = anio, mes
        self._dibujar()

    def _elegir(self, elegida):
        if elegida > date.today():
            return
        asignar_texto(self._entry, elegida.strftime(self._formato))
        if self._al_cambiar is not None:
            self._al_cambiar()
        self._cerrar()

    def _cerrar(self):
        try:
            self.grab_release()
        except Exception:
            pass
        self.destroy()
