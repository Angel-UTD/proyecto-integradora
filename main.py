"""Punto de entrada del Sistema CADI."""

import os
import sys

RAIZ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "code_integradora"))

from app import App  # noqa: E402


def main():
    App().mainloop()


if __name__ == "__main__":
    main()
