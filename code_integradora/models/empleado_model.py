"""Modelo de Personal: todo el SQL de la tabla ``personal`` vive aquí."""

from conexionBD import conexion

CAMPOS = (
    "nombre1",
    "nombre2",
    "apellido1",
    "apellido2",
    "CP",
    "calle",
    "colonia",
    "estatus",
    "telefono",
    "correo",
    "tipo",
    "area",
    "especialidad",
)


def personal_a_ui(fila):
    """Convierte una fila de MySQL al diccionario que usan las pantallas."""
    if not fila:
        return None
    d = dict(fila)
    return {
        "numero_empleado": d.get("numero_empleado"),
        "nombre1": d.get("nombre1") or "",
        "nombre2": d.get("nombre2") or "",
        "apellido1": d.get("apellido1") or "",
        "apellido2": d.get("apellido2") or "",
        "correo": d.get("correo") or "",
        "cp": d.get("CP") or d.get("cp") or "",
        "calle": d.get("calle") or "",
        "colonia": d.get("colonia") or "",
        "estatus": "Matutino" if d.get("estatus") == "activo" else "Vespertino",
        "telefono": d.get("telefono") or "",
        "puesto": (
            "Administrativo"
            if str(d.get("tipo") or "").lower() == "administrativo"
            else "Docente"
        ),
        "area": d.get("area") or "",
        "fecha_ingreso": d.get("especialidad") or "",
    }


def _personal_a_bd(data):
    """Convierte el formulario a las columnas reales de ``personal``."""
    puesto = str(data.get("puesto") or "").strip().lower()
    tipo = "administrativo" if "admin" in puesto else "docente"
    estatus_ui = str(data.get("estatus") or "").strip().lower()
    estatus = (
        "activo"
        if estatus_ui in ("activo", "matutino", "vespertino", "")
        else "inactivo"
    )
    return {
        "nombre1": str(data.get("nombre1") or "").strip(),
        "nombre2": str(data.get("nombre2") or "").strip() or None,
        "apellido1": str(data.get("apellido1") or "").strip(),
        "apellido2": str(data.get("apellido2") or "").strip(),
        "CP": str(data.get("cp") or data.get("CP") or "").strip() or None,
        "calle": str(data.get("calle") or "").strip() or None,
        "colonia": str(data.get("colonia") or "").strip() or None,
        "estatus": estatus,
        "telefono": "".join(c for c in str(data.get("telefono") or "") if c.isdigit()),
        "correo": str(data.get("correo") or "").strip(),
        "tipo": tipo,
        "area": str(data.get("area") or data.get("puesto") or "General").strip(),
        "especialidad": (
            str(data.get("fecha_ingreso") or data.get("estatus") or "").strip() or None
        ),
    }


def _numero(data, numero=None):
    bruto = numero if numero is not None else data.get("numero_empleado")
    texto = str(bruto or "").strip()
    if not texto:
        return None
    try:
        return int(texto)
    except ValueError:
        return texto


class EmpleadoModel:
    """Acceso a la tabla Personal."""

    def listar(self, q=""):
        consulta = str(q or "").strip()
        sql = (
            "SELECT numero_empleado, nombre1, nombre2, apellido1, apellido2, "
            "CP, calle, colonia, estatus, telefono, correo, tipo, area, "
            "especialidad FROM personal"
        )
        params = ()
        if consulta:
            sql += (
                " WHERE nombre1 LIKE %s OR apellido1 LIKE %s "
                "OR CAST(numero_empleado AS CHAR) LIKE %s"
            )
            like = f"%{consulta}%"
            params = (like, like, like)
        sql += " ORDER BY numero_empleado DESC"
        with conexion() as conn:
            cur = conn.cursor(dictionary=True)
            try:
                cur.execute(sql, params)
                return [personal_a_ui(fila) for fila in cur.fetchall()]
            finally:
                cur.close()

    def obtener(self, numero):
        with conexion() as conn:
            cur = conn.cursor(dictionary=True)
            try:
                cur.execute(
                    "SELECT numero_empleado, nombre1, nombre2, apellido1, "
                    "apellido2, CP, calle, colonia, estatus, telefono, correo, "
                    "tipo, area, especialidad FROM personal "
                    "WHERE numero_empleado = %s",
                    (numero,),
                )
                return personal_a_ui(cur.fetchone())
            finally:
                cur.close()

    def guardar(self, data, numero=None):
        datos = _personal_a_bd(data)
        num = _numero(data, numero)
        valores = tuple(datos[campo] for campo in CAMPOS)
        with conexion() as conn:
            cur = conn.cursor(dictionary=True)
            try:
                if num is None:
                    marcas = ", ".join(["%s"] * len(CAMPOS))
                    cur.execute(
                        f"INSERT INTO personal ({', '.join(CAMPOS)}) "
                        f"VALUES ({marcas})",
                        valores,
                    )
                    return cur.lastrowid
                cur.execute("SELECT 1 FROM personal WHERE numero_empleado = %s", (num,))
                if cur.fetchone():
                    asignaciones = ", ".join(f"{campo} = %s" for campo in CAMPOS)
                    cur.execute(
                        f"UPDATE personal SET {asignaciones} "
                        "WHERE numero_empleado = %s",
                        valores + (num,),
                    )
                else:
                    marcas = ", ".join(["%s"] * len(CAMPOS))
                    cur.execute(
                        f"INSERT INTO personal (numero_empleado, "
                        f"{', '.join(CAMPOS)}) VALUES (%s, {marcas})",
                        (num,) + valores,
                    )
                return num
            finally:
                cur.close()

    def inicializar(self):
        """Comprueba la conexión; no crea datos ni esquemas."""
        with conexion() as conn:
            cur = conn.cursor()
            try:
                cur.execute("SELECT 1")
                cur.fetchone()
            finally:
                cur.close()
        return True
