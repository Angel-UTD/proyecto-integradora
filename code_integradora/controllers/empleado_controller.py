"""Controlador de Personal: validaciones y acceso al modelo."""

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
        if not data.get("nombre1") or not data.get("apellido1"):
            return False
        numero = str(data.get("numero_empleado") or "").strip()
        if numero and not numero.isdigit():
            return False
        return self._validar_comun(data)

    def validar_actualizacion(self, data):
        return self._validar_comun(data)

    @staticmethod
    def _validar_comun(data):
        puesto = str(data.get("puesto") or "").strip()
        area = str(data.get("area") or "").strip()
        correo = str(data.get("correo") or "").strip()
        if not puesto or puesto.lower().startswith("selecciona"):
            return False
        if not area or area.lower().startswith("selecciona"):
            return False
        if correo and ("@" not in correo or correo.isdigit()):
            return False
        return True
