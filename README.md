# Proyecto Integradora - Checador CADI
Sistema de control de asistencia (Secundaria).

## Cómo ejecutar (rápido)
> Requisitos: Python 3.10+ en Windows.

1. (Opcional) Crear y activar entorno virtual:
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```
2. Instalar dependencias:
   ```powershell
   pip install customtkinter pillow mysql-connector-python python-dotenv
   # Opcional (cámara/reconocimiento facial):
   pip install opencv-python numpy opencv-contrib-python
   ```
3. **Ejecutar el proyecto (desde la raíz del repositorio):**
   ```powershell
   python main.py
   ```
   También funciona desde `code_integradora`: `cd code_integradora` y `python main.py`.

**Login demo:** Nº de empleado `1`, contraseña `admin` (o `1234`).

## Notas importantes
- **Datos locales (no se suben a git):** se guardan en `code_integradora/data/` (SQLite `local.db` y, si se usa cámara, muestras/modelo en `data/faces/`). `.gitignore` ya los excluye.
- **Registro manual:** siempre disponible. "Registrar con cámara" y "Capturar rostro" usan OpenCV (requiere webcam y dependencias; el reconocimiento LBPH requiere `opencv-contrib-python`).
- **Base de datos MySQL (opcional):** configurar `.env` desde `.env.example` y levantar con Docker según `docker-compose.yml`/docs (puerto 3307). La app incluye modo local (SQLite) para funcionar sin BD.

## Estructura
- `main.py`: **punto de entrada** (raíz) recomendado para el equipo.
- `code_integradora/`: código de la aplicación (GUI, vistas, lógica, datos).
  - `code_integradora/main.py`: app principal (CustomTkinter).
  - `code_integradora/views/`: tema, componentes y pantallas.
  - `code_integradora/data_store.py`: almacenamiento local (SQLite/fallback).
  - `code_integradora/opencv_face.py`: captura/reconocimiento facial (local).
  - `code_integradora/conexionBD.py`, `empleados_system/`, `checador_system/`: módulos de BD/dominio.
- `db/`: scripts SQL de la base de datos.
- `docs/`: documentación del proyecto.
- `docker-compose.yml`: contenedor de base de datos.

## Equipo
- Lira Saulo
- Paez Angel
- Perez Emely
- Rosales Ruth
- Simental Eliza
