# Empleados Checador

Sistema **independiente** de escritorio para registrar **entradas y salidas**
del personal de forma rápida. Usa la **misma base de datos**
(`control_asistencias`) y los **mismos datos faciales** del Sistema CADI
actual: lo que registra aquí lo ve el sistema actual y viceversa.

No crea ni altera tablas, y no modifica el sistema actual.

## Flujo

1. **Bienvenida** → dos botones: **Entrada** (rojo) y **Salida** (blanco con borde rojo).
2. **Cámara** → arriba indica «Registrando entrada» o «Registrando salida»;
   reconoce el rostro con el mismo método Haar + LBPH del sistema actual.
   - Empleado activo sin registro de ese tipo hoy → guarda y pasa a la 3.
   - Entrada repetida hoy → «Ya registraste tu entrada hoy».
   - Salida repetida hoy → «Ya registraste tu salida hoy».
   - Salida sin entrada hoy → «No tienes una entrada registrada hoy».
   - Inactivo o desconocido → no guarda.
   - 3 intentos fallidos o 15 s sin rostro → vuelve a la 1.
3. **Agradecimiento** → nombre y hora; vuelve sola a la 1 a los 3 segundos.
   Para salida dice «¡Gracias por usar nuestro sistema, hasta pronto!».

El tipo se guarda en `checados.tipo` como `'entrada'` o `'salida'` (minúsculas,
igual que el sistema actual), con `estado='vigente'`.

## Requisitos

- Windows, Python 3.10+.
- MySQL/MariaDB de XAMPP encendido (puerto 3306).
- La base `control_asistencias` y las tablas del sistema actual ya creadas.
- El modelo facial en `code_integradora/views/assets/faces/` (o `FACES_DIR`).

## Instalación y ejecución

Desde esta carpeta (`empleados_checador`):

```powershell
python -m pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
python main.py
```

Recomendado: crear el usuario de permisos mínimos con
`docs/usuario_empleados_checador.sql` (cambiar la contraseña primero).
Puedes ejecutar la app desde cualquier directorio: rutas de `.env`, logo y
datos faciales se resuelven solas.

## Estructura (MVC)

```
empleados_checador/
├── main.py                     # arranque
├── app.py                      # navegación entre pantallas
├── conexionBD.py               # única conexión a MySQL (lee .env)
├── assets/logo.png             # copia del logo del sistema actual
├── controllers/
│   ├── registro_controller.py  # reglas de entrada/salida y guardado
│   └── camara_controller.py    # LBPH + Haar (reutiliza datos actuales)
├── models/
│   ├── empleado_model.py       # SELECT en personal
│   └── checado_model.py        # SELECT/INSERT en checados
├── views/                      # bienvenida, cámara, gracias, mensaje, logo
└── docs/usuario_empleados_checador.sql
```

## Notas

- El logo es copia de `code_integradora/views/assets/logo.png`; el original no
  se modifica. Se muestra con sus proporciones originales (alto 100 px en
  bienvenida y 56 px en agradecimiento).
- Este sistema **no entrena** ni captura rostros: solo **lee** el modelo y los
  mapeos que produce el sistema actual.
- Si falla la conexión, muestra «Sin conexión con el servidor, avisa al
  administrador» y no cierra la aplicación.
