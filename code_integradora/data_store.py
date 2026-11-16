"""Almacenamiento simple local (SQLite) para funcionamiento sin MySQL."""
import sqlite3, os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "local.db")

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
    # seed admin
    c.execute("SELECT COUNT(*) as n FROM Personal")
    if c.fetchone()["n"] == 0:
        c.execute("INSERT INTO Personal(nombre1,apellido1,estatus,puesto,area,password) VALUES(?,?,?,?,?,?)",
                  ("Admin","Sistema","activo","Administrativo","General","admin"))
    conn.commit(); conn.close()

def list_personal(q=""):
    conn=get_conn(); c=conn.cursor()
    if q:
        like=f"%{q}%"
        c.execute("SELECT * FROM Personal WHERE nombre1 LIKE ? OR apellido1 LIKE ? OR CAST(numero_empleado AS TEXT) LIKE ? ORDER BY numero_empleado DESC",(like,like,like))
    else:
        c.execute("SELECT * FROM Personal ORDER BY numero_empleado DESC")
    rows=[dict(r) for r in c.fetchall()]; conn.close(); return rows

def get_personal(num):
    conn=get_conn(); c=conn.cursor(); c.execute("SELECT * FROM Personal WHERE numero_empleado=?",(num,))
    r=c.fetchone(); conn.close(); return dict(r) if r else None

def save_personal(data, numero=None):
    conn=get_conn(); c=conn.cursor()
    fields=["nombre1","nombre2","apellido1","apellido2","correo","cp","calle","colonia","estatus","telefono","puesto","area","fecha_ingreso"]
    vals=[data.get(f,"") for f in fields]
    if numero:
        sets=",".join([f"{f}=?" for f in fields])
        c.execute(f"UPDATE Personal SET {sets} WHERE numero_empleado=?", vals+[numero])
        nid=numero
    else:
        cols=",".join(fields); qs=",".join(["?"]*len(fields))
        c.execute(f"INSERT INTO Personal({cols}) VALUES({qs})", vals)
        nid=c.lastrowid
    conn.commit(); conn.close(); return nid

def add_checado(data):
    conn=get_conn(); c=conn.cursor()
    c.execute("INSERT INTO Checados(numero_empleado,nombre,fecha,hora,tipo,observacion,estado) VALUES(?,?,?,?,?,?,?)",
              (data.get("numero_empleado"),data.get("nombre"),data.get("fecha"),data.get("hora"),data.get("tipo"),data.get("observacion",""),"vigente"))
    nid=c.lastrowid; conn.commit(); conn.close(); return nid

def list_checados(limit=50, include_deleted=False):
    conn=get_conn(); c=conn.cursor()
    if include_deleted:
        c.execute("SELECT * FROM Checados ORDER BY id DESC LIMIT ?",(limit,))
    else:
        c.execute("SELECT * FROM Checados WHERE estado='vigente' ORDER BY id DESC LIMIT ?",(limit,))
    rows=[dict(r) for r in c.fetchall()]; conn.close(); return rows

def get_checado(cid):
    conn=get_conn(); c=conn.cursor(); c.execute("SELECT * FROM Checados WHERE id=?",(cid,))
    r=c.fetchone(); conn.close(); return dict(r) if r else None

def update_checado(cid, data):
    conn=get_conn(); c=conn.cursor()
    c.execute("UPDATE Checados SET fecha=?,hora=?,tipo=?,observacion=? WHERE id=?",
              (data.get("fecha"),data.get("hora"),data.get("tipo"),data.get("observacion",""),cid))
    conn.commit(); conn.close()

def delete_checado(cid):
    conn=get_conn(); c=conn.cursor(); c.execute("UPDATE Checados SET estado='eliminado' WHERE id=?",(cid,))
    conn.commit(); conn.close()

def verify_login(numero, password):
    conn=get_conn(); c=conn.cursor()
    c.execute("SELECT * FROM Personal WHERE CAST(numero_empleado AS TEXT)=?",(str(numero),))
    r=c.fetchone(); conn.close()
    if not r: return None
    d=dict(r)
    if str(d.get("password",""))==str(password) or (password=="admin" and str(numero)=="1"):
        return d
    # allow default 1234 for demo
    if str(password)=="1234":
        return d
    return None
