"""Elementos compartidos por las vistas: base, formateadores y exportación.

Aquí no hay consultas ni acceso a la BD: las vistas entregan los datos al
controlador de reportes, que es quien escribe los archivos.
"""

import locale
import tkinter.font as tkfont
from datetime import datetime
from tkinter import filedialog

import customtkinter as ctk

from controllers.reporte_controller import ReporteController
from views.components import dialogos
from views.theme import COLORES, FUENTES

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
    return f"{dias[dt.weekday()]}, {dt.day} de {meses[dt.month - 1]} de {dt.year}"


def hora_12h(dt=None, segundos=False):
    """Hora de 12 h con sufijo; el reloj del panel incluye segundos."""
    dt = dt or datetime.now()
    su = "a. m." if dt.hour < 12 else "p. m."
    formato = "%I:%M:%S" if segundos else "%I:%M"
    return f"{dt.strftime(formato)} {su}"


class BasePage(ctk.CTkFrame):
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
        super().__init__(master, fg_color=COLORES["fondo"])
        self.app = app
        self.empleados = empleados or getattr(app, "empleados", None)
        self.checados = checados or getattr(app, "checados", None)
        self.reportes = reportes or getattr(app, "reportes", None)
        self.camara = camara or getattr(app, "camara", None)
        self.auth = auth or getattr(app, "auth", None)
        # Se instala cuando la subclase ya construyó su contenido, para que el
        # botón quede encima y no altere el layout.
        self.after_idle(self._instalar_ayuda)

    def _instalar_ayuda(self):
        if not self.winfo_exists():
            return
        from views.components import boton_ayuda

        if getattr(self, "_boton_ayuda", None) is not None:
            return
        self._boton_ayuda = boton_ayuda.instalar(
            self, boton_ayuda.clave_de(self)
        )


def _nombre_completo(persona):
    if not persona:
        return ""
    return " ".join(
        str(persona.get(k) or "").strip()
        for k in ("nombre1", "nombre2", "apellido1", "apellido2")
    ).strip()


def _nombre_checado(registro, obtener_persona=None):
    """Nombre + primer apellido del checado, con fallback al nombre guardado."""
    if not isinstance(registro, dict):
        return ""
    numero = registro.get("numero_empleado")
    if numero not in (None, "") and obtener_persona is not None:
        try:
            persona = obtener_persona(numero)
        except Exception:
            persona = None
        if isinstance(persona, dict):
            n1 = str(persona.get("nombre1") or "").strip()
            a1 = str(persona.get("apellido1") or "").strip()
            if n1 or a1:
                return " ".join(p for p in (n1, a1) if p)
        completo = str(_nombre_completo(persona) or "").strip()
        if completo:
            return " ".join(completo.split()[:2])
    nombre_guardado = str(registro.get("nombre") or "").strip()
    return " ".join(nombre_guardado.split()[:2])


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
    """Devuelve DD/MM/AAAA a partir de la fecha que entrega MySQL."""
    if not valor:
        return ""
    try:
        texto = str(valor).strip()
        norm = texto
        for formato in ("%d/%m/%Y", "%Y/%m/%d", "%Y-%m-%d", "%d-%m-%Y"):
            try:
                norm = datetime.strptime(texto, formato).strftime("%Y-%m-%d")
                break
            except Exception:
                pass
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


def exportar_excel(parent, titulo, encabezados, filas, nombre_archivo, guardar=None):
    def escribir(ruta):
        if guardar is None:
            ReporteController.guardar_excel(ruta, titulo, encabezados, filas)
        else:
            guardar(ruta, titulo, encabezados, filas)

    return _exportar_documento(
        parent,
        "excel",
        filas,
        nombre_archivo,
        ".xlsx",
        [("Archivo de Excel (*.xlsx)", "*.xlsx"), ("Todos los archivos", "*.*")],
        "Generar Archivo EXCEL",
        escribir,
    )


def exportar_pdf(parent, filas, encabezados, nombre_archivo, guardar=None):
    def escribir(ruta):
        if guardar is None:
            ReporteController.guardar_pdf(ruta, filas, tuple(encabezados))
        else:
            guardar(ruta, filas, tuple(encabezados))

    return _exportar_documento(
        parent,
        "pdf",
        filas,
        nombre_archivo,
        ".pdf",
        [("Archivo PDF (*.pdf)", "*.pdf"), ("Todos los archivos", "*.*")],
        "Generar Archivo PDF",
        escribir,
    )
