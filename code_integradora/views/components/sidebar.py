"""Barra lateral de navegación."""
import customtkinter as ctk
from views.theme import COLORES, FUENTES

class BarraLateral(ctk.CTkFrame):
    def __init__(self, master, on_navigate, on_logout):
        super().__init__(master, width=200, corner_radius=0, fg_color=COLORES["rojo"])
        self.pack_propagate(False)
        self.on_navigate = on_navigate
        self.on_logout = on_logout
        self.botones = {}

        card = ctk.CTkFrame(self, fg_color=COLORES["blanco"], corner_radius=10)
        card.pack(fill="x", padx=10, pady=(12, 10))
        row = ctk.CTkFrame(card, fg_color="transparent")
        row.pack(fill="x", padx=8, pady=(8,4))
        try:
            import os
            from PIL import Image
            assets = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "assets")
            logo_path = next((os.path.join(assets, n) for n in ("logo.jpg","logo.jpeg","logo.png") if os.path.exists(os.path.join(assets, n))), None)
            if logo_path:
                img = Image.open(logo_path)
                self._logo = ctk.CTkImage(light_image=img, dark_image=img, size=(28,28))
                ctk.CTkLabel(row, image=self._logo, text="").pack(side="left", padx=(0,6))
        except Exception:
            pass
        ctk.CTkLabel(row, text="Sistema CADI", font=("Segoe UI", 12, "bold"), text_color=COLORES["texto"]).pack(side="left", anchor="w")
        ctk.CTkLabel(card, text="Control de asistencia", font=("Segoe UI", 9), text_color=COLORES["texto_secundario"]).pack(padx=8, anchor="w")
        ctk.CTkLabel(card, text="Secundaria", font=("Segoe UI", 9), text_color=COLORES["texto_secundario"]).pack(padx=8, pady=(0,8), anchor="w")

        self._btn_simple("  ⌂  Menú principal", "menu", pady=(0,8))

        ctk.CTkLabel(self, text="PERSONAL", font=FUENTES["menu_small"], text_color=COLORES["blanco"]).pack(anchor="w", padx=14, pady=(4,2))
        self._btn_simple("  👤  Registrar", "p_reg")
        self._btn_simple("  ✎  Actualizar", "p_act")
        self._btn_simple("  🔍  Consultar", "p_con")

        ctk.CTkLabel(self, text="CHECADOS", font=FUENTES["menu_small"], text_color=COLORES["blanco"]).pack(anchor="w", padx=14, pady=(10,2))
        self._btn_simple("  🕘  Registrar", "c_reg")
        self._btn_simple("  ✎  Actualizar", "c_act")
        self._btn_simple("  📋  Historial", "c_hist")
        self._btn_simple("  🗑  Eliminar", "c_del")

        bottom = ctk.CTkFrame(self, fg_color="transparent")
        bottom.pack(side="bottom", fill="x", padx=10, pady=12)
        ctk.CTkButton(bottom, text="  ↪  Cerrar sesión", command=self.on_logout,
                      fg_color=COLORES["blanco"], text_color=COLORES["texto"],
                      hover_color="#F3F4F6", corner_radius=8, height=36, anchor="w").pack(fill="x")

    def _btn_simple(self, text, key, pady=2):
        b = ctk.CTkButton(self, text=text, command=lambda k=key: self.on_navigate(k),
                          fg_color=COLORES["blanco"], text_color=COLORES["texto"],
                          hover_color="#F9FAFB", corner_radius=8, height=34, anchor="w", font=FUENTES["menu"])
        b.pack(fill="x", padx=10, pady=pady)
        self.botones[key] = b

    def set_active(self, key):
        for k, b in self.botones.items():
            if k == key:
                b.configure(fg_color=COLORES["activo_menu"], text_color=COLORES["texto"])
            else:
                b.configure(fg_color=COLORES["blanco"], text_color=COLORES["texto"])


