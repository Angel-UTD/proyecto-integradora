"""Textos de ayuda contextual de todas las pantallas.

Este es el ÚNICO archivo que hay que editar para cambiar la ayuda.
Cada clave corresponde a una pantalla y se usa desde ``boton_ayuda.py``.
"""

TITULO = "¿Qué puedo hacer aquí?"
BOTON = "Entendido"

TEXTOS = {
    "checador": (
        "Aquí registras tu asistencia. Pulsa «Entrada» cuando llegues o "
        "«Salida» cuando te vayas. Después se abrirá la cámara para reconocerte.\n"
        "Si eres administrador, usa el botón «Administrador» de arriba a la derecha."
    ),
    "camara": (
        "Mira de frente a la cámara y espera unos segundos. Cuando te reconozca, "
        "se guardará tu registro automáticamente.\n"
        "Si no puede reconocerte, vuelve a intentarlo o pulsa «Cancelar»."
    ),
    "login": (
        "Escribe tu número de empleado y tu contraseña, y pulsa «Iniciar sesión». "
        "Esta parte es solo para administradores.\n"
        "Si llegaste por error, pulsa «Volver al checador»."
    ),
    "menu": (
        "Elige con qué quieres trabajar.\n"
        "«Personal» sirve para dar de alta empleados y ver o corregir sus datos.\n"
        "«Checados» sirve para ver, corregir o eliminar los registros de entradas y salidas."
    ),
    "personal": (
        "Aquí administras a los empleados: puedes registrar uno nuevo, actualizar "
        "sus datos o buscarlo para consultarlo.\n"
        "Los campos en rojo tienen un error; corrígelo para poder guardar."
    ),
    "checados": (
        "Aquí ves las entradas y salidas de los empleados.\n"
        "Puedes registrar una a mano, corregir una existente, buscar por fecha o "
        "empleado, o eliminar una que esté mal."
    ),
    "ayuda": (
        "Aquí encuentras guías rápidas, preguntas frecuentes y los datos de "
        "contacto del administrador.\n"
        "Elige una tarjeta para ver más información."
    ),
}
