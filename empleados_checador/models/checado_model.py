"""Modelo de Checados para Empleados Checador (entradas y salidas rápidas).

Escribe en la MISMA tabla ``checados`` que usa el sistema actual y respeta su
semántica exacta: ``tipo`` es ``'entrada'`` o ``'salida'`` (ENUM en minúsculas),
``estado='vigente'``. No crea ni altera columnas.
"""

from conexionBD import conexion

TIPOS = ("entrada", "salida")


class ChecadoModel:
    """Comprueba duplicados del día y registra entradas o salidas."""

    def existe_tipo_hoy(self, numero, fecha, tipo):
        """True si ya existe un registro vigente de ese tipo en esa fecha."""
        if tipo not in TIPOS:
            return False
        with conexion() as conn:
            cur = conn.cursor()
            try:
                cur.execute(
                    "SELECT 1 FROM checados "
                    "WHERE numero_empleado = %s AND fecha = %s "
                    "AND tipo = %s AND estado = 'vigente' LIMIT 1",
                    (numero, fecha, tipo),
                )
                return cur.fetchone() is not None
            finally:
                cur.close()

    def existe_entrada_hoy(self, numero, fecha):
        """Compatibilidad: comprueba una entrada vigente en esa fecha."""
        return self.existe_tipo_hoy(numero, fecha, "entrada")

    def registrar(self, tipo, numero, fecha, hora, observacion=None):
        """Inserta un registro vigente del tipo indicado y devuelve su id."""
        if tipo not in TIPOS:
            raise ValueError("tipo debe ser 'entrada' o 'salida'")
        with conexion() as conn:
            cur = conn.cursor()
            try:
                cur.execute(
                    "INSERT INTO checados "
                    "(fecha, hora, tipo, numero_empleado, observacion, estado) "
                    "VALUES (%s, %s, %s, %s, %s, 'vigente')",
                    (fecha, hora, tipo, numero, str(observacion or "").strip() or None),
                )
                return cur.lastrowid
            finally:
                cur.close()

    def registrar_entrada(self, numero, fecha, hora, observacion=None):
        """Compatibilidad: inserta una entrada."""
        return self.registrar("entrada", numero, fecha, hora, observacion)
