import customtkinter as ctk
import tkinter
import os, sys
# ensure local imports work when run from code_integradora
sys.path.insert(0, os.path.dirname(__file__))

from views.theme import COLORES, FUENTES
from views.components.ui import tarjeta, boton_primario, entrada, etiqueta
from views.components.sidebar import BarraLateral
from views.pages import (
    MenuPrincipal, RegistrarPersonal, RegistrarChecado, TablaPage,
    ConsultarPersonal, ActualizarPersonal, ModificarChecado, HistorialChecados,
)
from views.ayuda import CentroAyuda
import data_store

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Sistema CADI - Control de asistencia")
        self.after(0, lambda: self.state("zoomed"))  # maximizar ventana al iniciar
        self.geometry("1200x760")
        self.minsize(1000, 680)
        self.configure(fg_color=COLORES["fondo"])
        data_store.init_db()
        self.current_user = None
        self.container = ctk.CTkFrame(self, fg_color=COLORES["fondo"])
        self.container.pack(fill="both", expand=True)
        self.show_login()
        # Obtiene el tamaño de la pantalla
        _tmp = tkinter.Tk()
        _tmp.withdraw()
        WINDOW = (_tmp.winfo_screenwidth(), _tmp.winfo_screenheight())
        _tmp.destroy()
        del _tmp
        self.attributes("-fullscreen", True)
        self.bind("<F11>", lambda event: self.attributes("-fullscreen", not self.attributes("-fullscreen")))
        self.bind("<Escape>", lambda event: self.attributes("-fullscreen", False))


    def clear(self):
        for w in self.container.winfo_children():
            w.destroy()

    def show_login(self):
        self.clear()
        self.current_user = None
        wrap = ctk.CTkFrame(self.container, fg_color=COLORES["fondo"])
        wrap.pack(expand=True)
        card = tarjeta(wrap, width=460, height=540)
        card.pack(padx=20, pady=20)
        card.pack_propagate(False)
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=32, pady=24)
        # logo centrado
        try:
            from PIL import Image
            assets = os.path.join(os.path.dirname(__file__), "assets")
            logo_path = next((os.path.join(assets, n) for n in ("logo.jpg","logo.jpeg","logo.png") if os.path.exists(os.path.join(assets, n))), None)
            if logo_path:
                img = Image.open(logo_path)
                self._login_logo = ctk.CTkImage(light_image=img, dark_image=img, size=(180,180))
                ctk.CTkLabel(inner, image=self._login_logo, text="").pack(anchor="center", pady=(0,6))
            else:
                ctk.CTkLabel(inner, text="Sistema CADI", font=("Segoe UI",13,"bold"), text_color=COLORES["texto"]).pack(anchor="center")
        except Exception:
            ctk.CTkLabel(inner, text="Sistema CADI", font=("Segoe UI",13,"bold"), text_color=COLORES["texto"]).pack(anchor="center")
        ctk.CTkLabel(inner, text="Iniciar sesión", font=("Segoe UI",26,"bold"), text_color=COLORES["texto"]).pack(anchor="w", pady=(6,0))
        ctk.CTkLabel(inner, text="Ingresa tu número de empleado y contraseña para continuar.",
                     font=FUENTES["subtitulo"], text_color=COLORES["texto_secundario"], wraplength=360, justify="left").pack(anchor="w", pady=(2,14))
        etiqueta(inner, "Número de empleado", bold=True).pack(anchor="w")
        self.login_user = entrada(inner, placeholder="Ej. 0001")
        self.login_user.pack(fill="x", pady=(4,10))
        etiqueta(inner, "Contraseña", bold=True).pack(anchor="w")
        self.login_pass = entrada(inner, placeholder="Contraseña", show="•")
        self.login_pass.pack(fill="x", pady=(4,18))
        boton_primario(inner, "Iniciar sesión", command=self.do_login, height=44).pack(fill="x", pady=(0,4))
        self.login_msg = ctk.CTkLabel(inner, text="", text_color=COLORES["pill_rojo_texto"], font=FUENTES["texto"])
        self.login_msg.pack(anchor="w", pady=(6,0))
        

    def do_login(self):
        u = self.login_user.get().strip(); p = self.login_pass.get().strip()
        if not u or not p:
            self.login_msg.configure(text="Ingresa usuario y contraseña."); return
        user = data_store.verify_login(u,p)
        if user:
            self.current_user = user
            self.show_main_shell("menu")
        else:
            self.login_msg.configure(text="Credenciales incorrectas. (demo: No. 1 / admin o 1234)")

    def show_main_shell(self, page_key):
        self.clear()
        shell = ctk.CTkFrame(self.container, fg_color=COLORES["fondo"])
        shell.pack(fill="both", expand=True)
        if page_key in ("menu", "ayuda"):
            vista = CentroAyuda(shell, self) if page_key == "ayuda" else MenuPrincipal(shell, self)
            vista.pack(fill="both", expand=True)
            return
        # internal layout with sidebar
        layout = ctk.CTkFrame(shell, fg_color=COLORES["fondo"])
        layout.pack(fill="both", expand=True)
        self.sidebar = BarraLateral(layout, self.show_page, self.logout)
        self.sidebar.pack(side="left", fill="y")
        self.page_area = ctk.CTkFrame(layout, fg_color=COLORES["fondo"])
        self.page_area.pack(side="left", fill="both", expand=True)
        self.render_page(page_key)

    def render_page(self, key):
        for w in self.page_area.winfo_children(): w.destroy()
        self.sidebar.set_active(key)
        pages = {
            "p_reg": lambda: RegistrarPersonal(self.page_area, self),
            "p_act": lambda: ActualizarPersonal(self.page_area, self),
            "p_con": lambda: ConsultarPersonal(self.page_area, self),
            "c_reg": lambda: RegistrarChecado(self.page_area, self),
            "c_act": lambda: ModificarChecado(self.page_area, self),
            "c_hist": lambda: HistorialChecados(self.page_area, self),
            "c_del": lambda: TablaPage(self.page_area, self, "Eliminar checado", "Selecciona un checado (ID) y elimínalo del historial vigente", modo="c_del"),
        }
        view = pages.get(key, lambda: RegistrarChecado(self.page_area, self))()
        view.pack(fill="both", expand=True)

    def show_page(self, key):
        if key in ("menu", "ayuda"):
            self.show_main_shell(key)
        else:
            # if currently in menu-only view, rebuild shell
            if not hasattr(self, 'page_area') or not self.page_area.winfo_exists():
                self.show_main_shell(key)
            else:
                self.render_page(key)

    def logout(self):
        self.show_login()

if __name__ == "__main__":
    app = App()
    app.mainloop()




