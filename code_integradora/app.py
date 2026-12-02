"""Aplicación CADI: controladores, vistas y navegación."""

import sys
import tkinter

import customtkinter as ctk

from controllers.auth_controller import AuthController
from controllers.camara_controller import CamaraController
from controllers.checado_controller import ChecadoController
from controllers.empleado_controller import EmpleadoController
from controllers.reporte_controller import ReporteController
from conexionBD import ErrorBD
from models.checador_model import ChecadorModel
from views.ayuda_view import CentroAyuda
from views.checador_bienvenida_view import Bienvenida
from views.checador_resultado_view import Resultado
from views.checados_eliminar_view import EliminarChecado
from views.checados_historial_view import HistorialChecados
from views.checados_modificar_view import ModificarChecado
from views.checados_registrar_view import RegistrarChecado
from views.components import dialogos
from views.components.sidebar import BarraLateral
from views.login_view import LoginView
from views.menu_view import MenuPrincipal
from views.personal_actualizar_view import ActualizarPersonal
from views.personal_consultar_view import ConsultarPersonal
from views.personal_registrar_view import RegistrarPersonal
from views.seleccion_rol_view import SeleccionRol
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
        # La X pide confirmación antes de cerrar.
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
        # Lógica del lado "Usuario" (checar entrada/salida).
        self.checador = ChecadorModel(self.checados, self.camara, self.empleados)

        self.raiz = ctk.CTkFrame(self, fg_color=COLORES["fondo"])
        self.raiz.pack(fill="both", expand=True)
        self.show_inicio()  # antes era self.show_login()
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
        """Pide confirmación; si el diálogo falla, igual deja cerrar."""
        try:
            if not dialogos.confirmar_salir(
                self, "Se cerrará el sistema. ¿Deseas continuar?"
            ):
                return
        except Exception:
            pass
        self.destroy()

    def clear(self):
        for w in self.raiz.winfo_children():
            w.destroy()

    # ------------------------------------------------------------ lado Usuario
    def show_inicio(self):
        """Primera pantalla: Usuario o Administrador."""
        self.auth.cerrar_sesion()
        self.clear()
        SeleccionRol(self.raiz, self).pack(fill="both", expand=True)

    def mostrar(self, vista):
        """Cambia la pantalla actual sin destruir la nueva."""
        for hijo in self.raiz.winfo_children():
            if hijo is not vista:
                hijo.destroy()
        vista.pack(fill="both", expand=True)

    def mostrar_bienvenida(self):
        self.mostrar(Bienvenida(self.raiz, self))

    def hay_empleados(self):
        """True si hay al menos un empleado registrado."""
        try:
            return bool(self.empleados.listar(""))
        except ErrorBD:
            return True  # si MySQL falla, el checado mostrará el error real

    def registrar_checado(self, tipo, numero):
        """Con número escrito usa el número; si está vacío usa la cámara."""
        texto = "Mira a la cámara (Q para cancelar)..." if not numero else ""
        self.mostrar(Resultado(self.raiz, self, "Un momento...", texto))
        self.update()  # dibuja la pantalla antes de que se abra la cámara
        try:
            if numero:
                ok, titulo, mensaje = self.checador.por_numero(numero, tipo)
            else:
                ok, titulo, mensaje = self.checador.por_rostro(tipo)
        except Exception as error:
            ok, titulo, mensaje = False, "Ocurrió un error", str(error)
        self.mostrar(Resultado(self.raiz, self, titulo, mensaje, ok, volver=True))

    # ------------------------------------------------------- lado Administrador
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
        """Pide confirmación y regresa a la pantalla Usuario/Administrador."""
        try:
            if not dialogos.confirmar_salir(self):
                return
        except Exception:
            pass
        self.show_inicio()