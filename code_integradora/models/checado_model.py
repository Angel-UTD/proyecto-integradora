"""Modelo de Checados: todas las consultas viven en models/data_store.py."""

from models import data_store


class ChecadoModel:
    """Acceso a la tabla Checados (la baja sigue siendo lógica)."""

    def listar(self, limit=50, include_deleted=False):
        return data_store.list_checados(limit=limit, include_deleted=include_deleted)

    def obtener(self, cid):
        return data_store.get_checado(cid)

    def registrar(self, data):
        return data_store.add_checado(data)

    def actualizar(self, cid, data):
        return data_store.update_checado(cid, data)

    def eliminar(self, cid):
        return data_store.delete_checado(cid)
