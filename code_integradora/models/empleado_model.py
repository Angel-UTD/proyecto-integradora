"""Modelo de Personal: todas las consultas viven en models/data_store.py."""

from models import data_store


class EmpleadoModel:
    """Acceso a la tabla Personal."""

    def listar(self, q=""):
        return data_store.list_personal(q)

    def obtener(self, numero):
        return data_store.get_personal(numero)

    def guardar(self, data, numero=None):
        return data_store.save_personal(data, numero)

    def inicializar(self):
        data_store.init_db()
