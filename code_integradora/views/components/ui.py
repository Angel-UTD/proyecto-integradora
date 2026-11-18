"""Componentes reutilizables UI (CustomTkinter)."""
import customtkinter as ctk
from PIL import Image, ImageDraw
from views.theme import COLORES, FUENTES

_ICONOS = {}


def icono(nombre, size=16, color="#262626"):
    """Iconos lineales dibujados con PIL (sin archivos ni dependencias extra)."""
    clave = (nombre, size, color)
    if clave in _ICONOS:
        return _ICONOS[clave]

    s = size * 3
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    w = max(2, int(s / 14))
    m = s * 0.17

    if nombre == "persona":
        r = s * 0.13
        cx, cy = s / 2, s * 0.34
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=color, width=w)
        d.arc([m, s * 0.52, s - m, s * 1.08], 0, 180, fill=color, width=w)
    elif nombre == "lupa":
        cx, cy, r = s * 0.42, s * 0.42, s * 0.22
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=color, width=w)
        d.line([cx + r * 0.7, cy + r * 0.7, s * 0.86, s * 0.86], fill=color, width=w + 1)
    elif nombre.startswith("calendario"):
        d.rectangle([m, s * 0.26, s - m, s - m], outline=color, width=w)
        d.line([m, s * 0.44, s - m, s * 0.44], fill=color, width=w)
        for x in (s * 0.35, s * 0.65):
            d.line([x, m * 0.75, x, s * 0.4], fill=color, width=w)
        if nombre == "calendario_arriba":
            d.polygon([(s * 0.72, s * 0.38), (s * 0.84, s * 0.16),
                       (s * 0.96, s * 0.38)], fill=color)
        elif nombre == "calendario_abajo":
            d.polygon([(s * 0.72, s * 0.22), (s * 0.84, s * 0.44),
                       (s * 0.96, s * 0.22)], fill=color)
    elif nombre == "reloj":
        d.ellipse([m, m, s - m, s - m], outline=color, width=w)
        d.line([s / 2, s / 2, s / 2, s * 0.32], fill=color, width=w)
        d.line([s / 2, s / 2, s * 0.68, s / 2], fill=color, width=w)
    elif nombre == "lapiz":
        d.line([s * 0.22, s * 0.82, s * 0.74, s * 0.24], fill=color, width=w + 1)
        d.line([s * 0.74, s * 0.24, s * 0.85, s * 0.15], fill=color, width=w)
        d.line([s * 0.15, s * 0.9, s * 0.22, s * 0.82], fill=color, width=w)
    elif nombre == "check":
        d.line([m, s * 0.55, s * 0.42, s * 0.76], fill=color, width=w + 1)
        d.line([s * 0.42, s * 0.76, s - m, m * 1.15], fill=color, width=w + 1)
    elif nombre == "portapapeles":
        d.rectangle([m * 1.25, s * 0.26, s - m * 1.25, s - m], outline=color, width=w)
        d.rectangle([s * 0.38, m * 0.45, s * 0.62, s * 0.32], outline=color, width=w)
    elif nombre in ("excel", "hoja"):
        d.rectangle([m, m * 1.2, s - m, s - m * 1.2], outline=color, width=w)
        if nombre == "excel":
            d.line([s * 0.35, s * 0.38, s * 0.65, s * 0.62], fill=color, width=w)
            d.line([s * 0.65, s * 0.38, s * 0.35, s * 0.62], fill=color, width=w)
        else:
            for y in (s * 0.42, s * 0.56, s * 0.7):
                d.line([s * 0.32, y, s * 0.68, y], fill=color, width=w)
    elif nombre == "flecha_izq":
        d.line([s * 0.82, s / 2, m, s / 2], fill=color, width=w + 1)
        d.line([m, s / 2, s * 0.38, s * 0.3], fill=color, width=w)
        d.line([m, s / 2, s * 0.38, s * 0.7], fill=color, width=w)
    elif nombre == "flecha_der":
        d.line([m, s / 2, s * 0.82, s / 2], fill=color, width=w + 1)
        d.line([s * 0.82, s / 2, s * 0.62, s * 0.3], fill=color, width=w)
        d.line([s * 0.82, s / 2, s * 0.62, s * 0.7], fill=color, width=w)
    elif nombre == "casa":
        d.line([m, s * 0.48, s / 2, m * 1.1, s - m, s * 0.48], fill=color, width=w)
        d.rectangle([s * 0.28, s * 0.48, s * 0.72, s - m], outline=color, width=w)
    elif nombre == "refrescar":
        d.arc([m, m, s - m, s - m], 40, 320, fill=color, width=w)
        d.line([s * 0.74, m * 1.05, s * 0.88, s * 0.32], fill=color, width=w)
        d.line([s * 0.74, m * 1.05, s * 0.6, s * 0.28], fill=color, width=w)
    elif nombre == "basura":
        d.rectangle([s * 0.28, s * 0.34, s * 0.72, s - m], outline=color, width=w)
        d.line([m, s * 0.34, s - m, s * 0.34], fill=color, width=w)
        d.line([s * 0.42, m, s * 0.58, m], fill=color, width=w)
    elif nombre == "salida":
        d.line([s * 0.25, s / 2, s * 0.72, s / 2], fill=color, width=w + 1)
        d.line([s * 0.72, s / 2, s * 0.55, s * 0.34], fill=color, width=w)
        d.line([s * 0.72, s / 2, s * 0.55, s * 0.66], fill=color, width=w)
        d.line([s * 0.82, m, s * 0.82, s - m], fill=color, width=w)
    else:
        d.ellipse([m, m, s - m, s - m], outline=color, width=w)

    img = img.resize((size, size), Image.Resampling.LANCZOS)
    resultado = ctk.CTkImage(light_image=img, dark_image=img, size=(size, size))
    _ICONOS[clave] = resultado
    return resultado


def tarjeta(parent, **kwargs):
    return ctk.CTkFrame(parent, fg_color=COLORES["blanco"], border_width=1,
                        border_color=COLORES["borde_tarjeta"], corner_radius=8, **kwargs)


def tarjeta_filtros(parent, **kwargs):
    return ctk.CTkFrame(parent, fg_color=COLORES["blanco"], border_width=1,
                        border_color=COLORES["borde_suave"], corner_radius=8, **kwargs)


def boton_primario(parent, text, command=None, **kwargs):
    params = dict(fg_color=COLORES["amarillo"], hover_color=COLORES["amarillo_hover"],
                  text_color="#000000", font=FUENTES["boton"], corner_radius=6, height=40)
    params.update(kwargs)
    return ctk.CTkButton(parent, text=text, command=command, **params)


def boton_secundario(parent, text, command=None, **kwargs):
    params = dict(fg_color=COLORES["blanco"], hover_color="#F3F4F6",
                  text_color=COLORES["texto"], border_width=1, border_color=COLORES["borde_input"],
                  font=FUENTES["boton"], corner_radius=6, height=40)
    params.update(kwargs)
    return ctk.CTkButton(parent, text=text, command=command, **params)


def boton_con_icono(parent, text, nombre_icono, command=None, primario=True, **kwargs):
    fabrica = boton_primario if primario else boton_secundario
    return fabrica(parent, text=f"  {text}", image=icono(nombre_icono), compound="left",
                   command=command, **kwargs)


def boton_excel(parent, command=None, text="Generar Archivo EXCEL", width=210):
    return boton_con_icono(parent, text, "excel", command, height=36, width=width)


def campo_con_icono(parent, nombre_icono, placeholder="", ancho=220, **kwargs):
    """Devuelve (marco, entry) para colocar un input con icono a la izquierda."""
    marco = ctk.CTkFrame(parent, fg_color="transparent", width=ancho)
    ctk.CTkLabel(marco, image=icono(nombre_icono), text="").pack(side="left", padx=(8, 2))
    entry = ctk.CTkEntry(marco, placeholder_text=placeholder, fg_color=COLORES["blanco"],
                         border_color=COLORES["borde_input"], text_color=COLORES["texto"],
                         placeholder_text_color=COLORES["texto_secundario"],
                         corner_radius=6, height=34, **kwargs)
    entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
    return marco, entry


def entrada(parent, placeholder="", show=None, **kwargs):
    params = dict(fg_color=COLORES["blanco"], border_color=COLORES["borde_input"],
                  text_color=COLORES["texto"],
                  placeholder_text_color=COLORES["texto_secundario"],
                  corner_radius=6, height=38)
    params.update(kwargs)
    return ctk.CTkEntry(parent, placeholder_text=placeholder, show=show, **params)


def etiqueta(parent, text, bold=False, secundario=False, **kwargs):
    font = FUENTES["label_bold"] if bold else FUENTES["label"]
    color = COLORES["texto_secundario"] if secundario else COLORES["texto"]
    return ctk.CTkLabel(parent, text=text, font=font, text_color=color, **kwargs)


def titulo_pagina(parent, titulo, subtitulo):
    ctk.CTkLabel(parent, text=titulo, font=FUENTES["seccion"], text_color=COLORES["texto"]).pack(anchor="w")
    ctk.CTkLabel(parent, text=subtitulo, font=FUENTES["subtitulo"],
                 text_color=COLORES["texto_secundario"]).pack(anchor="w", pady=(0, 12))


def pill(parent, text, bg, fg):
    return ctk.CTkLabel(parent, text=f"  {text}  ", fg_color=bg, text_color=fg,
                        corner_radius=12, font=("Segoe UI", 10, "bold"))
