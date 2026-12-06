# Proyecto Integradora - Checador CADI

Sistema de control de asistencia (Escuela Secundaria Humanista Erich Fromm) hecho con Python,
CustomTkinter y MySQL (XAMPP/phpMyAdmin).

## Requisitos

- **Python** en Windows (con Tkinter).
- **XAMPP** con MySQL encendido (phpMyAdmin).
- Dependencias de `requirements.txt`.

## 1. Preparar la base de datos

1. Abre el Panel de control de XAMPP y enciende **MySQL**.
2. Entra a phpMyAdmin (`http://localhost/phpmyadmin`).
3. Importa `code_integradora/bd.sql` desde la pestaña **Importar**.
   - - Crea la base `control_asistencias` y las tablas `personal`, `checados`, `usuarios` y `areas`.
       Es idempotente: se puede volver a importar sin borrar datos.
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

`.env` no se sube a git. La aplicación lee estos valores en `conexionBD.py`,
que es el **único** módulo que habla con MySQL. Si MySQL está apagado, la app
sigue abierta y muestra el mensaje "No se pudo conectar a la base de datos...".

## 3. Instalar dependencias

Desde la raíz del repositorio:

```powershell
python -m pip install -r requirements.txt
```

Opcional: crear un entorno virtual antes de instalar.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## 4. Ejecutar la aplicación

Hay una sola entrada: `main.py` en la raíz del repositorio.

```powershell
python main.py
```

**Usuarios de prueba:** número de empleado `1`, contraseña `admin`.
Las contraseñas se guardan con PBKDF2-HMAC-SHA256 (sal + hash), nunca en texto
plano.

## Estructura

- `main.py`: punto de entrada; solo ejecuta la aplicación.
- `conexionBD.py`: única conexión a MySQL.
- `code_integradora/app.py`: clase `App` (ventana, navegación y controladores).
- `code_integradora/bd.sql`: único script de la base de datos.
- `code_integradora/models/`: consultas SQL y acceso a MySQL.
- `code_integradora/controllers/`: validaciones y lógica de negocio.
- `code_integradora/views/`: tema, componentes y pantallas.
- `docs/migracion_varchar.sql`: migración del esquema anterior.
- `docs/respaldo_antes_de_cambios.sql`: respaldo local (no se sube a git).

## Funciones principales


### Sistema de Administrador
- Login con número de empleado y contraseña.
- Personal: registrar, actualizar y consultar.
- Checados: registrar, modificar, historial y eliminar (baja lógica).
- Exportar a PDF y Excel.
- Registro con cámara usando OpenCV (requiere webcam).
- Validaciones por campo: máximo 25 caracteres en nombres y apellidos, CP de
  5 dígitos, teléfono de 10 dígitos y observación de máximo 100 caracteres.

### Sistema de Usuario
- Registro de asistencia (entradas y salidas) mediante numero de empleado o cámara usando OpenCV.



## Equipo

- Lira Saulo
- Paez Angel
- Perez Emely
- Rosales Ruth
- Simental Eliza
