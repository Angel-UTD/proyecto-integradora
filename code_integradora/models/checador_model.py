"""Modelo del checador: identifica al empleado y guarda su checado."""

from datetime import datetime

from conexionBD import ErrorBD
from controllers import validaciones as val

MINUTOS_ESPERA = 5  # tiempo mínimo entre dos checados iguales


def hora_texto(ahora):
    """Ej. '7:02 a. m.', sin depender del idioma de Windows."""
    sufijo = "a. m." if ahora.hour < 12 else "p. m."
    return f"{(ahora.hour % 12) or 12}:{ahora.minute:02d} {sufijo}"


def momento_de(registro):
    """Fecha y hora de un checado como datetime; None si no se puede leer."""
    try:
        fecha = str(registro.get("fecha"))[:10].replace("/", "-")
        hora = str(registro.get("hora"))[:8]
        return datetime.strptime(f"{fecha} {hora}", "%Y-%m-%d %H:%M:%S")
    except Exception:
        return None


class ChecadorModel:
    """Todos los métodos devuelven (ok, título, mensaje)."""

    def __init__(self, checados, camara, empleados):
        self.checados = checados
        self.camara = camara
        self.empleados = empleados

    def por_rostro(self, tipo):
        """Abre la cámara y, si reconoce a alguien, guarda su checado."""
        try:
            ok, resultado = self.camara.reconocer()
        except Exception as error:
            return False, "Error de cámara", str(error)
        if not (ok and isinstance(resultado, dict)):
            return False, "No se reconoció", str(resultado)
        return self.guardar(
            str(resultado["numero_empleado"]),
            resultado.get("nombre", ""),
            tipo,
            "Checador: rostro",
        )

    def por_numero(self, numero, tipo):
        """Respaldo si no hay cámara: valida el número y busca al empleado."""
        numero = str(numero).strip()
        valido, mensaje = val.validar("numero_empleado", numero)
        if not valido:
            return False, "Número no válido", mensaje
        try:
            persona = self.empleados.obtener(numero)
        except ErrorBD as exc:
            return False, "Error de base de datos", str(exc)
        if not persona:
            return False, "No encontrado", "Ese número de empleado no existe."
        nombre = f"{persona.get('nombre1', '')} {persona.get('apellido1', '')}".strip()
        return self.guardar(numero, nombre, tipo, "Checador: número")

    def guardar(self, numero, nombre, tipo, observacion):
        """Revisa el doble checado, valida con validaciones.py y guarda."""
        if self.checo_hace_poco(numero, tipo):
            return (
                False,
                "Ya registraste",
                f"Tu {tipo.lower()} ya fue registrada hace unos minutos.",
            )
        ahora = datetime.now()
        datos = {
            "numero_empleado": numero,
            "nombre": nombre,
            "fecha": ahora.strftime("%Y/%m/%d"),
            "hora": ahora.strftime("%H:%M:%S"),
            "tipo": tipo,
            "observacion": observacion,
        }
        try:
            ok, mensaje, errores = self.checados.guardar_formulario(datos)
        except Exception as error:
            return False, "No se guardó", str(error)
        if not ok:
            detalle = " ".join(errores.values()) or mensaje
            return False, "No se guardó", detalle
        return True, f"Hola, {nombre}", f"{tipo} registrada a las {hora_texto(ahora)}."

    def checo_hace_poco(self, numero, tipo):
        """True si ya hizo este mismo tipo de checado hace pocos minutos."""
        try:
            recientes = self.checados.listar(limit=200)  # del más nuevo al más viejo
        except ErrorBD:
            return False
        for r in recientes:
            mismo_empleado = str(r.get("numero_empleado")) == str(numero)
            mismo_tipo = str(r.get("tipo", "")).lower() == tipo.lower()
            if mismo_empleado and mismo_tipo:
                momento = momento_de(r)
                if momento is None:
                    return False
                return (datetime.now() - momento).total_seconds() < MINUTOS_ESPERA * 60
        return False