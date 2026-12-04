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
    "ayuda": (
        "Explora la Guía rápida paso a paso, consulta las Preguntas Frecuentes sobre "
        "el uso diario del sistema o revisa los datos de contacto de Soporte."
    ),
    "ayuda_guia": (
        "Revisa el flujo completo paso a paso para dar de alta personal, registrar entradas "
        "y salidas, y generar reportes oficiales en Excel o PDF."
    ),
    "ayuda_preguntas": (
        "Haz clic sobre cualquier pregunta para desplegar la respuesta sobre correcciones "
        "de horarios, bajas de registros y exportación de listas."
    ),
    "ayuda_soporte": (
        "Consulta el correo, teléfono y horario de atención del administrador del sistema, "
        "o usa el botón «Copiar correo» para contactarlo rápidamente."
    ),
}
