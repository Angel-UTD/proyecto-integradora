"""Almacenamiento de datos: intenta MySQL (si disponible) y usa SQLite local como respaldo."""

import os
import re
import sqlite3
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "local.db")


# --- SQLite (respaldo/local) ---
def get_conn():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS Personal(
        numero_empleado INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre1 TEXT, nombre2 TEXT, apellido1 TEXT, apellido2 TEXT,
        correo TEXT, cp TEXT, calle TEXT, colonia TEXT,
        estatus TEXT, telefono TEXT, puesto TEXT, area TEXT, fecha_ingreso TEXT,
        password TEXT DEFAULT '1234')""")
    c.execute("""CREATE TABLE IF NOT EXISTS Checados(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        numero_empleado INTEGER, nombre TEXT, fecha TEXT, hora TEXT,
        tipo TEXT, observacion TEXT, estado TEXT DEFAULT 'vigente')""")
    c.execute("SELECT COUNT(*) as n FROM Personal")
    if c.fetchone()["n"] == 0:
        c.execute(
            "INSERT INTO Personal(nombre1,apellido1,estatus,puesto,area,password) VALUES(?,?,?,?,?,?)",
            ("Admin", "Sistema", "Matutino", "Administrativo", "General", "admin"),
        )
    conn.commit()
    conn.close()
    try:
        _sync_sqlite_to_mysql()
    except Exception as exc:
        # No esconda el error: deja claro por qué no se sincronizó al contenedor.
        print(f"Aviso: no se pudo sincronizar SQLite -> MySQL: {exc}")


# --- MySQL helpers (opcional) ---
_MYSQL_READY = False
_MYSQL_CONFIG = None
_MYSQL_WARNED = False
_MYSQL_LAST_ERROR = ""


def _mysql_ensure_schema(cn):
    """Crea las tablas si la base todavia no existe (usado en la primera conexion)."""
    cur = cn.cursor()
    cur.execute("""CREATE TABLE IF NOT EXISTS Personal(
        numero_empleado INT AUTO_INCREMENT PRIMARY KEY,
        nombre1 VARCHAR(50) NOT NULL DEFAULT '',
        nombre2 VARCHAR(50),
        apellido1 VARCHAR(50) NOT NULL DEFAULT '',
        apellido2 VARCHAR(50) NOT NULL DEFAULT '',
        CP VARCHAR(10),
        calle VARCHAR(50),
        colonia VARCHAR(50),
        estatus ENUM('activo', 'inactivo') NOT NULL DEFAULT 'activo',
        telefono VARCHAR(20) NOT NULL DEFAULT '',
        correo VARCHAR(100) NOT NULL DEFAULT '',
        tipo ENUM('docente', 'administrativo') NOT NULL DEFAULT 'docente',
        area VARCHAR(50) NOT NULL DEFAULT '',
        especialidad VARCHAR(50)
    )""")
    # MySQL 8 estricto rechaza correos repetidos; el historial local los tiene.
    try:
        cur.execute("ALTER TABLE Personal DROP INDEX correo")
    except Exception:
        pass
    cur.execute("""CREATE TABLE IF NOT EXISTS Checados(
        id_checados INT AUTO_INCREMENT PRIMARY KEY,
        fecha DATE NOT NULL,
        hora TIME NOT NULL,
        tipo ENUM('entrada', 'salida') NOT NULL,
        numero_empleado INT NOT NULL,
        registro_facial LONGBLOB,
        observacion VARCHAR(200),
        estado ENUM('vigente', 'eliminado') NOT NULL DEFAULT 'vigente',
        FOREIGN KEY (numero_empleado) REFERENCES Personal(numero_empleado)
    )""")
    cur.close()
    cn.commit()


def _mysql_configs():
    """Configuraciones a probar: contenedor (3307) y MariaDB local (3306)."""
    from dotenv import load_dotenv

    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    load_dotenv(os.path.join(base, ".env"))
    host = os.getenv("DB_HOST", "127.0.0.1")
    port = int(os.getenv("DB_PORT", "3307") or 3307)
    user = os.getenv("DB_USER", "root")
    password = os.getenv("MYSQL_ROOT_PASSWORD", "")
    dbname = os.getenv("MYSQL_DATABASE", "control_asistencias")

    configs = [(host, port, user, password, dbname)]
    # Si el contenedor no está levantado, permite usar un MariaDB local.
    for alternativa in (
        ("127.0.0.1", 3306, user, "", dbname),
        ("127.0.0.1", 3306, user, password, dbname),
    ):
        if alternativa not in configs:
            configs.append(alternativa)
    return configs


def _connect_mysql(cfg):
    host, port, user, password, dbname = cfg
    import mysql.connector

    # Primero sin base: así se puede crear si todavía no existe.
    cn = mysql.connector.connect(
        host=host, port=port, user=user, password=password, connection_timeout=2
    )
    safe_db = dbname.replace("`", "``")
    cur = cn.cursor()
    cur.execute(f"CREATE DATABASE IF NOT EXISTS `{safe_db}`")
    cur.close()
    cn.commit()
    cn.close()

    return mysql.connector.connect(
        host=host,
        port=port,
        user=user,
        password=password,
        database=dbname,
        connection_timeout=2,
    )


def _mysql():
    """Conecta al contenedor MySQL; si no está, usa MariaDB/MySQL local."""
    global _MYSQL_CONFIG, _MYSQL_READY, _MYSQL_WARNED, _MYSQL_LAST_ERROR
    try:
        configs = [_MYSQL_CONFIG] if _MYSQL_CONFIG else _mysql_configs()
    except Exception as exc:
        _MYSQL_LAST_ERROR = str(exc)
        configs = []

    errores = []
    for cfg in configs:
        cn = None
        try:
            cn = _connect_mysql(cfg)
            if not _MYSQL_READY:
                _mysql_ensure_schema(cn)
                _MYSQL_READY = True
            _MYSQL_CONFIG = cfg
            return cn
        except Exception as exc:
            errores.append(f"{cfg[0]}:{cfg[1]} -> {exc}")
            if cn is not None:
                try:
                    cn.close()
                except Exception:
                    pass

    _MYSQL_LAST_ERROR = " | ".join(errores)
    if not _MYSQL_WARNED:
        _MYSQL_WARNED = True
        print("Aviso: MySQL no disponible; se usa SQLite local. " + _MYSQL_LAST_ERROR)
    return None


def _mysql_query(cn, sql, params=None, fetch=False, one=False, commit=False):
    cur = cn.cursor(dictionary=True)
    cur.execute(sql, params or ())
    if commit:
        cn.commit()
        lid = cur.lastrowid
        cur.close()
        return lid
    if fetch:
        rows = cur.fetchone() if one else cur.fetchall()
        cur.close()
        return rows
    cur.close()
    return None


# --- Mapeos UI <-> MySQL (best-effort) ---
def _ui_to_mysql_personal(data):
    puesto = (data.get("puesto") or "").strip().lower()
    tipo = "administrativo" if "admin" in puesto else "docente"
    estatus_ui = (data.get("estatus") or "").strip().lower()
    estatus = (
        "activo"
        if estatus_ui in ("activo", "matutino", "vespertino", "")
        else "inactivo"
    )
    return {
        "nombre1": data.get("nombre1") or "",
        "nombre2": data.get("nombre2") or None,
        "apellido1": data.get("apellido1") or "",
        "apellido2": data.get("apellido2") or "",
        "CP": data.get("cp") or None,
        "calle": data.get("calle") or None,
        "colonia": data.get("colonia") or None,
        "estatus": estatus,
        "telefono": data.get("telefono") or "",
        "correo": (data.get("correo") or "").strip()
        or f"emp{int(datetime.now().timestamp() * 1000)}@local",
        "tipo": tipo,
        "area": data.get("area") or data.get("puesto") or "General",
        "especialidad": data.get("fecha_ingreso") or data.get("estatus") or None,
    }


def _mysql_to_ui_personal(r):
    if not r:
        return None
    d = dict(r)
    return {
        "numero_empleado": d.get("numero_empleado"),
        "nombre1": d.get("nombre1", ""),
        "nombre2": d.get("nombre2") or "",
        "apellido1": d.get("apellido1", ""),
        "apellido2": d.get("apellido2") or "",
        "correo": d.get("correo", ""),
        "cp": d.get("CP") or d.get("cp") or "",
        "calle": d.get("calle") or "",
        "colonia": d.get("colonia") or "",
        "estatus": "Matutino" if d.get("estatus") == "activo" else "Vespertino",
        "telefono": d.get("telefono", ""),
        "puesto": d.get("tipo", ""),
        "area": d.get("area", ""),
        "fecha_ingreso": d.get("especialidad") or "",
        "password": "1234",
    }


def _numero_val(data, numero=None):
    """Devuelve el numero capturado, o None cuando se debe autogenerar."""
    raw = numero if numero is not None else data.get("numero_empleado")
    if raw is None:
        return None
    raw = str(raw).strip()
    if not raw:
        return None
    try:
        return int(raw)
    except (TypeError, ValueError):
        return raw


# --- API ---
def list_personal(q=""):
    cn = _mysql()
    if cn:
        try:
            if q:
                like = f"%{q}%"
                rows = _mysql_query(
                    cn,
                    "SELECT * FROM Personal WHERE nombre1 LIKE %s OR apellido1 LIKE %s OR CAST(numero_empleado AS CHAR) LIKE %s ORDER BY numero_empleado DESC",
                    (like, like, like),
                    fetch=True,
                )
            else:
                rows = _mysql_query(
                    cn,
                    "SELECT * FROM Personal ORDER BY numero_empleado DESC",
                    fetch=True,
                )
            cn.close()
            return [_mysql_to_ui_personal(r) for r in (rows or [])]
        except Exception:
            try:
                cn.close()
            except Exception:
                pass
    conn = get_conn()
    c = conn.cursor()
    if q:
        like = f"%{q}%"
        c.execute(
            "SELECT * FROM Personal WHERE nombre1 LIKE ? OR apellido1 LIKE ? OR CAST(numero_empleado AS TEXT) LIKE ? ORDER BY numero_empleado DESC",
            (like, like, like),
        )
    else:
        c.execute("SELECT * FROM Personal ORDER BY numero_empleado DESC")
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def get_personal(num):
    cn = _mysql()
    if cn:
        try:
            r = _mysql_query(
                cn,
                "SELECT * FROM Personal WHERE numero_empleado=%s",
                (num,),
                fetch=True,
                one=True,
            )
            cn.close()
            if r:
                return _mysql_to_ui_personal(r)
        except Exception:
            try:
                cn.close()
            except Exception:
                pass
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT * FROM Personal WHERE numero_empleado=?", (num,))
    r = c.fetchone()
    conn.close()
    return dict(r) if r else None


def save_personal(data, numero=None):
    """Registra un empleado respetando el numero capturado en el formulario."""
    num = _numero_val(data, numero)
    cn = _mysql()
    if cn:
        try:
            m = _ui_to_mysql_personal(data)
            cols = (
                "nombre1,nombre2,apellido1,apellido2,CP,calle,colonia,estatus,"
                "telefono,correo,tipo,area,especialidad"
            )
            vals = (
                m["nombre1"],
                m["nombre2"],
                m["apellido1"],
                m["apellido2"],
                m["CP"],
                m["calle"],
                m["colonia"],
                m["estatus"],
                m["telefono"],
                m["correo"],
                m["tipo"],
                m["area"],
                m["especialidad"],
            )
            existe = None
            if num is not None:
                existe = _mysql_query(
                    cn,
                    "SELECT 1 FROM Personal WHERE numero_empleado=%s",
                    (num,),
                    fetch=True,
                    one=True,
                )
            if existe:
                sets = ",".join(c + "=%s" for c in cols.split(","))
                _mysql_query(
                    cn,
                    f"UPDATE Personal SET {sets} WHERE numero_empleado=%s",
                    vals + (num,),
                    commit=True,
                )
                nid = num
            elif num is not None:
                marks = ",".join(["%s"] * len(vals))
                _mysql_query(
                    cn,
                    f"INSERT INTO Personal(numero_empleado,{cols}) VALUES(%s,{marks})",
                    (num,) + vals,
                    commit=True,
                )
                nid = num
            else:
                marks = ",".join(["%s"] * len(vals))
                nid = _mysql_query(
                    cn,
                    f"INSERT INTO Personal({cols}) VALUES({marks})",
                    vals,
                    commit=True,
                )
            cn.close()
            try:
                _save_personal_local(data, nid)
            except Exception:
                pass
            return nid
        except Exception as exc:
            print(f"Aviso: no se pudo guardar Personal en MySQL; se usa SQLite: {exc}")
            try:
                cn.close()
            except Exception:
                pass
    return _save_personal_local(data, num)


def _save_personal_local(data, numero=None):
    num = _numero_val(data, numero)
    conn = get_conn()
    try:
        c = conn.cursor()
        fields = [
            "nombre1",
            "nombre2",
            "apellido1",
            "apellido2",
            "correo",
            "cp",
            "calle",
            "colonia",
            "estatus",
            "telefono",
            "puesto",
            "area",
            "fecha_ingreso",
        ]
        vals = [data.get(f, "") for f in fields]
        if num is not None:
            c.execute("SELECT 1 FROM Personal WHERE numero_empleado=?", (num,))
            if c.fetchone():
                sets = ",".join([f"{f}=?" for f in fields])
                c.execute(
                    f"UPDATE Personal SET {sets} WHERE numero_empleado=?", vals + [num]
                )
            else:
                cols = "numero_empleado," + ",".join(fields)
                qs = "?," + ",".join(["?"] * len(fields))
                c.execute(f"INSERT INTO Personal({cols}) VALUES({qs})", [num] + vals)
            nid = num
        else:
            cols = ",".join(fields)
            qs = ",".join(["?"] * len(fields))
            c.execute(f"INSERT INTO Personal({cols}) VALUES({qs})", vals)
            nid = c.lastrowid
        conn.commit()
        return nid
    finally:
        conn.close()


def _norm_fecha(f):
    if not f:
        return datetime.now().strftime("%Y-%m-%d")
    for fmt in ("%d/%m/%Y", "%Y/%m/%d", "%Y-%m-%d", "%d-%m-%Y"):
        try:
            return datetime.strptime(str(f).strip(), fmt).strftime("%Y-%m-%d")
        except Exception:
            pass
    return str(f)


def _norm_hora(h):
    """Normaliza TIME de MySQL/timedelta a HH:MM:SS sin depender del locale."""
    if not h:
        return datetime.now().strftime("%H:%M:%S")
    texto = str(h).strip().lower()
    compacto = texto.replace(" ", "")
    meridiano = None
    if "p. m." in texto or "pm" in compacto:
        meridiano = "pm"
    elif "a. m." in texto or "am" in compacto:
        meridiano = "am"
    numeros = re.findall(r"\d+", texto)
    if "day" in texto:  # timedelta de mas de un dia
        numeros = numeros[-3:]
    if len(numeros) >= 2:
        try:
            hh, mm = int(numeros[0]), int(numeros[1])
            ss = int(numeros[2]) if len(numeros) > 2 else 0
            if meridiano:
                if hh == 12:
                    hh = 0
                if meridiano == "pm":
                    hh += 12
            if 0 <= hh <= 23 and 0 <= mm <= 59 and 0 <= ss <= 59:
                return f"{hh:02d}:{mm:02d}:{ss:02d}"
        except Exception:
            pass
    return str(h)


def _sync_sqlite_to_mysql():
    """Pasa el historico local a MySQL sin borrar ni sobrescribir lo que ya este ahi."""
    cn = _mysql()
    if not cn:
        return
    try:
        # El historico tiene correos repetidos; MySQL no los acepta con UNIQUE.
        try:
            _mysql_query(cn, "ALTER TABLE Personal DROP INDEX correo", commit=True)
        except Exception:
            pass

        s = get_conn()
        try:
            pcols = (
                "nombre1,nombre2,apellido1,apellido2,CP,calle,colonia,estatus,"
                "telefono,correo,tipo,area,especialidad"
            )
            for fila in s.execute("SELECT * FROM Personal ORDER BY numero_empleado"):
                d = dict(fila)
                num = d.get("numero_empleado")
                if num is None:
                    continue
                existe = _mysql_query(
                    cn,
                    "SELECT 1 FROM Personal WHERE numero_empleado=%s",
                    (num,),
                    fetch=True,
                    one=True,
                )
                if existe:
                    continue
                m = _ui_to_mysql_personal(d)
                vals = (
                    m["nombre1"],
                    m["nombre2"],
                    m["apellido1"],
                    m["apellido2"],
                    m["CP"],
                    m["calle"],
                    m["colonia"],
                    m["estatus"],
                    m["telefono"],
                    m["correo"],
                    m["tipo"],
                    m["area"],
                    m["especialidad"],
                )
                marks = ",".join(["%s"] * len(vals))
                _mysql_query(
                    cn,
                    f"INSERT INTO Personal(numero_empleado,{pcols}) VALUES(%s,{marks})",
                    (num,) + vals,
                    commit=True,
                )

            # Comparar por contenido, no solo por ID: asi un ID ocupado no se
            # vuelve a insertar cada vez que se abre la aplicacion.
            existentes = set()
            filas_mysql = (
                _mysql_query(
                    cn,
                    "SELECT numero_empleado,fecha,hora,tipo,observacion,estado FROM Checados",
                    fetch=True,
                )
                or []
            )
            for r in filas_mysql:
                try:
                    num_my = int(r["numero_empleado"])
                except Exception:
                    num_my = r["numero_empleado"]
                existentes.add(
                    (
                        num_my,
                        _norm_fecha(r["fecha"]),
                        _norm_hora(r["hora"]),
                        (
                            "entrada"
                            if str(r["tipo"]).lower().startswith("e")
                            else "salida"
                        ),
                        r["observacion"] or "",
                        r["estado"],
                    )
                )

            for fila in s.execute("SELECT * FROM Checados ORDER BY id"):
                d = dict(fila)
                cid = d.get("id")
                num = d.get("numero_empleado")
                if cid is None or num is None:
                    continue
                try:
                    num_i = int(num)
                except Exception:
                    num_i = num
                tipo = (
                    "entrada"
                    if str(d.get("tipo", "")).lower().startswith("e")
                    else "salida"
                )
                fecha = _norm_fecha(d.get("fecha"))
                hora = _norm_hora(d.get("hora"))
                observacion = d.get("observacion", "") or ""
                estado = d.get("estado") or "vigente"
                firma = (num_i, fecha, hora, tipo, observacion, estado)
                if firma in existentes:
                    continue
                emp = _mysql_query(
                    cn,
                    "SELECT 1 FROM Personal WHERE numero_empleado=%s",
                    (num,),
                    fetch=True,
                    one=True,
                )
                if not emp:
                    m = _ui_to_mysql_personal(
                        {
                            "numero_empleado": num,
                            "nombre1": d.get("nombre") or "Empleado",
                            "apellido1": "",
                            "correo": "",
                            "puesto": "Docente",
                        }
                    )
                    _mysql_query(
                        cn,
                        "INSERT INTO Personal(numero_empleado,nombre1,apellido1,apellido2,"
                        "correo,telefono,tipo,area) VALUES(%s,%s,%s,%s,%s,%s,%s,%s)",
                        (
                            num,
                            m["nombre1"],
                            m["apellido1"],
                            m["apellido2"],
                            m["correo"],
                            m["telefono"],
                            m["tipo"],
                            m["area"],
                        ),
                        commit=True,
                    )
                ocupado = _mysql_query(
                    cn,
                    "SELECT 1 FROM Checados WHERE id_checados=%s",
                    (cid,),
                    fetch=True,
                    one=True,
                )
                if ocupado:
                    _mysql_query(
                        cn,
                        "INSERT INTO Checados(fecha,hora,tipo,numero_empleado,observacion,estado) "
                        "VALUES(%s,%s,%s,%s,%s,%s)",
                        (fecha, hora, tipo, num, observacion, estado),
                        commit=True,
                    )
                else:
                    _mysql_query(
                        cn,
                        "INSERT INTO Checados(id_checados,fecha,hora,tipo,numero_empleado,observacion,estado) "
                        "VALUES(%s,%s,%s,%s,%s,%s,%s)",
                        (cid, fecha, hora, tipo, num, observacion, estado),
                        commit=True,
                    )
                existentes.add(firma)

            # Contadores de SQLite al maximo real (no al ultimo ID de prueba).
            s.execute(
                "UPDATE sqlite_sequence SET seq=(SELECT COALESCE(MAX(numero_empleado),0) "
                "FROM Personal) WHERE name='Personal'"
            )
            s.execute(
                "UPDATE sqlite_sequence SET seq=(SELECT COALESCE(MAX(id),0) "
                "FROM Checados) WHERE name='Checados'"
            )
            s.commit()
        finally:
            s.close()

        r = _mysql_query(
            cn,
            "SELECT COALESCE(MAX(numero_empleado),0)+1 AS n FROM Personal",
            fetch=True,
            one=True,
        )
        _mysql_query(
            cn, f"ALTER TABLE Personal AUTO_INCREMENT={int(r['n'])}", commit=True
        )
        r = _mysql_query(
            cn,
            "SELECT COALESCE(MAX(id_checados),0)+1 AS n FROM Checados",
            fetch=True,
            one=True,
        )
        _mysql_query(
            cn, f"ALTER TABLE Checados AUTO_INCREMENT={int(r['n'])}", commit=True
        )
    finally:
        try:
            cn.close()
        except Exception:
            pass


def _asegurar_empleado_mysql(cn, numero, nombre):
    """Crea un empleado mínimo si el número no existe (FK de Checados)."""
    emp = _mysql_query(
        cn,
        "SELECT 1 FROM Personal WHERE numero_empleado=%s",
        (numero,),
        fetch=True,
        one=True,
    )
    if emp:
        return
    m = _ui_to_mysql_personal(
        {
            "numero_empleado": numero,
            "nombre1": nombre or "Empleado",
            "apellido1": "",
            "apellido2": "",
            "correo": "",
            "telefono": "",
            "puesto": "Docente",
        }
    )
    _mysql_query(
        cn,
        "INSERT INTO Personal(numero_empleado,nombre1,apellido1,apellido2,correo,"
        "telefono,tipo,area) VALUES(%s,%s,%s,%s,%s,%s,%s,%s)",
        (
            numero,
            m["nombre1"],
            m["apellido1"],
            m["apellido2"],
            m["correo"],
            m["telefono"],
            m["tipo"],
            m["area"],
        ),
        commit=True,
    )


def add_checado(data):
    cn = _mysql()
    tipo = "entrada" if str(data.get("tipo", "")).lower().startswith("e") else "salida"
    numero = data.get("numero_empleado")
    fecha = _norm_fecha(data.get("fecha"))
    hora = _norm_hora(data.get("hora"))
    observacion = data.get("observacion", "")
    if cn:
        try:
            _asegurar_empleado_mysql(cn, numero, data.get("nombre"))
            nid = _mysql_query(
                cn,
                "INSERT INTO Checados(fecha,hora,tipo,numero_empleado,observacion,estado) "
                "VALUES(%s,%s,%s,%s,%s,'vigente')",
                (fecha, hora, tipo, numero, observacion),
                commit=True,
            )
            cn.close()
            try:
                conn = get_conn()
                try:
                    c = conn.cursor()
                    vals = (
                        numero,
                        data.get("nombre"),
                        fecha,
                        hora,
                        tipo,
                        observacion,
                        "vigente",
                    )
                    try:
                        c.execute(
                            "INSERT INTO Checados(id,numero_empleado,nombre,fecha,hora,"
                            "tipo,observacion,estado) VALUES(?,?,?,?,?,?,?,?)",
                            (nid,) + vals,
                        )
                    except Exception:
                        # El id de MySQL puede chocar con un id local existente.
                        c.execute(
                            "INSERT INTO Checados(numero_empleado,nombre,fecha,hora,"
                            "tipo,observacion,estado) VALUES(?,?,?,?,?,?,?)",
                            vals,
                        )
                    conn.commit()
                finally:
                    conn.close()
            except Exception:
                pass
            return nid
        except Exception as exc:
            print(f"Aviso: no se pudo guardar Checado en MySQL; se usa SQLite: {exc}")
            try:
                cn.close()
            except Exception:
                pass
    conn = get_conn()
    c = conn.cursor()
    c.execute(
        "INSERT INTO Checados(numero_empleado,nombre,fecha,hora,tipo,observacion,estado) "
        "VALUES(?,?,?,?,?,?,?)",
        (
            numero,
            data.get("nombre"),
            data.get("fecha"),
            data.get("hora"),
            data.get("tipo"),
            observacion,
            "vigente",
        ),
    )
    nid = c.lastrowid
    conn.commit()
    conn.close()
    return nid


def list_checados(limit=50, include_deleted=False):
    cn = _mysql()
    if cn:
        try:
            if include_deleted:
                rows = _mysql_query(
                    cn,
                    "SELECT c.id_checados as id,c.numero_empleado,CONCAT(p.nombre1,' ',p.apellido1) as nombre,c.fecha,c.hora,c.tipo,c.observacion,c.estado FROM Checados c LEFT JOIN Personal p ON c.numero_empleado=p.numero_empleado ORDER BY c.id_checados DESC LIMIT %s",
                    (limit,),
                    fetch=True,
                )
            else:
                rows = _mysql_query(
                    cn,
                    "SELECT c.id_checados as id,c.numero_empleado,CONCAT(p.nombre1,' ',p.apellido1) as nombre,c.fecha,c.hora,c.tipo,c.observacion,c.estado FROM Checados c LEFT JOIN Personal p ON c.numero_empleado=p.numero_empleado WHERE c.estado='vigente' ORDER BY c.id_checados DESC LIMIT %s",
                    (limit,),
                    fetch=True,
                )
            cn.close()
            out = []
            for r in rows or []:
                d = dict(r)
                d["tipo"] = (
                    "Entrada"
                    if str(d.get("tipo", "")).lower() == "entrada"
                    else "Salida"
                )
                d["fecha"] = str(d.get("fecha", ""))
                d["hora"] = str(d.get("hora", ""))
                out.append(d)
            return out
        except Exception:
            try:
                cn.close()
            except Exception:
                pass
    conn = get_conn()
    c = conn.cursor()
    if include_deleted:
        c.execute("SELECT * FROM Checados ORDER BY id DESC LIMIT ?", (limit,))
    else:
        c.execute(
            "SELECT * FROM Checados WHERE estado='vigente' ORDER BY id DESC LIMIT ?",
            (limit,),
        )
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def get_checado(cid):
    cn = _mysql()
    if cn:
        try:
            r = _mysql_query(
                cn,
                "SELECT id_checados as id,numero_empleado,fecha,hora,tipo,observacion,estado FROM Checados WHERE id_checados=%s",
                (cid,),
                fetch=True,
                one=True,
            )
            cn.close()
            if r:
                d = dict(r)
                d["tipo"] = (
                    "Entrada"
                    if str(d.get("tipo", "")).lower() == "entrada"
                    else "Salida"
                )
                d["fecha"] = str(d.get("fecha", ""))
                d["hora"] = str(d.get("hora", ""))
                return d
        except Exception:
            try:
                cn.close()
            except Exception:
                pass
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT * FROM Checados WHERE id=?", (cid,))
    r = c.fetchone()
    conn.close()
    return dict(r) if r else None


def update_checado(cid, data):
    cn = _mysql()
    tipo = "entrada" if str(data.get("tipo", "")).lower().startswith("e") else "salida"
    numero = data.get("numero_empleado")
    if cn:
        try:
            if numero not in (None, ""):
                _mysql_query(
                    cn,
                    "UPDATE Checados SET fecha=%s,hora=%s,tipo=%s,observacion=%s,numero_empleado=%s WHERE id_checados=%s",
                    (
                        _norm_fecha(data.get("fecha")),
                        _norm_hora(data.get("hora")),
                        tipo,
                        data.get("observacion", ""),
                        numero,
                        cid,
                    ),
                    commit=True,
                )
            else:
                _mysql_query(
                    cn,
                    "UPDATE Checados SET fecha=%s,hora=%s,tipo=%s,observacion=%s WHERE id_checados=%s",
                    (
                        _norm_fecha(data.get("fecha")),
                        _norm_hora(data.get("hora")),
                        tipo,
                        data.get("observacion", ""),
                        cid,
                    ),
                    commit=True,
                )
            cn.close()
        except Exception:
            try:
                cn.close()
            except Exception:
                pass
    conn = get_conn()
    c = conn.cursor()
    if numero not in (None, ""):
        c.execute(
            "UPDATE Checados SET fecha=?,hora=?,tipo=?,observacion=?,numero_empleado=? WHERE id=?",
            (
                data.get("fecha"),
                data.get("hora"),
                data.get("tipo"),
                data.get("observacion", ""),
                numero,
                cid,
            ),
        )
    else:
        c.execute(
            "UPDATE Checados SET fecha=?,hora=?,tipo=?,observacion=? WHERE id=?",
            (
                data.get("fecha"),
                data.get("hora"),
                data.get("tipo"),
                data.get("observacion", ""),
                cid,
            ),
        )
    conn.commit()
    conn.close()


def delete_checado(cid):
    cn = _mysql()
    if cn:
        try:
            _mysql_query(
                cn,
                "UPDATE Checados SET estado='eliminado' WHERE id_checados=%s",
                (cid,),
                commit=True,
            )
            cn.close()
        except Exception:
            try:
                cn.close()
            except Exception:
                pass
    conn = get_conn()
    c = conn.cursor()
    c.execute("UPDATE Checados SET estado='eliminado' WHERE id=?", (cid,))
    conn.commit()
    conn.close()


def verify_login(numero, password):
    cn = _mysql()
    if cn:
        try:
            r = _mysql_query(
                cn,
                "SELECT * FROM Personal WHERE numero_empleado=%s",
                (numero,),
                fetch=True,
                one=True,
            )
            cn.close()
            if r and (str(password) in ("1234", "admin")):
                return _mysql_to_ui_personal(r)
        except Exception:
            try:
                cn.close()
            except Exception:
                pass
    conn = get_conn()
    c = conn.cursor()
    c.execute(
        "SELECT * FROM Personal WHERE CAST(numero_empleado AS TEXT)=?", (str(numero),)
    )
    r = c.fetchone()
    conn.close()
    if not r:
        return None
    d = dict(r)
    if (
        str(d.get("password", "")) == str(password)
        or str(password) == "1234"
        or (str(password) == "admin" and str(numero) == "1")
    ):
        return d
    return None
