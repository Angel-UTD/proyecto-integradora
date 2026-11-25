"""Modelo de usuarios: validación de credenciales contra Personal."""

from models import data_store


class UsuarioModel:
    """Consulta de usuarios para el inicio de sesión."""

    def verificar(self, numero, password):
        return data_store.verify_login(numero, password)

    def obtener(self, numero):
        return data_store.get_personal(numero)
