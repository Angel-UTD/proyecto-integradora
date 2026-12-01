"""Punto de entrada de la app CADI: crea controladores, vistas y navegación.

Ejecutar desde esta carpeta:

    python main.py

Si el intérprete actual no puede cargar Tkinter, el script se relanza solo con
un Python compatible (por ejemplo ``py -3.12``).
"""

import os
import subprocess
import sys

RELAUNCH_FLAG = "CADI_PYTHON_RELAUNCHED"


def _tkinter_disponible():
    """True si este intérprete puede cargar Tkinter/_tkinter."""
    try:
        import _tkinter  # noqa: F401
        import tkinter  # noqa: F401
    except (ImportError, OSError):
        return False
    return True


def _relanzar():
    """Vuelve a abrir este script con un Python que sí tenga Tkinter."""
    if os.environ.get(RELAUNCH_FLAG) == "1":
        return None
    candidatos = [
        ["py", "-3.12"],
        ["py", "-3.13"],
        ["py", "-3.11"],
        ["py", "-3.10"],
        ["python3.12"],
    ]
    for prefijo in candidatos:
        try:
            sonda = subprocess.run(
                prefijo + ["-c", "import tkinter, customtkinter"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=False,
            )
        except OSError:
            continue
        if sonda.returncode != 0:
            continue
        entorno = os.environ.copy()
        entorno[RELAUNCH_FLAG] = "1"
        comando = prefijo + [os.path.abspath(__file__), *sys.argv[1:]]
        print(
            "Aviso: este Python no puede cargar Tkinter (_tkinter bloqueado). "
            "Relanzando con " + " ".join(prefijo) + "...",
            file=sys.stderr,
            flush=True,
        )
        return subprocess.call(comando, cwd=os.path.dirname(__file__), env=entorno)
    return None


if __name__ == "__main__" and not _tkinter_disponible():
    codigo = _relanzar()
    if codigo is not None:
        raise SystemExit(codigo)
    print(
        "Error: este intérprete no puede cargar Tkinter (_tkinter). "
        "Instala Python 3.12 y ejecuta:",
        file=sys.stderr,
    )
    print("  py -3.12 -m pip install -r requirements.txt", file=sys.stderr)
    print("  py -3.12 main.py", file=sys.stderr)
    raise SystemExit(1)

import customtkinter as ctk  # noqa: E402
import tkinter  # noqa: E402

# ensure local imports work when run from code_integradora
sys.path.insert(0, os.path.dirname(__file__))

from controllers.auth_controller import AuthController
from controllers.camara_controller import CamaraController
from controllers.checado_controller import ChecadoController
from controllers.empleado_controller import EmpleadoController
from controllers.reporte_controller import ReporteController
from conexionBD import ErrorBD
from views.ayuda_view import CentroAyuda
from views.checados_eliminar_view import EliminarChecado
from views.checados_historial_view import HistorialChecados
from views.checados_modificar_view import ModificarChecado
from views.checados_registrar_view import RegistrarChecado
from views.components.sidebar import BarraLateral
from views.login_view import LoginView
from views.menu_view import MenuPrincipal
from views.personal_actualizar_view import ActualizarPersonal
from views.personal_consultar_view import ConsultarPersonal
from views.personal_registrar_view import RegistrarPersonal
from views.theme import COLORES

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

        self.auth = AuthController()
        self.empleados = EmpleadoController()
        self.checados = ChecadoController()
        self.reportes = ReporteController()
        self.camara = CamaraController()
        self.bd_error = ""
        try:
            self.empleados.inicializar()
        except ErrorBD as exc:
            # Si MySQL está apagado la app sigue abierta y muestra el aviso en
            # la pantalla de inicio de sesión, sin cerrar ni lanzar traceback.
            self.bd_error = str(exc)
            print(self.bd_error, file=sys.stderr)
        self._controllers = {
            "empleados": self.empleados,
            "checados": self.checados,
            "reportes": self.reportes,
            "camara": self.camara,
            "auth": self.auth,
        }

        self.raiz = ctk.CTkFrame(self, fg_color=COLORES["fondo"])
        self.raiz.pack(fill="both", expand=True)
        self.show_login()
        # CustomTkinter revierte state("zoomed") si se aplica dentro de
        # __init__; se programa después de que termine de configurarse.
        self.after(200, self._maximizar)

    @property
    def current_user(self):
        """Compatibilidad: la sesión vive en AuthController."""
        return self.auth.usuario_actual

    @current_user.setter
    def current_user(self, valor):
        self.auth.usuario_actual = valor

    def _maximizar(self):
        if self.winfo_exists():
            self.state("zoomed")

    def cerrar_aplicacion(self):
        """Cierre limpio: BD y cámara no guardan handles persistentes."""
        self.destroy()

    def clear(self):
        for w in self.raiz.winfo_children():
            w.destroy()

    def show_login(self):
        self.auth.cerrar_sesion()
        self.clear()
        LoginView(self.raiz, self, **self._controllers).pack(fill="both", expand=True)

    def crear_vista(self, clave, master=None):
        """Único punto donde se instancian las vistas y se inyecta el controlador."""
        pages = {
            "menu": MenuPrincipal,
            "ayuda": CentroAyuda,
            "p_reg": RegistrarPersonal,
            "p_act": ActualizarPersonal,
            "p_con": ConsultarPersonal,
            "c_reg": RegistrarChecado,
            "c_act": ModificarChecado,
            "c_hist": HistorialChecados,
            "c_del": EliminarChecado,
        }
        if master is None:
            master = self.page_area
        vista = pages.get(clave, RegistrarChecado)
        return vista(master, self, **self._controllers)

    def show_main_shell(self, page_key):
        self.clear()
        shell = ctk.CTkFrame(self.raiz, fg_color=COLORES["fondo"])
        shell.pack(fill="both", expand=True)
        if page_key in ("menu", "ayuda"):
            self.crear_vista(page_key, shell).pack(fill="both", expand=True)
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
        self.crear_vista(key).pack(fill="both", expand=True)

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
