"""Almacenamiento de datos: intenta MySQL (si disponible) y usa SQLite local como respaldo."""
import os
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
    conn = get_conn(); c = conn.cursor()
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
        c.execute("INSERT INTO Personal(nombre1,apellido1,estatus,puesto,area,password) VALUES(?,?,?,?,?,?)",
                  ("Admin","Sistema","Matutino","Administrativo","General","admin"))
    conn.commit(); conn.close()

# --- MySQL helpers (opcional) ---
def _mysql():
    try:
        import mysql.connector
        from dotenv import load_dotenv
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        load_dotenv(os.path.join(base, ".env"))
        cn = mysql.connector.connect(
            host=os.getenv('DB_HOST', '127.0.0.1'),
            port=os.getenv('DB_PORT', '3307'),
            user=os.getenv('DB_USER', 'root'),
            password=os.getenv('MYSQL_ROOT_PASSWORD'),
            database=os.getenv('MYSQL_DATABASE'),
            connection_timeout=2,
        )
        return cn
    except Exception:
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
    puesto = (data.get('puesto') or '').strip().lower()
    tipo = 'administrativo' if 'admin' in puesto else 'docente'
    estatus_ui = (data.get('estatus') or '').strip().lower()
    estatus = 'activo' if estatus_ui in ('activo','matutino','vespertino','') else 'inactivo'
    return {
        'nombre1': data.get('nombre1') or '',
        'nombre2': data.get('nombre2') or None,
        'apellido1': data.get('apellido1') or '',
        'apellido2': data.get('apellido2') or '',
        'CP': data.get('cp') or None,
        'calle': data.get('calle') or None,
        'colonia': data.get('colonia') or None,
        'estatus': estatus,
        'telefono': data.get('telefono') or '',
        'correo': data.get('correo') or f"emp{int(datetime.now().timestamp())}@local",
        'tipo': tipo,
        'area': data.get('area') or data.get('puesto') or 'General',
        'especialidad': data.get('fecha_ingreso') or data.get('estatus') or None,
    }

def _mysql_to_ui_personal(r):
    if not r: return None
    d = dict(r)
    return {
        'numero_empleado': d.get('numero_empleado'),
        'nombre1': d.get('nombre1',''), 'nombre2': d.get('nombre2') or '',
        'apellido1': d.get('apellido1',''), 'apellido2': d.get('apellido2') or '',
        'correo': d.get('correo',''), 'cp': d.get('CP') or d.get('cp') or '',
        'calle': d.get('calle') or '', 'colonia': d.get('colonia') or '',
        'estatus': d.get('especialidad') or d.get('estatus') or '',
        'telefono': d.get('telefono',''),
        'puesto': d.get('tipo',''), 'area': d.get('area',''),
        'fecha_ingreso': d.get('especialidad') or '',
        'password': '1234',
    }

# --- API ---
def list_personal(q=""):
    cn = _mysql()
    if cn:
        try:
            if q:
                like=f"%{q}%"
                rows=_mysql_query(cn, "SELECT * FROM Personal WHERE nombre1 LIKE %s OR apellido1 LIKE %s OR CAST(numero_empleado AS CHAR) LIKE %s ORDER BY numero_empleado DESC", (like,like,like), fetch=True)
            else:
                rows=_mysql_query(cn, "SELECT * FROM Personal ORDER BY numero_empleado DESC", fetch=True)
            cn.close()
            return [_mysql_to_ui_personal(r) for r in (rows or [])]
        except Exception:
            try: cn.close()
            except Exception: pass
    conn=get_conn(); c=conn.cursor()
    if q:
        like=f"%{q}%"
        c.execute("SELECT * FROM Personal WHERE nombre1 LIKE ? OR apellido1 LIKE ? OR CAST(numero_empleado AS TEXT) LIKE ? ORDER BY numero_empleado DESC",(like,like,like))
    else:
        c.execute("SELECT * FROM Personal ORDER BY numero_empleado DESC")
    rows=[dict(r) for r in c.fetchall()]; conn.close(); return rows

def get_personal(num):
    cn = _mysql()
    if cn:
        try:
            r=_mysql_query(cn, "SELECT * FROM Personal WHERE numero_empleado=%s", (num,), fetch=True, one=True)
            cn.close()
            if r: return _mysql_to_ui_personal(r)
        except Exception:
            try: cn.close()
            except Exception: pass
    conn=get_conn(); c=conn.cursor(); c.execute("SELECT * FROM Personal WHERE numero_empleado=?",(num,))
    r=c.fetchone(); conn.close(); return dict(r) if r else None

def save_personal(data, numero=None):
    cn = _mysql()
    if cn:
        try:
            m=_ui_to_mysql_personal(data)
            if numero:
                _mysql_query(cn, "UPDATE Personal SET nombre1=%s,nombre2=%s,apellido1=%s,apellido2=%s,CP=%s,calle=%s,colonia=%s,estatus=%s,telefono=%s,correo=%s,tipo=%s,area=%s,especialidad=%s WHERE numero_empleado=%s",
                             (m['nombre1'],m['nombre2'],m['apellido1'],m['apellido2'],m['CP'],m['calle'],m['colonia'],m['estatus'],m['telefono'],m['correo'],m['tipo'],m['area'],m['especialidad'],numero), commit=True)
                nid=numero
            else:
                nid=_mysql_query(cn, "INSERT INTO Personal(nombre1,nombre2,apellido1,apellido2,CP,calle,colonia,estatus,telefono,correo,tipo,area,especialidad) VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                             (m['nombre1'],m['nombre2'],m['apellido1'],m['apellido2'],m['CP'],m['calle'],m['colonia'],m['estatus'],m['telefono'],m['correo'],m['tipo'],m['area'],m['especialidad']), commit=True)
            cn.close()
            try: _save_personal_local(data, nid)
            except Exception: pass
            return nid
        except Exception:
            try: cn.close()
            except Exception: pass
    return _save_personal_local(data, numero)

def _save_personal_local(data, numero=None):
    conn=get_conn(); c=conn.cursor()
    fields=["nombre1","nombre2","apellido1","apellido2","correo","cp","calle","colonia","estatus","telefono","puesto","area","fecha_ingreso"]
    vals=[data.get(f,"") for f in fields]
    if numero:
        c.execute("SELECT 1 FROM Personal WHERE numero_empleado=?", (numero,))
        if c.fetchone():
            sets=",".join([f"{f}=?" for f in fields])
            c.execute(f"UPDATE Personal SET {sets} WHERE numero_empleado=?", vals+[numero])
        else:
            cols="numero_empleado,"+",".join(fields); qs="?,"+",".join(["?"]*len(fields))
            c.execute(f"INSERT INTO Personal({cols}) VALUES({qs})", [numero]+vals)
        nid=numero
    else:
        cols=",".join(fields); qs=",".join(["?"]*len(fields))
        c.execute(f"INSERT INTO Personal({cols}) VALUES({qs})", vals)
        nid=c.lastrowid
    conn.commit(); conn.close(); return nid

def _norm_fecha(f):
    if not f: return datetime.now().strftime('%Y-%m-%d')
    for fmt in ('%d/%m/%Y','%Y-%m-%d','%d-%m-%Y'):
        try: return datetime.strptime(str(f).strip(), fmt).strftime('%Y-%m-%d')
        except Exception: pass
    return str(f)

def _norm_hora(h):
    if not h: return datetime.now().strftime('%H:%M:%S')
    s=str(h).strip().lower().replace('a. m.','am').replace('p. m.','pm').replace(' ', '')
    for fmt in ('%I:%M:%S%p','%I:%M%p','%H:%M:%S','%H:%M'):
        try: return datetime.strptime(s, fmt).strftime('%H:%M:%S')
        except Exception: pass
    return str(h)

def add_checado(data):
    cn = _mysql()
    tipo = 'entrada' if str(data.get('tipo','')).lower().startswith('e') else 'salida'
    if cn:
        try:
            nid=_mysql_query(cn, "INSERT INTO Checados(fecha,hora,tipo,numero_empleado,observacion,estado) VALUES(%s,%s,%s,%s,%s,'vigente')",
                             (_norm_fecha(data.get('fecha')), _norm_hora(data.get('hora')), tipo, data.get('numero_empleado'), data.get('observacion','')), commit=True)
            cn.close()
            try:
                conn=get_conn(); c=conn.cursor()
                c.execute("INSERT INTO Checados(id,numero_empleado,nombre,fecha,hora,tipo,observacion,estado) VALUES(?,?,?,?,?,?,?,?)",
                          (nid,data.get('numero_empleado'),data.get('nombre'),data.get('fecha'),data.get('hora'),data.get('tipo'),data.get('observacion',''),'vigente'))
                conn.commit(); conn.close()
            except Exception: pass
            return nid
        except Exception:
            try: cn.close()
            except Exception: pass
    conn=get_conn(); c=conn.cursor()
    c.execute("INSERT INTO Checados(numero_empleado,nombre,fecha,hora,tipo,observacion,estado) VALUES(?,?,?,?,?,?,?)",
              (data.get('numero_empleado'),data.get('nombre'),data.get('fecha'),data.get('hora'),data.get('tipo'),data.get('observacion',''),"vigente"))
    nid=c.lastrowid; conn.commit(); conn.close(); return nid

def list_checados(limit=50, include_deleted=False):
    cn = _mysql()
    if cn:
        try:
            if include_deleted:
                rows=_mysql_query(cn, "SELECT c.id_checados as id,c.numero_empleado,CONCAT(p.nombre1,' ',p.apellido1) as nombre,c.fecha,c.hora,c.tipo,c.observacion,c.estado FROM Checados c LEFT JOIN Personal p ON c.numero_empleado=p.numero_empleado ORDER BY c.id_checados DESC LIMIT %s", (limit,), fetch=True)
            else:
                rows=_mysql_query(cn, "SELECT c.id_checados as id,c.numero_empleado,CONCAT(p.nombre1,' ',p.apellido1) as nombre,c.fecha,c.hora,c.tipo,c.observacion,c.estado FROM Checados c LEFT JOIN Personal p ON c.numero_empleado=p.numero_empleado WHERE c.estado='vigente' ORDER BY c.id_checados DESC LIMIT %s", (limit,), fetch=True)
            cn.close()
            out=[]
            for r in (rows or []):
                d=dict(r)
                d['tipo']='Entrada' if str(d.get('tipo','')).lower()=='entrada' else 'Salida'
                d['fecha']=str(d.get('fecha','')); d['hora']=str(d.get('hora',''))
                out.append(d)
            return out
        except Exception:
            try: cn.close()
            except Exception: pass
    conn=get_conn(); c=conn.cursor()
    if include_deleted:
        c.execute("SELECT * FROM Checados ORDER BY id DESC LIMIT ?",(limit,))
    else:
        c.execute("SELECT * FROM Checados WHERE estado='vigente' ORDER BY id DESC LIMIT ?",(limit,))
    rows=[dict(r) for r in c.fetchall()]; conn.close(); return rows

def get_checado(cid):
    cn=_mysql()
    if cn:
        try:
            r=_mysql_query(cn, "SELECT id_checados as id,numero_empleado,fecha,hora,tipo,observacion,estado FROM Checados WHERE id_checados=%s",(cid,),fetch=True,one=True)
            cn.close()
            if r:
                d=dict(r); d['tipo']='Entrada' if str(d.get('tipo','')).lower()=='entrada' else 'Salida'
                d['fecha']=str(d.get('fecha','')); d['hora']=str(d.get('hora','')); return d
        except Exception:
            try: cn.close()
            except Exception: pass
    conn=get_conn(); c=conn.cursor(); c.execute("SELECT * FROM Checados WHERE id=?",(cid,))
    r=c.fetchone(); conn.close(); return dict(r) if r else None

def update_checado(cid, data):
    cn=_mysql(); tipo='entrada' if str(data.get('tipo','')).lower().startswith('e') else 'salida'
    if cn:
        try:
            _mysql_query(cn, "UPDATE Checados SET fecha=%s,hora=%s,tipo=%s,observacion=%s WHERE id_checados=%s",
                         (_norm_fecha(data.get('fecha')), _norm_hora(data.get('hora')), tipo, data.get('observacion',''), cid), commit=True)
            cn.close()
        except Exception:
            try: cn.close()
            except Exception: pass
    conn=get_conn(); c=conn.cursor()
    c.execute("UPDATE Checados SET fecha=?,hora=?,tipo=?,observacion=? WHERE id=?",
              (data.get('fecha'),data.get('hora'),data.get('tipo'),data.get('observacion',''),cid))
    conn.commit(); conn.close()

def delete_checado(cid):
    cn=_mysql()
    if cn:
        try:
            _mysql_query(cn, "UPDATE Checados SET estado='eliminado' WHERE id_checados=%s",(cid,),commit=True)
            cn.close()
        except Exception:
            try: cn.close()
            except Exception: pass
    conn=get_conn(); c=conn.cursor(); c.execute("UPDATE Checados SET estado='eliminado' WHERE id=?",(cid,))
    conn.commit(); conn.close()

def verify_login(numero, password):
    cn=_mysql()
    if cn:
        try:
            r=_mysql_query(cn, "SELECT * FROM Personal WHERE numero_empleado=%s",(numero,),fetch=True,one=True)
            cn.close()
            if r and (str(password) in ('1234','admin')):
                return _mysql_to_ui_personal(r)
        except Exception:
            try: cn.close()
            except Exception: pass
    conn=get_conn(); c=conn.cursor()
    c.execute("SELECT * FROM Personal WHERE CAST(numero_empleado AS TEXT)=?",(str(numero),))
    r=c.fetchone(); conn.close()
    if not r: return None
    d=dict(r)
    if str(d.get('password',''))==str(password) or str(password)=='1234' or (str(password)=='admin' and str(numero)=='1'):
        return d
    return None
