# Proyecto Integradora - Checador CADI

Sistema de control de asistencia (Secundaria) hecho con Python,
CustomTkinter y MySQL (XAMPP/phpMyAdmin). Es **una sola aplicación**: abre en el
Checador y permite entrar a la administración con usuario y contraseña.

## Requisitos

- **Python** en Windows (con Tkinter).
- **XAMPP** con MySQL encendido (phpMyAdmin).
- Dependencias de `requirements.txt` (incluye OpenCV y NumPy para la cámara).

## 1. Preparar la base de datos

**Ya no hace falta importar nada a mano.** Al abrir la aplicación se revisa la
base de datos y se prepara sola:

- Crea `control_asistencias` y sus tablas (`personal`, `checados`, `usuarios`
  y `areas`) si no existen.
- Agrega las columnas que falten en bases viejas (por ejemplo
  `personal.fecha_ingreso`).
- Carga el personal y los checados registrados del repositorio
  (`datos_iniciales.json`) cuando todavía no están. Nunca borra ni sobrescribe
  lo que cada quien haya capturado.

Solo asegúrate de tener **MySQL encendido** (XAMPP). Si prefieres hacerlo a
mano, también puedes importar `bd.sql` desde phpMyAdmin; el arranque no
duplicará los datos que ya existan.

Usuario de prueba: **No. 1 / contraseña `admin`**.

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

Opcional: si quieres usar otra carpeta para el modelo facial, define
`FACES_DIR` en `.env` (relativa a la raíz o absoluta). Por defecto se usa
`assets/faces`.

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

También funciona desde otra carpeta:

```powershell
python "C:\ruta\al\proyecto\main.py"
```

**Usuarios de prueba:** número de empleado `1`, contraseña `admin`.
Las contraseñas se guardan con PBKDF2-HMAC-SHA256 (sal + hash), nunca en texto
plano.

- En el Checador: **Entrada** y **Salida** con reconocimiento facial.
- En el login: **Volver al checador** regresa sin iniciar sesión.
- En la administración: **Cerrar sesión** vuelve al Checador y borra la sesión.
- Si MySQL no está disponible, la app sigue abierta y avisa sin cerrarse.

### Flujo del Checador

1. **Bienvenida** → botones **Entrada** y **Salida**.
2. **Cámara** → reconoce el rostro con Haar + LBPH.
   - Empleado activo sin registro de ese tipo hoy → guarda y agradece.
   - Entrada repetida hoy → «Ya registraste tu entrada hoy».
   - Salida repetida hoy → «Ya registraste tu salida hoy».
   - Salida sin entrada hoy → «No tienes una entrada registrada hoy».
   - Inactivo o desconocido → no guarda.
   - 3 intentos fallidos o 15 s sin rostro → vuelve al inicio.
3. **Agradecimiento** → nombre y hora; vuelve sola a la bienvenida a los 3 segundos.

El tipo se guarda en `checados.tipo` como `'entrada'` o `'salida'` (minúsculas),
con `estado='vigente'`. No se crean ni alteran tablas.

## 5. Ejecutar las pruebas

Las pruebas usan solo la biblioteca estándar (no requieren `pytest`). Las de
base de datos crean filas sintéticas en una fecha antigua y las borran al
terminar.

```powershell
python -m unittest discover -s tests -v
```

## Estructura

```
proyecto-integradora/
├── main.py                 # único punto de entrada
├── app.py                  # ventana, navegación, sesión y cámara
├── conexionBD.py           # única conexión a MySQL (lee .env)
├── bd.sql                  # único script de la base de datos
├── requirements.txt
├── README.md
├── .env                    # configuración local (no se sube a git)
├── .env.example
├── .gitignore
├── .flake8
├── assets/                 # logo, iconos, detector Haar y datos faciales
├── controllers/            # controladores (administración + Checador)
├── models/                 # acceso a datos y formato
├── views/                  # pantallas, tema y componentes
├── docs/                   # migraciones, respaldos y usuario restringido
└── tests/                  # pruebas de regresión
```

- `views/ayuda.py`: **único archivo para editar los textos de ayuda**.
- `views/components/boton_ayuda.py`: botón rojo «?», diálogo y tecla F1.
- `controllers/checador_controller.py`: reglas del Checador.
- `controllers/camara_controller.py`: OpenCV + LBPH y cámara en hilo aparte.
- `assets/faces/`: modelo y muestras faciales (datos locales, no se suben a git).

## Ayuda contextual

Cada pantalla (excepto la de gracias de 3 segundos) muestra un botón rojo
circular **?** en la esquina inferior derecha. También se abre con **F1**.
El diálogo se titula **¿Qué puedo hacer aquí?** y se cierra con **Entendido** o
**Esc**. Para cambiar cualquier texto de ayuda edita únicamente
`views/ayuda.py`.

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
