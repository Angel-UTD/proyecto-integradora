"""Controlador de reportes: escritura de PDF y Excel (sin interfaz)."""

from datetime import datetime

from fpdf import FPDF
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side


class ReporteController:
    """Genera los archivos de Excel y PDF de la aplicación."""

    @staticmethod
    def guardar_excel(ruta, titulo, encabezados, filas):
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

    @staticmethod
    def _texto_pdf(valor):
        """Texto seguro para Helvetica (Latin-1), igual que antes."""
        texto = " ".join(str(valor or "").split())
        texto = texto.replace("—", "-").replace("–", "-").replace("·", "·")
        return texto.encode("latin-1", "replace").decode("latin-1")

    @classmethod
    def guardar_pdf(cls, ruta, filas, encabezados=("ID EMP", "NOMBRE", "PUESTO")):
        """Escribe el PDF con el estilo de la tabla de la app."""
        pdf = FPDF(orientation="P", unit="mm", format="A4")
        pdf.set_auto_page_break(auto=False)
        pdf.set_margins(16, 14, 16)
        pdf.add_page()

        def titulo():
            pdf.set_font("Helvetica", "B", 14)
            pdf.cell(
                0, 8, "Control de asistencia · Secundaria - Lista de personal", ln=1
            )
            pdf.set_font("Helvetica", size=9)
            pdf.cell(
                0, 6, "Generado: " + datetime.now().strftime("%d/%m/%Y %H:%M"), ln=1
            )
            pdf.ln(4)

        def cabecera_tabla():
            pdf.set_fill_color(223, 148, 148)  # #DF9494
            pdf.set_draw_color(207, 207, 207)  # #CFCFCF
            pdf.set_text_color(0, 0, 0)
            pdf.set_font("Helvetica", "B", 10)
            for ancho, texto in zip(ANCHOS_PDF, encabezados):
                pdf.cell(ancho, 9, " " + cls._texto_pdf(texto), border=1, fill=True)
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
                pdf.cell(ancho, 8, " " + cls._texto_pdf(valor), border=1)
            pdf.ln(8)
        pdf.output(ruta)
        return ruta
