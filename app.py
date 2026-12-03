"""Aplicación CADI: Checador + administración en una sola ventana."""

import sys
import tkinter

import customtkinter as ctk

from controllers.auth_controller import AuthController
from controllers.camara_controller import CamaraController
from controllers.checado_controller import ChecadoController
from controllers.checador_controller import ChecadorController
from controllers.empleado_controller import EmpleadoController
from controllers.reporte_controller import ReporteController
from conexionBD import ErrorBD
from views.ayuda_view import CentroAyuda
from views.checados_eliminar_view import EliminarChecado
from views.checados_historial_view import HistorialChecados
from views.checados_modificar_view import ModificarChecado
from views.checados_registrar_view import RegistrarChecado
from views.checador_bienvenida_view import ChecadorBienvenidaView
from views.checador_camara_view import ChecadorCamaraView
from views.checador_gracias_view import ChecadorGraciasView
from views.checador_mensaje_view import ChecadorMensajeView
from views.components import dialogos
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

RUTAS_ADMIN = {
    "menu",
    "ayuda",
    "p_reg",
    "p_act",
    "p_con",
    "c_reg",
    "c_act",
    "c_hist",
    "c_del",
}


class App(ctk.CTk):
    """Ventana única: arranca en el Checador y abre la admin tras login."""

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
        self.title("Checador CADI")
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
        # F1 abre la ayuda en cualquier pantalla (excepto en «Gracias»).
        self.bind_all("<F1>", self._abrir_ayuda)

        self.auth = AuthController()
        self.empleados = EmpleadoController()
        self.checados = ChecadoController()
        self.reportes = ReporteController()
        self.camara = CamaraController()
        self.checador = ChecadorController(self.empleados, self.checados)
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
        self._vista_actual = None
        self.pantalla_actual = "checador"
        self._tipo_actual = "entrada"
        self.page_area = None
        self.sidebar = None
        self.show_checador()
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
        """Cierre limpio: apaga la cámara antes de destruir la ventana."""
        self.clear()
        self.destroy()

    def clear(self):
        """Destruye la pantalla actual; si hay cámara, la libera siempre."""
        for w in self.raiz.winfo_children():
            w.destroy()
        self._vista_actual = None
        self.page_area = None
        self.sidebar = None

    def _poner(self, vista, pantalla):
        # La vista se crea antes de entrar aquí; no debe destruirse a sí misma.
        for w in list(self.raiz.winfo_children()):
            if w is not vista:
                w.destroy()
        self._vista_actual = vista
        self.pantalla_actual = pantalla
        self.page_area = None
        self.sidebar = None
        vista.pack(fill="both", expand=True)
        return vista

    # -------------------------------------------------------------- Checador
    def show_checador(self):
        """Pantalla inicial y destino de «Cerrar sesión»/«Volver»."""
        if self._sesion_activa():
            if not dialogos.confirmar_salir(self):
                return
        self.auth.cerrar_sesion()
        self.title("Checador CADI")
        self._poner(
            ChecadorBienvenidaView(
                self.raiz,
                on_registrar=self.show_checador_camara,
                on_administrador=self.show_login,
            ),
            "checador",
        )

    def show_checador_camara(self, tipo="entrada"):
        self._tipo_actual = "salida" if str(tipo).lower() == "salida" else "entrada"
        self.title(f"Checador CADI - Registrando {self._tipo_actual}")
        self._poner(
            ChecadorCamaraView(
                self.raiz,
                on_fin=self._al_terminar_camara,
                tipo=self._tipo_actual,
            ),
            "camara",
        )

    def _mostrar_aviso(self, texto, tipo="info", segundos=2.4):
        self._poner(
            ChecadorMensajeView(
                self.raiz,
                texto,
                on_fin=self.show_checador,
                segundos=segundos,
                tipo=tipo,
            ),
            "mensaje",
        )

    def _al_terminar_camara(self, motivo, numero=None, error=None):
        tipo = self._tipo_actual
        if motivo == "reconocido" and numero is not None:
            estado, datos = self.checador.registrar(tipo, numero)
            if estado == "ok":
                self._poner(
                    ChecadorGraciasView(
                        self.raiz, datos, on_fin=self.show_checador
                    ),
                    "gracias",
                )
                return
            self._mostrar_aviso(datos, tipo="error", segundos=3.0)
            return

        if motivo == "cancelado":
            self.show_checador()
            return

        if motivo == "error":
            self._mostrar_aviso(
                error or "No se pudo usar la cámara.", tipo="error", segundos=3.0
            )
            return

        # sin_rostro / fallos
        self._mostrar_aviso(
            "No te reconocimos, intenta de nuevo.", tipo="info", segundos=2.2
        )

    # --------------------------------------------------------- Administración
    def show_login(self):
        """Acceso a administración; se llega desde el botón del Checador."""
        self.auth.cerrar_sesion()
        self.title("Sistema CADI - Iniciar sesión")
        self._poner(LoginView(self.raiz, self, **self._controllers), "login")

    def _sesion_activa(self):
        return self.auth.usuario_actual is not None

    def _proteger_ruta_admin(self, clave):
        if clave in RUTAS_ADMIN and not self._sesion_activa():
            # Ninguna pantalla de administración se puede abrir sin sesión.
            self.show_checador()
            return False
        return True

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
        if not self._proteger_ruta_admin(page_key):
            return
        self.title("Sistema CADI - Control de asistencia")
        self.clear()
        shell = ctk.CTkFrame(self.raiz, fg_color=COLORES["fondo"])
        shell.pack(fill="both", expand=True)
        if page_key in ("menu", "ayuda"):
            vista = self.crear_vista(page_key, shell)
            self._vista_actual = vista
            self.pantalla_actual = page_key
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
        self._vista_actual = self.crear_vista(key)
        self.pantalla_actual = key
        self._vista_actual.pack(fill="both", expand=True)

    def show_page(self, key):
        if not self._proteger_ruta_admin(key):
            return
        if key in ("menu", "ayuda"):
            self.show_main_shell(key)
        elif not self.page_area or not self.page_area.winfo_exists():
            self.show_main_shell(key)
        else:
            self.render_page(key)

    def logout(self):
        """Cierra la sesión y devuelve al Checador (nunca deja rutas admin)."""
        self.show_checador()

    # ---------------------------------------------------------------- Ayuda
    def _abrir_ayuda(self, evento=None):
        from views.components import boton_ayuda

        vista = self._vista_actual
        if vista is None or not vista.winfo_exists():
            return
        clave = getattr(vista, "AYUDA_CLAVE", None)
        if not clave:
            clave = boton_ayuda.CLAVES_PANTALLA.get(type(vista).__name__)
        if not clave:
            # La pantalla de «Gracias» no lleva ayuda (ni botón ni F1).
            return
        boton_ayuda.abrir(self, clave)