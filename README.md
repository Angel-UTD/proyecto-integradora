# Proyecto Integradora - Checador CADI
Sistema de control de asistencia (Secundaria).

## Cómo ejecutar (rápido)
> Requisito: **Python 3.12 en Windows**. El Python 3.15 de `uv` puede tener
> `_tkinter` bloqueado por una directiva de Windows; el `main.py` lo detecta y
> se relanza solo con `py -3.12` cuando está disponible.

1. (Opcional) Crear y activar entorno virtual con Python 3.12:
   ```powershell
   py -3.12 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
2. Instalar dependencias (desde la raíz del repositorio):
   - Si activaste el venv:
     ```powershell
     python -m pip install -r requirements.txt
     ```
   - Si no usas venv:
     ```powershell
     py -3.12 -m pip install -r requirements.txt
     ```
   Si no tienes el launcher `py`, instala Python 3.12 desde python.org y usa
   `python -m pip install -r requirements.txt`.
3. **Ejecutar el proyecto (desde `code_integradora/`):**
   ```powershell
   cd code_integradora
   py -3.12 main.py
   ```
   O, si tu `python` apunta a Python 3.12: `python main.py`.

   Si lanzas el script con un Python sin Tkinter, verás un aviso y se relanzará
   automáticamente con `py -3.12`.

**Login demo:** Nº de empleado `1`, contraseña `admin` (o `1234`).

## Notas importantes
- **Datos locales :** se guardan en `code_integradora/data/` (SQLite `local.db` y, si se usa cámara, muestras/modelo en `data/faces/`). `.gitignore` ya los excluye.
- **Registro manual:** siempre disponible. "Registrar con cámara" y "Capturar rostro" usan OpenCV (requiere webcam y dependencias; el reconocimiento LBPH requiere `opencv-contrib-python`).
- **Base de datos MySQL (opcional):** configurar `.env` desde `.env.example` y levantar con Docker según `docker-compose.yml`/docs (puerto 3307). La app incluye modo local (SQLite) para funcionar sin BD.

## Estructura
- `code_integradora/`: código de la aplicación (GUI, vistas, lógica, datos).
  - `code_integradora/main.py`: **punto de entrada** (CustomTkinter); detecta un Python sin Tkinter y relanza con Python 3.12.
  - `code_integradora/views/`: tema, componentes y pantallas.
  - `code_integradora/models/`: consultas SQL y acceso a MySQL.
  - `code_integradora/controllers/`: validaciones y lógica de negocio.
  - `code_integradora/conexionBD.py`: única conexión a MySQL.
  - `code_integradora/bd.sql`: único script de la base de datos.
- `docs/`: documentación y scripts de migración.

## Equipo
- Lira Saulo
- Paez Angel
- Perez Emely
- Rosales Ruth
- Simental Eliza
