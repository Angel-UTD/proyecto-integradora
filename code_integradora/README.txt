Sistema CADI - Control de asistencia
====================================

Sistema de escritorio en Python + CustomTkinter para registrar personal,
registrar entradas/salidas (incluida captura de rostro con OpenCV), consultar
el historial y exportar reportes en Excel o PDF.

Estructura de carpetas
----------------------

code_integradora/
├── __pycache__/              (lo genera Python; NO se sube a git)
├── controllers/
│   ├── __init__.py
│   ├── auth_controller.py        login y sesión
│   ├── empleado_controller.py    registrar, actualizar y consultar personal
│   ├── checado_controller.py     registrar, modificar, historial y eliminar checados
│   ├── reporte_controller.py     exportar PDF y Excel
│   └── camara_controller.py      todo lo de OpenCV (captura de rostro y registro con cámara)
├── models/
│   ├── __init__.py
│   ├── usuario_model.py
│   ├── empleado_model.py
│   ├── checado_model.py
│   └── data_store.py             consultas SQL compartidas por los modelos
├── views/
│   ├── __init__.py
│   ├── assets/                   íconos, fuentes (Roboto) e imágenes (logos)
│   ├── components/               sidebar, barra superior, tablas, dialogos.py, helpers compartidos
│   ├── login_view.py             01 Inicio de sesión
│   ├── menu_view.py              02 Personal o Checados
│   ├── personal_registrar_view.py        03
│   ├── personal_actualizar_view.py       04
│   ├── personal_consultar_view.py        05
│   ├── checados_registrar_view.py        06
│   ├── checados_modificar_view.py        07
│   ├── checados_historial_view.py        08
│   ├── checados_eliminar_view.py         09
│   └── ayuda_view.py                     10
├── bd.sql
├── conexionBD.py
├── main.py
└── README.txt

Instalación
-----------

Se recomienda Python 3.12 en Windows. Desde la raíz del repositorio:

    py -3.12 -m pip install -r requirements.txt

Si usas un entorno virtual o no tienes el launcher "py":

    python -m pip install -r requirements.txt

La cámara usa cv2.face (LBPH); si tu instalación de OpenCV no lo incluye,
instala también:

    python -m pip install opencv-contrib-python numpy

Preparación de la base de datos (Docker)
----------------------------------------

1. En la raíz del repositorio está docker-compose.yml: crea el contenedor
   asistencia_db con MySQL 8.0 y publica el puerto 3307 del host:

       docker compose up -d

   Comprueba que esté activo con:

       docker compose ps

   La primera vez Docker ejecuta db/init.sql, que crea Personal y Checados
   con el esquema actual e inserta el empleado 1 (Admin / Sistema). El
   volumen datos_mysql conserva los datos entre reinicios.

2. Copia .env.example a .env en la raíz del repositorio. Los valores ya
   coinciden con los defaults del compose; cámbialos solo si modificaste
   docker-compose.yml:

       DB_HOST=127.0.0.1
       DB_PORT=3307
       DB_USER=root
       MYSQL_ROOT_PASSWORD=root
       MYSQL_DATABASE=control_asistencias

3. conexionBD.py lee ese .env y se conecta a 127.0.0.1:3307. No hace falta
   ejecutar bd.sql a mano: si las tablas no existen, conexionBD.py crea el
   esquema desde code_integradora/bd.sql.

4. Si el contenedor ya se creó con un init.sql anterior, Docker NO vuelve a
   ejecutar el script de inicialización (solo lo hace con el volumen vacío).
   Para aplicar el usuario de prueba desde cero, se puede levantar de nuevo:

       docker compose down -v
       docker compose up -d

   Ojo: "-v" borra el volumen y, por tanto, los datos guardados.

5. Sin Docker, el sistema intenta el MariaDB local en el puerto 3306 y, como
   último respaldo, usa la base SQLite local en views/assets/datos/local.db.
   Las carpetas views/assets/faces y views/assets/datos se crean solas y no
   se suben a git. Si quieres usar Docker, asegúrate de que el contenedor
   esté activo antes de abrir la app.

 Ejecución
----------

Desde la raíz del repositorio:

    python main.py

El wrapper detecta si el intérprete tiene bloqueado _tkinter y relanza con
py -3.12 automáticamente. También puedes entrar a code_integradora y ejecutar:

    py -3.12 main.py

Usuarios de prueba existentes
-----------------------------

- Número de empleado 1 (Admin / Sistema). Contraseñas aceptadas por el
  sistema para ese usuario: "admin" o "1234".
- Para cualquier otro personal ya registrado, el sistema acepta la
  contraseña "1234" (comportamiento actual de verify_login).

Notas
-----

- Las vistas no escriben SQL: envían los datos a los controladores, y estos
  llaman a los modelos. Solo conexionBD.py importa los conectores de BD.
- Las imágenes, fuentes e íconos se resuelven con
  views/components/rutas.py -> ruta_asset(*partes), sin depender del
  directorio desde el que se ejecute el programa.
- El reconocimiento facial necesita permisos de cámara y modelos capturados
  previamente desde Personal > Registrar > Capturar rostro.
