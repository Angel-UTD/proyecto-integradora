"""Modelo de Checados: todo el SQL de la tabla ``checados`` vive aquí."""

from conexionBD import ErrorBD, conexion
from models.formato import fecha_bd, hora_bd, hora_texto

SELECCION = (
    "SELECT c.id_checados AS id, c.numero_empleado, "
    "CONCAT_WS(' ', NULLIF(p.nombre1, ''), NULLIF(p.apellido1, '')) AS nombre, "
    "c.fecha, c.hora, c.tipo, c.observacion, c.estado "
    "FROM checados c "
    "LEFT JOIN personal p ON p.numero_empleado = c.numero_empleado "
)


def checado_a_ui(fila):
    """Convierte una fila de MySQL al diccionario que usan las pantallas."""
    if not fila:
        return None
    d = dict(fila)
    return {
        "id": d.get("id"),
        "numero_empleado": d.get("numero_empleado"),
        "nombre": d.get("nombre") or "",
        "fecha": str(d.get("fecha") or ""),
        "hora": hora_texto(d.get("hora")),
        "tipo": (
            "Entrada" if str(d.get("tipo") or "").lower() == "entrada" else "Salida"
        ),
        "observacion": d.get("observacion") or "",
        "estado": d.get("estado") or "vigente",
    }


TIPOS = ("entrada", "salida")


def _tipo_bd(texto):
    return "entrada" if str(texto or "").lower().startswith("e") else "salida"


class ChecadoModel:
    """Acceso a la tabla Checados (la baja sigue siendo lógica)."""

    def listar(self, limit=50, include_deleted=False):
        sql = SELECCION
        if not include_deleted:
            sql += "WHERE c.estado = 'vigente' "
        sql += "ORDER BY c.id_checados DESC LIMIT %s"
        with conexion() as conn:
            cur = conn.cursor(dictionary=True)
            try:
                cur.execute(sql, (int(limit),))
                return [checado_a_ui(fila) for fila in cur.fetchall()]
            finally:
                cur.close()

    def historial(
        self,
        desde=None,
        hasta=None,
        tipo=None,
        numero=None,
        include_deleted=True,
        limit=10000,
    ):
        sql = SELECCION + "WHERE 1 = 1 "
        params = []
        if not include_deleted:
            sql += "AND c.estado = 'vigente' "
        if str(desde or "").strip():
            sql += "AND c.fecha >= %s "
            params.append(fecha_bd(desde))
        if str(hasta or "").strip():
            sql += "AND c.fecha <= %s "
            params.append(fecha_bd(hasta))
        if str(tipo or "").strip().lower() in ("entrada", "salida"):
            sql += "AND c.tipo = %s "
            params.append(str(tipo).strip().lower())
        busqueda = str(numero or "").strip()
        if busqueda:
            sql += (
                "AND (CAST(c.numero_empleado AS CHAR) LIKE %s "
                "OR CONCAT_WS(' ', p.nombre1, p.apellido1) LIKE %s) "
            )
            like = f"%{busqueda}%"
            params.extend((like, like))
        sql += "ORDER BY c.fecha DESC, c.hora DESC, c.id_checados DESC LIMIT %s"
        params.append(int(limit))
        with conexion() as conn:
            cur = conn.cursor(dictionary=True)
            try:
                cur.execute(sql, tuple(params))
                return [checado_a_ui(fila) for fila in cur.fetchall()]
            finally:
                cur.close()

    def obtener(self, cid):
        with conexion() as conn:
            cur = conn.cursor(dictionary=True)
            try:
                cur.execute(SELECCION + "WHERE c.id_checados = %s", (cid,))
                return checado_a_ui(cur.fetchone())
            finally:
                cur.close()

    def existe_duplicado(self, numero, fecha, hora, tipo, excluir=None):
        """True si ya hay un checado vigente con esos mismos datos."""
        sql = (
            "SELECT 1 FROM checados WHERE numero_empleado = %s "
            "AND fecha = %s AND hora = %s AND tipo = %s AND estado = 'vigente' "
        )
        params = [
            numero,
            fecha_bd(fecha),
            hora_bd(hora),
            _tipo_bd(tipo),
        ]
        if excluir not in (None, ""):
            sql += "AND id_checados <> %s "
            params.append(excluir)
        sql += "LIMIT 1"
        with conexion() as conn:
            cur = conn.cursor()
            try:
                cur.execute(sql, tuple(params))
                return cur.fetchone() is not None
            finally:
                cur.close()

    def existe_tipo_en_fecha(self, numero, fecha, tipo):
        """True si ya existe un checado vigente del mismo tipo en ese día."""
        sql = (
            "SELECT 1 FROM checados WHERE numero_empleado = %s "
            "AND fecha = %s AND tipo = %s AND estado = 'vigente' LIMIT 1"
        )
        with conexion() as conn:
            cur = conn.cursor()
            try:
                cur.execute(
                    sql, (numero, fecha_bd(fecha), _tipo_bd(tipo))
                )
                return cur.fetchone() is not None
            finally:
                cur.close()

    # Compatibilidad con el modelo anterior del Checador independiente.
    def existe_tipo_hoy(self, numero, fecha, tipo):
        """True si ya hay un registro vigente de ese tipo en esa fecha."""
        if str(tipo or "").strip().lower() not in TIPOS:
            return False
        return self.existe_tipo_en_fecha(numero, fecha, tipo)

    def existe_entrada_hoy(self, numero, fecha):
        """Compatibilidad: comprueba una entrada vigente en esa fecha."""
        return self.existe_tipo_en_fecha(numero, fecha, "entrada")

    def ultimo_tipo_en_fecha(self, numero, fecha):
        """Último tipo vigente del día (entrada/salida) o None."""
        sql = (
            "SELECT tipo FROM checados WHERE numero_empleado = %s "
            "AND fecha = %s AND estado = 'vigente' "
            "ORDER BY hora DESC, id_checados DESC LIMIT 1"
        )
        with conexion() as conn:
            cur = conn.cursor(dictionary=True)
            try:
                cur.execute(sql, (numero, fecha_bd(fecha)))
                fila = cur.fetchone()
                return str(fila.get("tipo") or "").lower() if fila else None
            finally:
                cur.close()

    def registrar_tipo(self, numero, fecha, hora, tipo, observacion=None):
        """Registra entrada/salida del checador y devuelve el id insertado."""
        if str(tipo or "").strip().lower() not in TIPOS:
            raise ErrorBD(
                "El tipo de registro debe ser entrada o salida.",
                "Tipo inválido en registrar_tipo",
            )
        return self.registrar(
            {
                "numero_empleado": numero,
                "fecha": fecha,
                "hora": hora,
                "tipo": tipo,
                "observacion": observacion,
            }
        )

    def registrar_entrada(self, numero, fecha, hora, observacion=None):
        """Compatibilidad: inserta una entrada."""
        return self.registrar_tipo(numero, fecha, hora, "entrada", observacion)

    def registrar(self, data):
        try:
            params = (
                fecha_bd(data.get("fecha")),
                hora_bd(data.get("hora")),
                _tipo_bd(data.get("tipo")),
                data.get("numero_empleado"),
                str(data.get("observacion") or "").strip() or None,
            )
        except Exception as exc:
            raise ErrorBD(
                "Revisa que la fecha, la hora y los datos del checado sean correctos.",
                str(exc),
            ) from exc

        with conexion() as conn:
            cur = conn.cursor()
            try:
                cur.execute(
                    "INSERT INTO checados "
                    "(fecha, hora, tipo, numero_empleado, observacion, estado) "
                    "VALUES (%s, %s, %s, %s, %s, 'vigente')",
                    params,
                )
                return cur.lastrowid
            finally:
                cur.close()

    def actualizar(self, cid, data):
        try:
            asignaciones = ["fecha = %s", "hora = %s", "tipo = %s", "observacion = %s"]
            valores = [
                fecha_bd(data.get("fecha")),
                hora_bd(data.get("hora")),
                _tipo_bd(data.get("tipo")),
                str(data.get("observacion") or "").strip() or None,
            ]
            if data.get("numero_empleado") not in (None, ""):
                asignaciones.append("numero_empleado = %s")
                valores.append(data.get("numero_empleado"))
            valores.append(cid)
        except Exception as exc:
            raise ErrorBD(
                "Revisa que la fecha y la hora sean válidas antes de guardar.",
                str(exc),
            ) from exc

        with conexion() as conn:
            cur = conn.cursor()
            try:
                cur.execute(
                    f"UPDATE checados SET {', '.join(asignaciones)} "
                    "WHERE id_checados = %s",
                    tuple(valores),
                )
                return cur.rowcount
            finally:
                cur.close()

    def eliminar(self, cid):
        with conexion() as conn:
            cur = conn.cursor()
            try:
                cur.execute(
                    "UPDATE checados SET estado = 'eliminado' "
                    "WHERE id_checados = %s AND estado = 'vigente'",
                    (cid,),
                )
                return cur.rowcount
            finally:
                cur.close()