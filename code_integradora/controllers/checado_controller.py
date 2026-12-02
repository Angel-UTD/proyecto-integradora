"""Controlador de Checados: validaciones y acceso al modelo."""

from conexionBD import ErrorBD
from controllers import validaciones as val
from models.checado_model import ChecadoModel
from models.empleado_model import EmpleadoModel


def _errno(exc):
    causa = getattr(exc, "__cause__", None)
    return getattr(causa, "errno", None)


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

    def existe_duplicado(self, numero, fecha, hora, tipo, excluir=None):
        return self.modelo.existe_duplicado(numero, fecha, hora, tipo, excluir)

    def existe_tipo_en_fecha(self, numero, fecha, tipo):
        """Regla del Checador: un solo registro por tipo y día."""
        return self.modelo.existe_tipo_en_fecha(numero, fecha, tipo)

    def ultimo_tipo_en_fecha(self, numero, fecha):
        return self.modelo.ultimo_tipo_en_fecha(numero, fecha)

    def registrar_tipo(self, numero, fecha, hora, tipo, observacion=None):
        """Registro directo desde el Checador (sin formulario)."""
        return self.modelo.registrar_tipo(
            numero, fecha, hora, tipo, observacion
        )

    def validar_checado(self, data, editar=False, cid=None):
        """Valida el checado y sus dependencias; devuelve errores por campo."""
        ok, mensaje, errores = val.validar_formulario("checado", data)
        if errores:
            return ok, mensaje, errores

        numero = str(data.get("numero_empleado") or "").strip()
        try:
            if not self.empleados.obtener(numero):
                errores["numero_empleado"] = val.MSG_NO_EXISTE_EMPLEADO
        except ErrorBD as exc:
            return False, str(exc), {}

        if not errores:
            try:
                if self.modelo.existe_duplicado(
                    numero,
                    data.get("fecha"),
                    data.get("hora"),
                    data.get("tipo"),
                    excluir=cid,
                ):
                    errores["hora"] = val.MSG_CHECADO_DUPLICADO
            except ErrorBD as exc:
                return False, str(exc), {}

        if errores:
            return False, val.MSG_REVISA, errores
        return True, "", {}

    def guardar_formulario(self, data, editar=False, cid=None):
        """Valida todo, guarda y traduce los errores de MySQL a campos."""
        ok, mensaje, errores = self.validar_checado(data, editar=editar, cid=cid)
        if not ok:
            return False, mensaje, errores

        try:
            if editar:
                resultado = self.modelo.actualizar(cid, data)
                if not resultado:
                    return (
                        False,
                        val.MSG_REVISA,
                        {"id_checado": val.MSG_ID},
                    )
            else:
                self.modelo.registrar(data)
        except ErrorBD as exc:
            codigo = _errno(exc)
            if codigo == 1452:
                return (
                    False,
                    val.MSG_REVISA,
                    {"numero_empleado": val.MSG_NO_EXISTE_EMPLEADO},
                )
            if codigo == 1406:
                return (
                    False,
                    val.MSG_REVISA,
                    {"observacion": val.MSG_MAX_OBSERVACION},
                )
            return False, str(exc), {}
        return True, "Guardado", {}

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
