"""Modelo de Personal (SOLO LECTURA) para Empleados Checador.

Lee de la tabla ``personal`` que es propiedad del sistema actual. Empleados Checador
nunca escribe en ``personal``.
"""

from conexionBD import conexion


class EmpleadoModel:
    """Consulta si un empleado existe y si está activo."""

    def obtener(self, numero):
        """Devuelve el empleado con ese número o ``None`` si no existe."""
        try:
            numero = int(str(numero).strip())
        except (TypeError, ValueError):
            return None
        with conexion() as conn:
            cur = conn.cursor(dictionary=True)
            try:
                cur.execute(
                    "SELECT numero_empleado, nombre1, nombre2, apellido1, "
                    "apellido2, estatus "
                    "FROM personal WHERE numero_empleado = %s",
                    (numero,),
                )
                fila = cur.fetchone()
            finally:
                cur.close()
        if not fila:
            return None
        d = dict(fila)
        partes = (
            d.get("nombre1"),
            d.get("nombre2"),
            d.get("apellido1"),
            d.get("apellido2"),
        )
        nombre = " ".join(str(p).strip() for p in partes if p and str(p).strip())
        estatus = str(d.get("estatus") or "").strip().lower()
        return {
            "numero_empleado": d.get("numero_empleado"),
            "nombre": nombre,
            "estatus": estatus,
            "activo": estatus == "activo",
        }
