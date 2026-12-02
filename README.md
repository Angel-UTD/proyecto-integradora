# Proyecto Integradora - Checador CADI

Sistema de control de asistencia (Secundaria) hecho con Python,
CustomTkinter y MySQL (XAMPP/phpMyAdmin).

## Requisitos

- **Python** en Windows (con Tkinter).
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

Hay una sola entrada: `main.py` en la raíz del repositorio. La app abre siempre
en el **Checador**; la administración se abre con el botón **Administrador**.

```powershell
python main.py
```

**Usuarios de prueba:** número de empleado `1`, contraseña `admin`.
Las contraseñas se guardan con PBKDF2-HMAC-SHA256 (sal + hash), nunca en texto
plano.

- En el Checador: **Entrada** y **Salida** con reconocimiento facial.
- En el login: **Volver al checador** regresa sin iniciar sesión.
- En la administración: **Cerrar sesión** vuelve al Checador y borra la sesión.
- Si MySQL no está disponible, la app sigue abierta y avisa sin cerrarse.

## 5. Ejecutar las pruebas

Las pruebas usan solo la biblioteca estándar (no requieren `pytest`). Las de
base de datos crean filas sintéticas en una fecha antigua y las borran al
terminar.

```powershell
python -m unittest discover -s tests -v
```

## Estructura

- `main.py`: punto de entrada; solo ejecuta la aplicación.
- `conexionBD.py`: única conexión a MySQL.
- `code_integradora/app.py`: clase `App` (ventana, navegación, sesión y cámara).
- `code_integradora/bd.sql`: único script de la base de datos.
- `code_integradora/models/`: consultas SQL y acceso a MySQL.
- `code_integradora/controllers/`: validaciones y lógica de negocio.
  - `checador_controller.py`: reglas del Checador (entrada/salida, duplicados).
  - `camara_controller.py`: OpenCV + LBPH y cámara en hilo aparte.
- `code_integradora/views/`: tema, componentes y pantallas.
  - `views/ayuda.py`: **único archivo para editar los textos de ayuda**.
  - `views/components/boton_ayuda.py`: botón rojo «?», diálogo y tecla F1.
  - `views/checador_*.py`: bienvenida, cámara, mensaje y pantalla de gracias.
- `tests/test_unificacion.py`: pruebas de regresión de la app unificada.
- `docs/migracion_varchar.sql`: migración del esquema anterior.
- `docs/respaldo_antes_de_cambios.sql`: respaldo local (no se sube a git).
- `empleados_checador/`: versión independiente original, solo como referencia.

## Ayuda contextual

Cada pantalla (excepto la pantalla de gracias de 3 segundos) muestra un botón
rojo circular **?** en la esquina inferior derecha. También se abre con **F1**.
El diálogo se titula **¿Qué puedo hacer aquí?** y se cierra con **Entendido** o
**Esc**. Para cambiar cualquier texto de ayuda edita únicamente
`code_integradora/views/ayuda.py`.

## Funciones principales

- Checador inicial con reconocimiento facial (OpenCV/LBPH) y registro de
  entrada/salida; un solo registro por tipo y día, sin salida sin entrada.
- Pantalla de gracias de 3 segundos y regreso automático al inicio.
- Acceso a administración con número de empleado y contraseña.
- Personal: registrar, actualizar y consultar.
- Checados: registrar, modificar, historial y eliminar (baja lógica).
- Exportar a PDF y Excel.
- La cámara se apaga siempre al salir de su pantalla.
- Ayuda contextual con botón «?» y F1 en todas las pantallas.
- Validaciones por campo: máximo 25 caracteres en nombres y apellidos, CP de
  5 dígitos, teléfono de 10 dígitos y observación de máximo 100 caracteres.

## Equipo

- Lira Saulo
- Paez Angel
- Perez Emely
- Rosales Ruth
- Simental Eliza
