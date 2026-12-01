"""Controlador de Checados: validaciones y acceso al modelo."""

from controllers import validaciones as val
from models.checado_model import ChecadoModel
from models.empleado_model import EmpleadoModel


class ChecadoController:
    """Registra, modifica, consulta y elimina (baja lógica) checados."""

    def __init__(self, modelo=None, empleados=None):
        self.modelo = modelo or ChecadoModel()
        self.empleados = empleados or EmpleadoModel()

    @staticmethod
    def validar_registro(data):
        if val.errores_longitud_checado(data):
            return False
        if not val.entero_valido(data.get("numero_empleado"), obligatorio=True):
            return False
        if not val.fecha_valida(data.get("fecha"), obligatoria=True):
            return False
        if not val.fecha_no_futura(data.get("fecha")):
            return False
        if not val.hora_valida(data.get("hora"), obligatoria=True):
            return False
        return val.tipo_valido(data.get("tipo"))

    @staticmethod
    def validar_actualizacion(data):
        if val.errores_longitud_checado(data):
            return False
        if not val.fecha_valida(data.get("fecha"), obligatoria=True):
            return False
        if not val.fecha_no_futura(data.get("fecha")):
            return False
        if not val.hora_valida(data.get("hora"), obligatoria=True):
            return False
        if not val.tipo_valido(data.get("tipo")):
            return False
        return val.entero_valido(data.get("numero_empleado"))

    @staticmethod
    def validar_rango(desde, hasta):
        """Rango de fechas del historial: válido y ordenado."""
        return val.rango_valido(desde, hasta)

    def registrar(self, data):
        return self.modelo.registrar(data)

    def listar(self, limit=50, include_deleted=False):
        return self.modelo.listar(limit=limit, include_deleted=include_deleted)

    def historial(
        self,
        desde=None,
        hasta=None,
        tipo=None,
        numero=None,
        include_deleted=True,
        limit=10000,
    ):
        """Historial con filtros de fecha, tipo y empleado (nombre o número)."""
        return self.modelo.historial(
            desde=desde,
            hasta=hasta,
            tipo=tipo,
            numero=numero,
            include_deleted=include_deleted,
            limit=limit,
        )

    def obtener(self, cid):
        return self.modelo.obtener(cid)

    def obtener_persona(self, numero):
        return self.empleados.obtener(numero)

    def actualizar(self, cid, data):
        return self.modelo.actualizar(cid, data)

    def eliminar(self, cid):
        return self.modelo.eliminar(cid)
