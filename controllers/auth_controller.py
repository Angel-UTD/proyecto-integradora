"""Controlador de autenticación y sesión."""

from models.usuario_model import UsuarioModel


class AuthController:
    """Guarda el usuario con sesión iniciada y valida las credenciales."""

    def __init__(self, modelo=None):
        self.modelo = modelo or UsuarioModel()
        self.usuario_actual = None

    def verificar(self, numero, password):
        usuario = str(numero or "").strip()
        clave = str(password or "").strip()
        if not usuario or not clave:
            return None
        self.usuario_actual = self.modelo.verificar(usuario, clave)
        return self.usuario_actual

    def cerrar_sesion(self):
        self.usuario_actual = None
