"""Controlador de Checados: validaciones y acceso al modelo."""

from models.checado_model import ChecadoModel
from models.empleado_model import EmpleadoModel


class ChecadoController:
    """Registra, modifica, consulta y elimina (baja lógica) checados."""

    def __init__(self, modelo=None, empleados=None):
        self.modelo = modelo or ChecadoModel()
        self.empleados = empleados or EmpleadoModel()

    @staticmethod
    def validar_registro(data):
        return bool(str(data.get("numero_empleado") or "").strip())

    def registrar(self, data):
        return self.modelo.registrar(data)

    def listar(self, limit=50, include_deleted=False):
        return self.modelo.listar(limit=limit, include_deleted=include_deleted)

    def obtener(self, cid):
        return self.modelo.obtener(cid)

    def obtener_persona(self, numero):
        return self.empleados.obtener(numero)

    def actualizar(self, cid, data):
        return self.modelo.actualizar(cid, data)

    def eliminar(self, cid):
        return self.modelo.eliminar(cid)
