"""
Punto de entrada principal del proyecto (Sistema CADI - Checador).

Ejecutar desde la raíz del repositorio:
    py -3.12 main.py
"""

import importlib.util
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
CODE_DIR = os.path.join(ROOT, "code_integradora")
RELAUNCH_FLAG = "CADI_PYTHON_RELAUNCHED"


def _tkinter_disponible():
    """True si este intérprete puede cargar Tkinter/_tkinter."""
    try:
        import _tkinter  # noqa: F401
        import tkinter  # noqa: F401
    except (ImportError, OSError):
        return False
    return True


def _relaunch():
    """Vuelve a abrir el script con un Python que sí tenga Tkinter."""
    if os.environ.get(RELAUNCH_FLAG) == "1":
        return None

    candidatos = [
        ["py", "-3.12"],
        ["py", "-3.13"],
        ["py", "-3.11"],
        ["py", "-3.10"],
        ["python3.12"],
    ]
    for prefix in candidatos:
        try:
            sonda = subprocess.run(
                prefix + ["-c", "import tkinter, customtkinter"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=False,
            )
        except OSError:
            continue
        if sonda.returncode != 0:
            continue

        entorno = os.environ.copy()
        entorno[RELAUNCH_FLAG] = "1"
        comando = prefix + [os.path.abspath(__file__), *sys.argv[1:]]
        print(
            "Aviso: este Python no puede cargar Tkinter (_tkinter bloqueado). "
            "Relanzando con " + " ".join(prefix) + "...",
            file=sys.stderr,
            flush=True,
        )
        return subprocess.call(comando, cwd=ROOT, env=entorno)
    return None


if not _tkinter_disponible():
    codigo = _relaunch()
    if codigo is not None:
        raise SystemExit(codigo)
    print(
        "Error: este intérprete no puede cargar Tkinter (_tkinter). "
        "Instala Python 3.12 y ejecuta:",
        file=sys.stderr,
    )
    print(
        "  py -3.12 -m pip install -r requirements.txt\n" "  py -3.12 main.py",
        file=sys.stderr,
    )
    raise SystemExit(1)

if CODE_DIR not in sys.path:
    sys.path.insert(0, CODE_DIR)

# Los imports relativos de code_integradora asumen este directorio activo.
os.chdir(CODE_DIR)


def _cargar_app():
    """Carga la app con otro nombre para evitar auto-importarse como `main`."""
    ruta = os.path.join(CODE_DIR, "main.py")
    spec = importlib.util.spec_from_file_location("cadi_app", ruta)
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = modulo
    spec.loader.exec_module(modulo)
    return modulo.App


App = _cargar_app()


if __name__ == "__main__":
    app = App()
    app.mainloop()
