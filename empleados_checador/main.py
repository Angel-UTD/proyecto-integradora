"""Punto de entrada del Empleados Checador."""

import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)

from app import EmpleadosChecadorApp  # noqa: E402


def main():
    EmpleadosChecadorApp().mainloop()


if __name__ == "__main__":
    main()

