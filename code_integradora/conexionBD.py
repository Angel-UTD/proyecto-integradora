import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()

try:
    conexion = mysql.connector.connect(
        host ='127.0.0.1',
        port = '3307',
        user = 'root',
        password = os.getenv('MYSQL_ROOT_PASSWORD'),
        database = os.getenv('MYSQL_DATABASE')
    )
    cursor = conexion.cursor(buffered=True)

except mysql.connector.Error:
    conexion = None
    cursor = None
    print("... ¡Por el momento no es posible conectarse a la base de datos, porfavot intentelo mas tarde! ...")

