"""Controlador de Personal: validaciones y acceso al modelo."""

from conexionBD import ErrorBD
from controllers import validaciones as val
from models.empleado_model import EmpleadoModel


def _errno(exc):
    """Número de error de MySQL, sin importar el conector en el controlador."""
    causa = getattr(exc, "__cause__", None)
    return getattr(causa, "errno", None)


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

    # ------------------------------------------------------------------ consultas
    def existe_numero(self, numero):
        """Para la consulta con pausa de la vista (duplicado al escribir)."""
        return self.modelo.existe(numero)

    def correo_registrado(self, correo, excluir_numero=None):
        return self.modelo.correo_existe(correo, excluir_numero)

    # ------------------------------------------------------------------ validación
    def validar_registro(self, data):
        """Compatibilidad: True si el formulario de registro es válido."""
        return val.validar_formulario("personal", data)[0]

    def validar_actualizacion(self, data):
        """Compatibilidad: True si el formulario de actualización es válido."""
        return val.validar_formulario("personal", data)[0]

    def validar_personal(self, data, editar=False, numero_original=None):
        """Valida el formulario completo y los duplicados de la base.

        Devuelve ``(ok, mensaje, errores_por_campo)``.
        """
        ok, mensaje, errores = val.validar_formulario("personal", data)
        if errores:
            return ok, mensaje, errores

        numero = str(data.get("numero_empleado") or "").strip()
        if editar:
            try:
                if not self.modelo.existe(numero):
                    errores["numero_empleado"] = val.MSG_NO_EXISTE_EMPLEADO
            except ErrorBD as exc:
                return False, str(exc), {}
        else:
            try:
                if self.modelo.existe(numero):
                    errores["numero_empleado"] = val.MSG_YA_EXISTE_NUMERO
            except ErrorBD as exc:
                return False, str(exc), {}

        correo = str(data.get("correo") or "").strip()
        excluir = numero_original if numero_original not in (None, "") else numero
        try:
            if self.modelo.correo_existe(correo, excluir):
                errores["correo"] = val.MSG_CORREO_DUPLICADO
        except ErrorBD as exc:
            return False, str(exc), {}

        if errores:
            return False, val.MSG_REVISA, errores
        return True, "", {}

    def guardar_formulario(self, data, editar=False, numero_original=None):
        """Valida todo, guarda y traduce errores de MySQL a campos.

        Devuelve ``(ok, mensaje, errores_por_campo)``.
        """
        ok, mensaje, errores = self.validar_personal(
            data, editar=editar, numero_original=numero_original
        )
        if not ok:
            return False, mensaje, errores

        numero = numero_original if editar else None
        try:
            self.modelo.guardar(data, numero)
        except ErrorBD as exc:
            codigo = _errno(exc)
            if codigo == 1062:
                errores = {"numero_empleado": val.MSG_YA_EXISTE_NUMERO}
                return False, val.MSG_REVISA, errores
            if codigo == 1406:
                return False, "Un dato excede el tamaño permitido", {}
            if codigo == 1366:
                return False, "Un dato tiene caracteres no válidos", {}
            return False, str(exc), {}
        return True, "Guardado", {}
