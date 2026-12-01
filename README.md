# Proyecto Integradora - Checador CADI

Sistema de control de asistencia (Secundaria) hecho con Python 3.12,
CustomTkinter y MySQL (XAMPP/phpMyAdmin).

## Requisitos

- **Python 3.12** en Windows. Si tu `python` es de otra versión sin Tkinter,
  `code_integradora/main.py` se relanza solo con `py -3.12` cuando está
  disponible.
- **XAMPP** con MySQL encendido (phpMyAdmin).
- Dependencias de `requirements.txt`.

## 1. Preparar la base de datos

1. Abre el Panel de control de XAMPP y enciende **MySQL**.
2. Entra a phpMyAdmin (`http://localhost/phpmyadmin`).
3. Importa `code_integradora/bd.sql` desde la pestaña **Importar**.
   - Crea la base `control_asistencias` y las tablas `personal`, `checados`
     y `usuarios`. Es idempotente: se puede volver a importar sin borrar datos.
   - También crea el usuario de prueba **No. 1 / contraseña `admin`**.
4. Si ya tenías una base con el esquema anterior, importa además
   `docs/migracion_varchar.sql`. Ajusta las columnas a los límites nuevos y
   agrega la tabla `usuarios` sin borrar filas.

## 2. Configurar la conexión

Copia `.env.example` como `.env` en la raíz del repositorio y ajusta tus datos:

```env
DB_HOST=127.0.0.1
DB_PORT=3306
DB_NAME=control_asistencias
DB_USER=root
DB_PASSWORD=
```

`.env` no se sube a git. La aplicación lee estos valores en
`code_integradora/conexionBD.py`, que es el **único** módulo que habla con
MySQL. Si MySQL está apagado, la app sigue abierta y muestra el mensaje
"No se pudo conectar a la base de datos...".

## 3. Instalar dependencias

Desde la raíz del repositorio:

```powershell
py -3.12 -m pip install -r requirements.txt
```

Opcional: crear un entorno virtual antes de instalar.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## 4. Ejecutar la aplicación

Hay una sola entrada: `code_integradora/main.py`.

```powershell
cd code_integradora
py -3.12 main.py
```

Si tu `python` apunta a Python 3.12, también funciona `python main.py`.

**Usuarios de prueba:** número de empleado `1`, contraseña `admin`.
Las contraseñas se guardan con PBKDF2-HMAC-SHA256 (sal + hash), nunca en texto
plano.

## Estructura

- `code_integradora/main.py`: punto de entrada (CustomTkinter).
- `code_integradora/conexionBD.py`: única conexión a MySQL.
- `code_integradora/bd.sql`: único script de la base de datos.
- `code_integradora/models/`: consultas SQL y acceso a MySQL.
- `code_integradora/controllers/`: validaciones y lógica de negocio.
- `code_integradora/views/`: tema, componentes y pantallas.
- `docs/migracion_varchar.sql`: migración del esquema anterior.
- `docs/respaldo_antes_de_cambios.sql`: respaldo local (no se sube a git).

## Funciones principales

- Login con número de empleado y contraseña.
- Personal: registrar, actualizar y consultar.
- Checados: registrar, modificar, historial y eliminar (baja lógica).
- Exportar a PDF y Excel.
- Registro con cámara usando OpenCV (requiere webcam).
- Validaciones por campo: máximo 25 caracteres en nombres y apellidos, CP de
  5 dígitos, teléfono de 10 dígitos y observación de máximo 100 caracteres.

## Equipo

- Lira Saulo
- Paez Angel
- Perez Emely
- Rosales Ruth
- Simental Eliza
