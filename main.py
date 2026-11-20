"""
Punto de entrada principal del proyecto (Sistema CADI - Checador).
Ejecutar desde la raíz del repositorio:
Hola chicos aqui se ejecuta todo :C
del todo el proyecto, para iniciar la aplicación, ejecutar:
    python main.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
CODE_DIR = os.path.join(ROOT, "code_integradora")

if CODE_DIR not in sys.path:
    sys.path.insert(0, CODE_DIR)

# asegurar que imports relativos a code_integradora funcionen
os.chdir(CODE_DIR)

from main import App  # noqa: E402

if __name__ == "__main__":
    app = App()
    app.mainloop()
