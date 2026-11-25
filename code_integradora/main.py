import customtkinter as ctk
import tkinter
import os
import sys

# ensure local imports work when run from code_integradora
sys.path.insert(0, os.path.dirname(__file__))

from PIL import Image

from views.theme import COLORES, FUENTES
from views.components.ui import (
    tarjeta,
    boton_primario,
    campo_con_icono,
    icono,
)
from views.components.sidebar import BarraLateral
from views.pages import (
    MenuPrincipal,
    RegistrarPersonal,
    RegistrarChecado,
    TablaPage,
    ConsultarPersonal,
    ActualizarPersonal,
    ModificarChecado,
    HistorialChecados,
    EliminarChecado,
)
from views.ayuda import CentroAyuda
from models import data_store
from controllers.camara_controller import CamaraController

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")
# El mockup está medido a 1280x800: evita que la escala de Windows lo agrande.
ctk.set_widget_scaling(1.0)
ctk.set_window_scaling(1.0)


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        # CTk multiplica la escala configurada por el DPI de Windows (125/150 %).
        # Se compensa para que 1 unidad del mockup = 1 píxel real.
        try:
            dpi = ctk.ScalingTracker.window_dpi_scaling_dict.get(self, 1.0)
            if dpi and abs(dpi - 1.0) > 1e-6:
                ctk.set_widget_scaling(1.0 / dpi)
                ctk.set_window_scaling(1.0 / dpi)
        except Exception:
            pass
        # CTk deja maxsize fijado al cambiar la escala: se libera para poder
        # aplicar los 1280x800 del diseño.
        tkinter.Tk.maxsize(self, 1000000, 1000000)
        self.title("Sistema CADI - Control de asistencia")
        # Tamaño del mockup, centrado en pantalla; se puede maximizar después.
        ancho, alto = 1280, 800
        x = max(0, (self.winfo_screenwidth() - ancho) // 2)
        y = max(0, (self.winfo_screenheight() - alto) // 2)
        self.geometry(f"{ancho}x{alto}+{x}+{y}")
        self.minsize(1100, 700)
        self.resizable(True, True)
        self.configure(fg_color=COLORES["fondo"])
        # La X debe liberar la ventana aunque haya pendientes `after` de la UI.
        self.protocol("WM_DELETE_WINDOW", self.cerrar_aplicacion)
        data_store.init_db()
        self.camara = CamaraController()
        self.current_user = None
        self.container = ctk.CTkFrame(self, fg_color=COLORES["fondo"])
        self.container.pack(fill="both", expand=True)
        self.show_login()
        # CustomTkinter revierte state("zoomed") si se aplica dentro de
        # __init__; se programa después de que termine de configurarse.
        self.after(200, self._maximizar)

    def _maximizar(self):
        if self.winfo_exists():
            self.state("zoomed")

    def cerrar_aplicacion(self):
        """Cierre limpio: BD y cámara no guardan handles persistentes."""
        self.destroy()

    def clear(self):
        for w in self.container.winfo_children():
            w.destroy()

    def show_login(self):
        self.clear()
        self.current_user = None
        wrap = ctk.CTkFrame(self.container, fg_color=COLORES["fondo"])
        wrap.pack(fill="both", expand=True)

        card = tarjeta(wrap, width=394, height=580)
        card.place(relx=0.5, rely=0.5, anchor="center")
        card.pack_propagate(False)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=40, pady=40)

        # Área de logo 322x179; la imagen mide ~168 px de alto.
        logo_area = ctk.CTkFrame(inner, fg_color="transparent", width=314, height=170)
        logo_area.pack(pady=(0, 22))
        logo_area.pack_propagate(False)
        try:
            assets = os.path.join(os.path.dirname(__file__), "assets")
            ruta = next(
                (
                    os.path.join(assets, n)
                    for n in ("logo.png", "logo.jpg", "logo.jpeg")
                    if os.path.exists(os.path.join(assets, n))
                ),
                None,
            )
            if ruta:
                img = Image.open(ruta).convert("RGBA")
                alto = 168
                ancho = min(314, round(img.width * alto / img.height))
                self._login_logo = ctk.CTkImage(
                    light_image=img, dark_image=img, size=(ancho, alto)
                )
                ctk.CTkLabel(logo_area, image=self._login_logo, text="").pack(
                    expand=True
                )
            else:
                ctk.CTkLabel(
                    logo_area,
                    text="Sistema CADI",
                    font=FUENTES["titulo"],
                    text_color=COLORES["texto"],
                ).pack(expand=True)
        except Exception:
            ctk.CTkLabel(
                logo_area,
                text="Sistema CADI",
                font=FUENTES["titulo"],
                text_color=COLORES["texto"],
            ).pack(expand=True)

        ctk.CTkLabel(
            inner,
            text="Iniciar sesión",
            font=FUENTES["titulo"],
            text_color=COLORES["texto"],
        ).pack(anchor="w")
        ctk.CTkLabel(
            inner,
            text="Ingresa tu número de empleado y contraseña para continuar.",
            font=FUENTES["subtitulo"],
            text_color=COLORES["texto_secundario"],
            wraplength=314,
            justify="left",
            anchor="w",
        ).pack(anchor="w", pady=(6, 11))

        ctk.CTkLabel(
            inner,
            text="Número de empleado",
            font=FUENTES["label"],
            text_color=COLORES["texto"],
            anchor="w",
        ).pack(anchor="w")
        caja_user, self.login_user = campo_con_icono(
            inner, "user", "Ej. 0001", ancho=314
        )
        caja_user.pack(pady=(6, 18))
        self.login_user.bind("<Return>", lambda e: self.do_login())

        ctk.CTkLabel(
            inner,
            text="Contraseña",
            font=FUENTES["label"],
            text_color=COLORES["texto"],
            anchor="w",
        ).pack(anchor="w")
        caja_pass, self.login_pass = campo_con_icono(
            inner,
            "key",
            "••••••••",
            ancho=314,
            show="•",
            placeholder_text_color=COLORES["texto"],
        )
        caja_pass.pack(pady=(6, 19))
        self.login_pass.bind("<Return>", lambda e: self.do_login())

        boton_primario(inner, "Iniciar sesión", command=self.do_login, height=44).pack(
            fill="x"
        )
        self.login_msg = ctk.CTkLabel(
            inner,
            text="",
            font=FUENTES["texto"],
            text_color=COLORES["obligatorio"],
            wraplength=314,
            height=32,
            justify="left",
        )
        self.login_msg.pack(anchor="w", pady=(8, 0))
        self.login_msg.pack_propagate(False)

    def do_login(self):
        # Evita un segundo envío (Enter doble / doble clic) cuando la vista
        # de login ya fue destruida al entrar al menú.
        if self.current_user is not None:
            return
        u = self.login_user.get().strip()
        p = self.login_pass.get().strip()
        if not u or not p:
            self.login_msg.configure(text="Ingresa usuario y contraseña.")
            return
        user = data_store.verify_login(u, p)
        if user:
            self.current_user = user
            self.show_main_shell("menu")
        else:
            self.login_msg.configure(
                text="Credenciales incorrectas. (demo: No. 1 / admin o 1234)"
            )

    def show_main_shell(self, page_key):
        self.clear()
        shell = ctk.CTkFrame(self.container, fg_color=COLORES["fondo"])
        shell.pack(fill="both", expand=True)
        if page_key in ("menu", "ayuda"):
            vista = (
                CentroAyuda(shell, self)
                if page_key == "ayuda"
                else MenuPrincipal(shell, self)
            )
            vista.pack(fill="both", expand=True)
            return

        layout = ctk.CTkFrame(shell, fg_color=COLORES["fondo"])
        layout.pack(fill="both", expand=True)
        self.sidebar = BarraLateral(layout, self.show_page, self.logout)
        self.sidebar.pack(side="left", fill="y")
        self.page_area = ctk.CTkFrame(layout, fg_color=COLORES["fondo"])
        self.page_area.pack(side="left", fill="both", expand=True)
        self.render_page(page_key)

    def render_page(self, key):
        for w in self.page_area.winfo_children():
            w.destroy()
        self.sidebar.set_active(key)
        pages = {
            "p_reg": lambda: RegistrarPersonal(self.page_area, self),
            "p_act": lambda: ActualizarPersonal(self.page_area, self),
            "p_con": lambda: ConsultarPersonal(self.page_area, self),
            "c_reg": lambda: RegistrarChecado(self.page_area, self),
            "c_act": lambda: ModificarChecado(self.page_area, self),
            "c_hist": lambda: HistorialChecados(self.page_area, self),
            "c_del": lambda: EliminarChecado(self.page_area, self),
        }
        view = pages.get(key, lambda: RegistrarChecado(self.page_area, self))()
        view.pack(fill="both", expand=True)

    def show_page(self, key):
        if key in ("menu", "ayuda"):
            self.show_main_shell(key)
        elif not hasattr(self, "page_area") or not self.page_area.winfo_exists():
            self.show_main_shell(key)
        else:
            self.render_page(key)

    def logout(self):
        self.show_login()


if __name__ == "__main__":
    app = App()
    app.mainloop()
