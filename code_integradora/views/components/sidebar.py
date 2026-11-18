"""Barra lateral de navegación."""
import os
import customtkinter as ctk
from PIL import Image
from views.theme import COLORES, FUENTES
from views.components.ui import icono


class BarraLateral(ctk.CTkFrame):
    def __init__(self, master, on_navigate, on_logout):
        super().__init__(master, width=197, corner_radius=0, fg_color=COLORES["rojo"])
        self.pack_propagate(False)
        self.on_navigate = on_navigate
        self.on_logout = on_logout
        self.botones = {}

        # Cabecera: logo circular + dos líneas de texto.
        card = ctk.CTkFrame(self, fg_color=COLORES["blanco"], corner_radius=8)
        card.pack(fill="x", padx=15, pady=(14, 12))
        fila = ctk.CTkFrame(card, fg_color="transparent")
        fila.pack(fill="x", padx=10, pady=10)
        try:
            assets = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "assets")
            logo_path = next((os.path.join(assets, n)
                              for n in ("logo.jpg", "logo.jpeg", "logo.png")
                              if os.path.exists(os.path.join(assets, n))), None)
            if logo_path:
                img = Image.open(logo_path)
                self._logo = ctk.CTkImage(light_image=img, dark_image=img, size=(34, 34))
                ctk.CTkLabel(fila, image=self._logo, text="").pack(side="left", padx=(0, 8))
        except Exception:
            pass
        textos = ctk.CTkFrame(fila, fg_color="transparent")
        textos.pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(textos, text="Control de asistencia", font=("Segoe UI", 11, "bold"),
                     text_color=COLORES["texto"], anchor="w").pack(fill="x")
        ctk.CTkLabel(textos, text="Secundaria", font=("Segoe UI", 10),
                     text_color=COLORES["texto_secundario"], anchor="w").pack(fill="x")

        self._btn("  Menú principal", "menu", "casa", pady=(0, 10))

        ctk.CTkLabel(self, text="P E R S O N A L", font=FUENTES["menu_small"],
                     text_color=COLORES["blanco"]).pack(anchor="w", padx=15, pady=(2, 4))
        self._btn("  Registrar", "p_reg", "persona")
        self._btn("  Actualizar", "p_act", "refrescar")
        self._btn("  Consultar", "p_con", "lupa")

        ctk.CTkLabel(self, text="C H E C A D O S", font=FUENTES["menu_small"],
                     text_color=COLORES["blanco"]).pack(anchor="w", padx=15, pady=(12, 4))
        self._btn("  Registrar", "c_reg", "reloj")
        self._btn("  Actualizar", "c_act", "lapiz")
        self._btn("  Historial", "c_hist", "hoja")
        self._btn("  Eliminar", "c_del", "basura")

        bottom = ctk.CTkFrame(self, fg_color="transparent")
        bottom.pack(side="bottom", fill="x", padx=15, pady=14)
        ctk.CTkButton(bottom, text="  Cerrar sesión", image=icono("salida"),
                      compound="left", command=self.on_logout,
                      fg_color=COLORES["blanco"], text_color=COLORES["texto"],
                      hover_color="#F3F4F6", corner_radius=6, height=34,
                      anchor="w", font=FUENTES["menu"]).pack(fill="x")

    def _btn(self, text, key, nombre_icono, pady=2):
        b = ctk.CTkButton(
            self, text=text, image=icono(nombre_icono), compound="left",
            command=lambda k=key: self.on_navigate(k),
            fg_color=COLORES["blanco"], text_color=COLORES["texto"],
            hover_color="#F3F4F6", corner_radius=6, height=32,
            anchor="w", font=FUENTES["menu"])
        b.pack(fill="x", padx=15, pady=pady)
        self.botones[key] = b

    def set_active(self, key):
        for k, b in self.botones.items():
            if k == key:
                b.configure(fg_color=COLORES["activo_menu"], text_color=COLORES["texto"])
            else:
                b.configure(fg_color=COLORES["blanco"], text_color=COLORES["texto"])
