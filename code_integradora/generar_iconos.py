#!/usr/bin/env python3
"""Genera los iconos PNG del Checador CADI (solo requiere Pillow).

Estilo: línea de 2 px sobre cuadrícula de 24, extremos redondeados, color oscuro,
fondo transparente. Cada PNG sale a 96x96 (4x) para que se vea nítido cuando
CustomTkinter lo reduzca a ~20 px con CTkImage. Genera 25 iconos (incluye los
del Centro de Ayuda: document_list, question, headset y help).

Uso:
    python generar_iconos.py                      -> assets/icons/*.png
    python generar_iconos.py ruta/salida          -> ruta/salida/*.png
    python generar_iconos.py ruta/salida "#262626"  (color del trazo)
"""

import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

GRID = 24  # cuadrícula lógica
SS = 16  # sobremuestreo para suavizar bordes
OUT = 96  # tamaño final en px
STROKE = 2.0  # grosor del trazo (unidades de la cuadrícula)


def arc(cx, cy, r, a0, a1, n=48):
    """Puntos de un arco. Ángulos en grados, en coordenadas de pantalla
    (0 = derecha, 90 = abajo, 180 = izquierda, 270 = arriba)."""
    pts = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def circle(cx, cy, r):
    return arc(cx, cy, r, 0, 360, 72)


def rrect(x, y, w, h, r):
    pts = []
    pts += arc(x + w - r, y + r, r, -90, 0, 8)
    pts += arc(x + w - r, y + h - r, r, 0, 90, 8)
    pts += arc(x + r, y + h - r, r, 90, 180, 8)
    pts += arc(x + r, y + r, r, 180, 270, 8)
    return pts


class Canvas:
    def __init__(self, color):
        self.size = GRID * SS
        self.img = Image.new("RGBA", (self.size, self.size), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)
        self.color = color

    def _s(self, p):
        return (p[0] * SS, p[1] * SS)

    def line(self, pts, closed=False, w=STROKE):
        pts = [self._s(p) for p in pts]
        if closed:
            pts = pts + [pts[0]]
        wpx = w * SS
        self.d.line(pts, fill=self.color, width=round(wpx), joint="curve")
        r = wpx / 2
        for x, y in pts:  # puntas y uniones redondeadas
            self.d.ellipse((x - r, y - r, x + r, y + r), fill=self.color)

    def fill(self, pts):
        self.d.polygon([self._s(p) for p in pts], fill=self.color)

    def text(self, xy, value, size=5):
        try:
            font = ImageFont.load_default(size=round(size * SS))
        except TypeError:
            font = ImageFont.load_default()
        self.d.text((xy[0] * SS, xy[1] * SS), value, fill=self.color, font=font)

    def result(self):
        return self.img.resize((OUT, OUT), Image.LANCZOS)


# ----------------------------------------------------------------- iconos
def home(c):
    c.line([(3, 11), (12, 3), (21, 11)])
    c.line([(5, 9.2), (5, 20), (19, 20), (19, 9.2)])
    c.line([(10, 20), (10, 14), (14, 14), (14, 20)])


def user_plus(c):  # PERSONAL > Registrar
    c.line(circle(9, 7.5, 4))
    c.line([(2.5, 21)] + arc(9, 21, 6.5, 180, 360, 32) + [(15.5, 21)])
    c.line([(19, 8), (19, 14)])
    c.line([(16, 11), (22, 11)])


def user_solid(c):  # icono dentro del input "Número de empleado"
    c.fill(circle(12, 7.5, 4.5))
    c.fill(
        [
            (p[0], p[1])
            for p in [
                (
                    12 + 8 * math.cos(math.radians(a)),
                    21.5 + 7.5 * math.sin(math.radians(a)),
                )
                for a in range(180, 361, 5)
            ]
        ]
    )


def refresh(c):  # PERSONAL > Actualizar
    c.line(arc(12, 12, 9, 180, 315, 48) + [(21, 8)])
    c.line([(21, 3), (21, 8), (16, 8)])
    c.line(arc(12, 12, 9, 0, 135, 48) + [(3, 16)])
    c.line([(3, 21), (3, 16), (8, 16)])


def search(c):  # Consultar / Buscar
    c.line(circle(10.5, 10.5, 7))
    c.line([(15.8, 15.8), (21, 21)])


def clock_plus(c):  # CHECADOS > Registrar
    c.line(circle(10.5, 10.5, 8))
    c.line([(10.5, 6), (10.5, 10.5), (13.5, 12.5)])
    c.line([(19.5, 17), (19.5, 22)])
    c.line([(17, 19.5), (22, 19.5)])


def pencil(c):  # CHECADOS > Actualizar / Editar datos
    c.line([(3, 21), (4.2, 16.2), (16.6, 3.8), (20.2, 7.4), (7.8, 19.8)], closed=True)
    c.line([(13.6, 6.8), (17.2, 10.4)])


def history(c):  # CHECADOS > Historial
    c.line(arc(12, 12, 9, 180, -140, 64) + [(3, 8)])
    c.line([(3, 3), (3, 8), (8, 8)])
    c.line([(12, 7), (12, 12), (16, 14)])


def trash(c):  # CHECADOS > Eliminar
    c.line([(3, 6), (21, 6)])
    c.line(
        [(5, 6), (5, 20)]
        + arc(7, 20, 2, 180, 90, 8)
        + [(17, 22)]
        + arc(17, 20, 2, 90, 0, 8)
        + [(19, 6)]
    )
    c.line(
        [(8, 6), (8, 4)]
        + arc(10, 4, 2, 180, 270, 8)
        + [(14, 2)]
        + arc(14, 4, 2, 270, 360, 8)
        + [(16, 6)]
    )
    c.line([(10, 11), (10, 17)])
    c.line([(14, 11), (14, 17)])


def logout(c):  # Cerrar sesión
    c.line(
        [(9, 21), (5, 21)]
        + arc(5, 19, 2, 90, 180, 8)
        + [(3, 5)]
        + arc(5, 5, 2, 180, 270, 8)
        + [(9, 3)]
    )
    c.line([(16, 17), (21, 12), (16, 7)])
    c.line([(21, 12), (9, 12)])


def calendar(c):
    c.line(rrect(3, 5, 18, 16, 2.5), closed=True)
    c.line([(3, 10), (21, 10)])
    c.line([(8, 2.5), (8, 6.5)])
    c.line([(16, 2.5), (16, 6.5)])


def calendar_up(c):  # Fecha inicial
    calendar(c)
    c.line([(12, 19), (12, 13.5)])
    c.line([(9.5, 16), (12, 13.5), (14.5, 16)])


def calendar_down(c):  # Fecha final
    calendar(c)
    c.line([(12, 13), (12, 18.5)])
    c.line([(9.5, 16), (12, 18.5), (14.5, 16)])


def timer(c):  # Hora
    c.line(circle(12, 14, 8))
    c.line([(10, 2), (14, 2)])
    c.line([(12, 2), (12, 6)])
    c.line([(12, 14), (15, 11)])


def clipboard_check(c):  # ID del checado
    c.line(rrect(5, 4, 14, 18, 2), closed=True)
    c.line(rrect(9, 2, 6, 4, 1), closed=True)
    c.line([(9, 13.5), (11, 15.5), (15, 11.5)])


def file_excel(c):  # Generar Archivo EXCEL
    c.line(
        [(14, 2), (6, 2)]
        + arc(6, 4, 2, 270, 180, 8)
        + [(4, 20)]
        + arc(6, 20, 2, 180, 90, 8)
        + [(18, 22)]
        + arc(18, 20, 2, 90, 0, 8)
        + [(20, 8), (14, 2)]
    )
    c.line([(14, 2), (14, 8), (20, 8)])
    c.line([(9.5, 12.5), (14.5, 17.5)])
    c.line([(14.5, 12.5), (9.5, 17.5)])


def file_pdf(c):  # Generar Archivo PDF
    c.line(
        [(14, 2), (6, 2)]
        + arc(6, 4, 2, 270, 180, 8)
        + [(4, 20)]
        + arc(6, 20, 2, 180, 90, 8)
        + [(18, 22)]
        + arc(18, 20, 2, 90, 0, 8)
        + [(20, 8), (14, 2)]
    )
    c.line([(14, 2), (14, 8), (20, 8)])
    c.text((7, 12.5), "PDF", size=5)


def check(c):  # Guardar cambios
    c.line([(4, 12.5), (9.5, 18), (20, 6.5)])


def chevron_down(c):
    c.line([(6, 9), (12, 15), (18, 9)])


def chevron_left(c):
    c.line([(15, 5), (8, 12), (15, 19)])


def chevron_right(c):
    c.line([(9, 5), (16, 12), (9, 19)])


def document_list(c):  # Guía rápida
    c.line(
        [(14, 2), (6, 2)]
        + arc(6, 4, 2, 270, 180, 8)
        + [(4, 20)]
        + arc(6, 20, 2, 180, 90, 8)
        + [(18, 22)]
        + arc(18, 20, 2, 90, 0, 8)
        + [(20, 8), (14, 2)]
    )
    c.line([(14, 2), (14, 8), (20, 8)])
    for y in (12, 15.5, 19):
        c.line([(8, y), (16, y)])


def question(c):  # Preguntas frecuentes
    c.line(circle(12, 11, 8.5))
    c.line([(7, 18.5), (5, 21.5), (9.5, 19.5)])
    c.text((10.3, 6.5), "?", size=8)


def headset(c):  # Soporte
    c.line(arc(12, 13, 8, 180, 360, 48))
    c.line(rrect(2.5, 12.5, 4.5, 8, 1.5), closed=True)
    c.line(rrect(17, 12.5, 4.5, 8, 1.5), closed=True)
    c.line([(19.5, 20.5), (19.5, 22)])
    c.line([(16.5, 22), (19.5, 22)])


def help(c):  # Ayuda en la barra lateral
    c.line(circle(12, 12, 9))
    c.text((10.3, 7), "?", size=8)


def menu(c):  # Hamburguesa de la barra lateral
    for y in (6, 12, 18):
        c.line([(3, y), (21, y)])


def undo(c):  # Flecha de regreso
    c.line([(4, 11), (11, 4), (18, 11)])
    c.line([(4, 11), (11, 18), (18, 11)])
    c.line([(11, 4), (11, 18)])


def key(c):  # Icono de contraseña
    c.line(circle(8, 9, 4.5))
    c.line([(11, 12), (21, 21)])
    c.line([(17, 17), (19, 15)])
    c.line([(19, 19), (21, 17)])


def warning_triangle(c):  # Aviso de eliminación
    c.line([(12, 3), (22, 20), (2, 20)], closed=True)
    c.line([(12, 9), (12, 14.5)])
    c.line([(12, 17), (12.1, 17)])


ICONS = {
    "home": home,
    "user_plus": user_plus,
    "user": user_solid,
    "refresh": refresh,
    "search": search,
    "clock_plus": clock_plus,
    "pencil": pencil,
    "history": history,
    "trash": trash,
    "logout": logout,
    "calendar": calendar,
    "calendar_up": calendar_up,
    "calendar_down": calendar_down,
    "timer": timer,
    "clipboard_check": clipboard_check,
    "file_excel": file_excel,
    "file_pdf": file_pdf,
    "check": check,
    "chevron_down": chevron_down,
    "chevron_left": chevron_left,
    "chevron_right": chevron_right,
    "document_list": document_list,
    "question": question,
    "headset": headset,
    "help": help,
    "menu": menu,
    "undo": undo,
    "key": key,
    "warning_triangle": warning_triangle,
}


def main():
    out_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join("assets", "icons")
    color = sys.argv[2] if len(sys.argv) > 2 else "#262626"
    os.makedirs(out_dir, exist_ok=True)
    for name, fn in ICONS.items():
        c = Canvas(color)
        fn(c)
        c.result().save(os.path.join(out_dir, f"{name}.png"))
    print(f"{len(ICONS)} iconos generados en {out_dir}")


if __name__ == "__main__":
    main()
