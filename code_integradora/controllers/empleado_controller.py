"""Controlador de Personal: validaciones y acceso al modelo."""

from controllers import validaciones as val
from models.empleado_model import EmpleadoModel


class EmpleadoController:
    """Registra, actualiza y consulta personal."""

    def __init__(self, modelo=None):
        self.modelo = modelo or EmpleadoModel()

    def listar(self, q=""):
        return self.modelo.listar(q)

    def obtener(self, numero):
        return self.modelo.obtener(numero)

    def guardar(self, data, numero=None):
        return self.modelo.guardar(data, numero)

    def inicializar(self):
        self.modelo.inicializar()

    def validar_registro(self, data):
        if not str(data.get("nombre1") or "").strip():
            return False
        if not str(data.get("apellido1") or "").strip():
            return False
        if not val.entero_valido(data.get("numero_empleado")):
            return False
        if not val.telefono_valido(data.get("telefono")):
            return False
        return self._validar_comun(data)

    def validar_actualizacion(self, data):
        if not val.telefono_valido(data.get("telefono")):
            return False
        return self._validar_comun(data)

    @staticmethod
    def _validar_comun(data):
        puesto = str(data.get("puesto") or "").strip()
        area = str(data.get("area") or "").strip()
        estatus = str(data.get("estatus") or "").strip()
        correo = str(data.get("correo") or "").strip()
        if not puesto or puesto.lower().startswith("selecciona"):
            return False
        if not area or area.lower().startswith("selecciona"):
            return False
        if estatus not in ("Matutino", "Vespertino"):
            return False
        if not val.fecha_valida(data.get("fecha_ingreso")):
            return False
        return val.correo_valido(correo)
