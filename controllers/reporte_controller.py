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
        """Texto seguro para Helvetica (Latin-1)."""
        texto = " ".join(str(valor or "").split())
        texto = texto.replace("—", "-").replace("–", "-")
        return texto.encode("latin-1", "replace").decode("latin-1")

    @staticmethod
    def _configurar_columnas(encabezados):
        """Devuelve (subtitulo_reporte, tupla_anchos_mm) según la tabla."""
        n = len(encabezados)
        if n == 6:
            # ID, NÚM. EMPLEADO, NOMBRE, FECHA, HORA, TIPO (suma = 178 mm)
            return "Historial de checados", (14, 30, 66, 26, 20, 22)
        if n == 3:
            # ID EMP, NOMBRE, PUESTO (suma = 178 mm)
            return "Lista de personal", (24, 90, 64)
        ancho_col = 178.0 / max(n, 1)
        return "Reporte general", tuple(ancho_col for _ in range(n))

    @classmethod
    def guardar_pdf(cls, ruta, filas, encabezados=("ID EMP", "NOMBRE", "PUESTO")):
        """Escribe el PDF de Personal o Checados con espacio de firma al final."""
        pdf = FPDF(orientation="P", unit="mm", format="A4")
        pdf.set_auto_page_break(auto=False)
        pdf.set_margins(16, 14, 16)
        pdf.add_page()

        subtitulo, anchos_pdf = cls._configurar_columnas(encabezados)
        tam_fuente = 9 if len(encabezados) >= 6 else 10

        def titulo():
            pdf.set_font("Helvetica", "B", 14)
            pdf.cell(
                0,
                8,
                cls._texto_pdf(f"Control de asistencia · Secundaria - {subtitulo}"),
                ln=1,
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
            pdf.set_font("Helvetica", "B", tam_fuente)
            for ancho, texto in zip(anchos_pdf, encabezados):
                pdf.cell(ancho, 9, " " + cls._texto_pdf(texto), border=1, fill=True)
            pdf.ln(9)
            pdf.set_font("Helvetica", size=tam_fuente)

        def bloque_firma():
            # Si queda poco margen al final de la hoja (A4 = 297 mm), salta de página
            if pdf.get_y() + 36 > 282:
                pdf.add_page()

            # Empuja la firma hacia la parte baja de la hoja o deja 22 mm de aire
            y_firma = max(pdf.get_y() + 22, 245)
            ancho_linea = 74
            x_centro = (210 - ancho_linea) / 2  # A4 tiene 210 mm de ancho

            pdf.set_draw_color(60, 60, 60)
            pdf.set_line_width(0.3)
            pdf.line(x_centro, y_firma, x_centro + ancho_linea, y_firma)

            pdf.set_xy(0, y_firma + 2)
            pdf.set_text_color(43, 43, 43)
            pdf.set_font("Helvetica", size=9)
            pdf.cell(
                210,
                5,
                cls._texto_pdf("Nombre y firma de conformidad"),
                align="C",
            )

        titulo()
        cabecera_tabla()
        for fila in filas:
            if pdf.get_y() + 9 > 282:
                pdf.add_page()
                cabecera_tabla()
            for ancho, valor in zip(anchos_pdf, fila):
                pdf.cell(ancho, 8, " " + cls._texto_pdf(valor), border=1)
            pdf.ln(8)

        bloque_firma()
        pdf.output(ruta)
        return ruta