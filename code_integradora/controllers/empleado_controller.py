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
        return self._validar_comun(data, numero_obligatorio=True)

    def validar_actualizacion(self, data):
        return self._validar_comun(data, numero_obligatorio=True)

    @staticmethod
    def _validar_comun(data, numero_obligatorio=False):
        if val.errores_longitud_personal(data):
            return False
        if not val.nombre_valido(data.get("nombre1")):
            return False
        if not val.nombre_valido(data.get("apellido1")):
            return False
        if not val.nombre_valido(data.get("apellido2"), obligatorio=False):
            return False
        numero = str(data.get("numero_empleado") or "").strip()
        if numero_obligatorio and not val.entero_valido(numero, obligatorio=True):
            return False
        if numero and not val.entero_valido(numero):
            return False
        cp = str(data.get("cp") or data.get("CP") or "").strip()
        if not cp.isdigit() or len(cp) != val.LONGITUD_CP:
            return False
        if not str(data.get("calle") or "").strip():
            return False
        if not str(data.get("colonia") or "").strip():
            return False
        puesto = str(data.get("puesto") or "").strip()
        area = str(data.get("area") or "").strip()
        estatus = str(data.get("estatus") or "").strip()
        if not puesto or puesto.lower().startswith("selecciona"):
            return False
        if not area or area.lower().startswith("selecciona"):
            return False
        if estatus not in ("Matutino", "Vespertino"):
            return False
        if not val.correo_valido(data.get("correo")):
            return False
        if not val.telefono_valido(data.get("telefono"), obligatorio=True):
            return False
        fecha = str(data.get("fecha_ingreso") or "").strip()
        if not val.fecha_valida(fecha, obligatoria=True):
            return False
        return val.fecha_no_futura(fecha)
