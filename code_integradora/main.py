import customtkinter as ctk
import os, sys
# ensure local imports work when run from code_integradora
sys.path.insert(0, os.path.dirname(__file__))

from views.theme import COLORES, FUENTES
from views.components.ui import tarjeta, boton_primario, entrada, etiqueta
from views.components.sidebar import BarraLateral
from views.pages import MenuPrincipal, RegistrarPersonal, RegistrarChecado, TablaPage
import data_store

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Sistema CADI - Control de asistencia")
        self.geometry("1200x760")
        self.minsize(1000, 680)
        self.configure(fg_color=COLORES["fondo"])
        data_store.init_db()
        self.current_user = None
        self.container = ctk.CTkFrame(self, fg_color=COLORES["fondo"])
        self.container.pack(fill="both", expand=True)
        self.show_login()

    def clear(self):
        for w in self.container.winfo_children():
            w.destroy()

    def show_login(self):
        self.clear()
        self.current_user = None
        wrap = ctk.CTkFrame(self.container, fg_color=COLORES["fondo"])
        wrap.pack(expand=True)
        card = tarjeta(wrap, width=480, height=560)
        card.pack(padx=20, pady=20)
        card.pack_propagate(False)
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=28, pady=24)
        # logo arriba a la izquierda
        try:
            from PIL import Image
            logo_path = os.path.join(os.path.dirname(__file__), "assets", "logo.png")
            if os.path.exists(logo_path):
                img = Image.open(logo_path)
                self._login_logo = ctk.CTkImage(light_image=img, dark_image=img, size=(44,44))
                ctk.CTkLabel(inner, image=self._login_logo, text="").pack(anchor="w")
            else:
                ctk.CTkLabel(inner, text="Sistema CADI", font=("Segoe UI",13,"bold"), text_color=COLORES["texto"]).pack(anchor="w")
        except Exception:
            ctk.CTkLabel(inner, text="Sistema CADI", font=("Segoe UI",13,"bold"), text_color=COLORES["texto"]).pack(anchor="w")
        ctk.CTkLabel(inner, text="Iniciar sesión", font=("Segoe UI",26,"bold"), text_color=COLORES["texto"]).pack(anchor="w", pady=(10,0))
        ctk.CTkLabel(inner, text="Ingresa tu número de empleado y contraseña para continuar.",
                     font=FUENTES["subtitulo"], text_color=COLORES["texto_secundario"], wraplength=380, justify="left").pack(anchor="w", pady=(2,16))
        etiqueta(inner, "👤  Número de empleado", bold=True).pack(anchor="w")
        self.login_user = entrada(inner, placeholder="Ej. 0001")
        self.login_user.pack(fill="x", pady=(2,10))
        etiqueta(inner, "🔑  Contraseña", bold=True).pack(anchor="w")
        self.login_pass = entrada(inner, placeholder="Contraseña", show="•")
        self.login_pass.pack(fill="x", pady=(2,16))
        boton_primario(inner, "Iniciar sesión", command=self.do_login).pack(fill="x")
        self.login_msg = ctk.CTkLabel(inner, text="", text_color=COLORES["pill_rojo_texto"], font=FUENTES["texto"])
        self.login_msg.pack(anchor="w", pady=(8,0))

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
        if page_key == "menu":
            MenuPrincipal(shell, self).pack(fill="both", expand=True)
            return
        # internal layout with sidebar
        layout = ctk.CTkFrame(shell, fg_color=COLORES["fondo"])
        layout.pack(fill="both", expand=True)
        self.sidebar = BarraLateral(layout, self.show_page, self.logout)
        self.sidebar.pack(side="left", fill="y")
        self.content = ctk.CTkFrame(layout, fg_color=COLORES["fondo"])
        self.content.pack(side="left", fill="both", expand=True)
        self.render_page(page_key)

    def render_page(self, key):
        for w in self.content.winfo_children(): w.destroy()
        self.sidebar.set_active(key)
        pages = {
            "p_reg": lambda: RegistrarPersonal(self.content, self),
            "p_act": lambda: TablaPage(self.content, self, "Actualizar personal", "Busca un empleado y actualiza sus datos", modo="actualizar"),
            "p_con": lambda: TablaPage(self.content, self, "Consultar personal", "Consulta los empleados registrados", modo="consultar"),
            "c_reg": lambda: RegistrarChecado(self.content, self),
            "c_act": lambda: TablaPage(self.content, self, "Actualizar checado", "Selecciona un checado por ID para gestionarlo", modo="c_act"),
            "c_hist": lambda: TablaPage(self.content, self, "Historial de checados", "Consulta el historial de entradas y salidas", modo="historial"),
            "c_del": lambda: TablaPage(self.content, self, "Eliminar checado", "Selecciona un checado (ID) y elimínalo del historial vigente", modo="c_del"),
        }
        view = pages.get(key, lambda: RegistrarChecado(self.content, self))()
        view.pack(fill="both", expand=True)

    def show_page(self, key):
        if key == "menu":
            self.show_main_shell("menu")
        else:
            # if currently in menu-only view, rebuild shell
            if not hasattr(self, 'content') or not self.content.winfo_exists():
                self.show_main_shell(key)
            else:
                self.render_page(key)

    def logout(self):
        self.show_login()

if __name__ == "__main__":
    app = App()
    app.mainloop()




