"""Modelo de Personal: todo el SQL de la tabla ``personal`` vive aquí."""

from datetime import date, datetime

from conexionBD import ErrorBD, conexion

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
    "fecha_ingreso",
)

COLUMNAS = (
    "numero_empleado, nombre1, nombre2, apellido1, apellido2, CP, calle, "
    "colonia, estatus, telefono, correo, tipo, area, fecha_ingreso"
)


def _fecha_texto(valor):
    """Fecha de MySQL o de la vista -> aaaa/mm/dd (lo que muestra la UI)."""
    if not valor:
        return ""
    if isinstance(valor, (date, datetime)):
        return valor.strftime("%Y/%m/%d")
    texto = str(valor).strip().replace("-", "/")
    return texto[:10]


def _fecha_bd(valor):
    """Fecha de la vista -> aaaa-mm-dd (lo que guarda MySQL)."""
    texto = str(valor or "").strip()
    if not texto:
        return None
    for formato in ("%Y/%m/%d", "%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(texto, formato).date().isoformat()
        except ValueError:
            continue
    return texto


def personal_a_ui(fila):
    """Convierte una fila de MySQL al diccionario que usan las pantallas."""
    if not fila:
        return None
    d = dict(fila)
    nombre1 = d.get("nombre1") or ""
    nombre2 = d.get("nombre2") or ""
    tipo = str(d.get("tipo") or "").lower()
    estatus = str(d.get("estatus") or "").lower()
    return {
        "numero_empleado": d.get("numero_empleado"),
        "nombre": " ".join(p for p in (nombre1, nombre2) if p).strip(),
        "nombre1": nombre1,
        "nombre2": nombre2,
        "apellido1": d.get("apellido1") or "",
        "apellido2": d.get("apellido2") or "",
        "correo": d.get("correo") or "",
        "cp": d.get("CP") or d.get("cp") or "",
        "calle": d.get("calle") or "",
        "colonia": d.get("colonia") or "",
        "estatus": "Activo" if estatus == "activo" else "Inactivo",
        "telefono": d.get("telefono") or "",
        "puesto": "Administrativo" if tipo == "administrativo" else "Docente",
        "area": d.get("area") or "",
        "fecha_ingreso": _fecha_texto(d.get("fecha_ingreso")),
    }


def _personal_a_bd(data):
    """Convierte el formulario a las columnas reales de ``personal``."""
    puesto = str(data.get("puesto") or "").strip().lower()
    tipo = "administrativo" if "admin" in puesto else "docente"
    estatus_ui = str(data.get("estatus") or "").strip().lower()
    estatus = "inactivo" if estatus_ui == "inactivo" else "activo"

    if "nombre1" in data or "nombre2" in data:
        nombre1 = str(data.get("nombre1") or "").strip()
        nombre2 = str(data.get("nombre2") or "").strip()
    else:
        partes = str(data.get("nombre") or "").split()
        nombre1 = partes[0] if partes else ""
        nombre2 = " ".join(partes[1:])

    return {
        "nombre1": nombre1,
        "nombre2": nombre2 or None,
        "apellido1": str(data.get("apellido1") or "").strip(),
        "apellido2": str(data.get("apellido2") or "").strip(),
        "CP": str(data.get("cp") or data.get("CP") or "").strip() or None,
        "calle": str(data.get("calle") or "").strip() or None,
        "colonia": str(data.get("colonia") or "").strip() or None,
        "estatus": estatus,
        "telefono": "".join(c for c in str(data.get("telefono") or "") if c.isdigit())[
            :10
        ],
        "correo": str(data.get("correo") or "").strip(),
        "tipo": tipo,
        "area": str(data.get("area") or "").strip(),
        "fecha_ingreso": _fecha_bd(data.get("fecha_ingreso")),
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
        sql = f"SELECT {COLUMNAS} FROM personal"
        params = ()
        if consulta:
            sql += (
                " WHERE CONCAT_WS(' ', nombre1, nombre2, apellido1, apellido2) "
                "LIKE %s OR CAST(numero_empleado AS CHAR) LIKE %s"
            )
            like = f"%{consulta}%"
            params = (like, like)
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
                    f"SELECT {COLUMNAS} FROM personal WHERE numero_empleado = %s",
                    (numero,),
                )
                return personal_a_ui(cur.fetchone())
            finally:
                cur.close()

    def existe(self, numero):
        """True si el número de empleado ya está registrado."""
        try:
            numero = int(str(numero).strip())
        except (TypeError, ValueError):
            return False
        with conexion() as conn:
            cur = conn.cursor()
            try:
                cur.execute(
                    "SELECT 1 FROM personal WHERE numero_empleado = %s", (numero,)
                )
                return cur.fetchone() is not None
            finally:
                cur.close()

    def correo_existe(self, correo, excluir_numero=None):
        """True si otro empleado ya tiene ese correo (sin distinguir mayúsculas)."""
        valor = str(correo or "").strip()
        if not valor:
            return False
        sql = "SELECT 1 FROM personal WHERE LOWER(correo) = LOWER(%s)"
        params = [valor]
        if excluir_numero not in (None, ""):
            sql += " AND numero_empleado <> %s"
            params.append(excluir_numero)
        with conexion() as conn:
            cur = conn.cursor()
            try:
                cur.execute(sql, tuple(params))
                return cur.fetchone() is not None
            finally:
                cur.close()

    def guardar(self, data, numero=None):
        try:
            datos = _personal_a_bd(data)
            num = _numero(data, numero)
            valores = tuple(datos[campo] for campo in CAMPOS)
        except Exception as exc:
            raise ErrorBD(
                "Revisa que los datos del empleado (número, fechas o campos) sean correctos.",
                str(exc),
            ) from exc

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