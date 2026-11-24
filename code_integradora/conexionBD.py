import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()

try:
    host = os.getenv("DB_HOST", "127.0.0.1")
    port = int(os.getenv("DB_PORT", "3306") or 3306)
    user = os.getenv("DB_USER", "root")
    password = os.getenv("MYSQL_ROOT_PASSWORD", "")
    database = os.getenv("MYSQL_DATABASE", "control_asistencias")
    safe_db = database.replace("`", "``")

    temp = mysql.connector.connect(host=host, port=port, user=user, password=password)
    tcur = temp.cursor()
    tcur.execute(f"CREATE DATABASE IF NOT EXISTS `{safe_db}`")
    tcur.close()
    temp.commit()
    temp.close()

    conexion = mysql.connector.connect(
        host=host, port=port, user=user, password=password, database=database
    )
    cursor = conexion.cursor(buffered=True)
    cursor.execute("""CREATE TABLE IF NOT EXISTS Personal(
        numero_empleado INT AUTO_INCREMENT PRIMARY KEY,
        nombre1 VARCHAR(50) NOT NULL,
        nombre2 VARCHAR(50),
        apellido1 VARCHAR(50) NOT NULL,
        apellido2 VARCHAR(50) NOT NULL,
        CP VARCHAR(10),
        calle VARCHAR(50),
        colonia VARCHAR(50),
        estatus ENUM('activo', 'inactivo') NOT NULL DEFAULT 'activo',
        telefono VARCHAR(20) NOT NULL,
        correo VARCHAR(100) NOT NULL UNIQUE,
        tipo ENUM('docente', 'administrativo') NOT NULL,
        area VARCHAR(50) NOT NULL,
        especialidad VARCHAR(50)
    )""")
    cursor.execute("""CREATE TABLE IF NOT EXISTS Checados(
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
    conexion.commit()

except Exception as e:
    conexion = None
    cursor = None
    print(
        f"... ¡Por el momento no es posible conectarse a la base de datos, intentelo mas tarde! ... ({e})"
    )
