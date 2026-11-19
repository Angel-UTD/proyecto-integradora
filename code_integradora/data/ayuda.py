"""Contenido del Centro de Ayuda.

Toda la guía, las preguntas frecuentes y los datos de contacto viven aquí:
para cambiarlos basta con editar este archivo, sin tocar la interfaz.
"""

TITULO = "Centro de Ayuda"
SUBTITULO = "Seleccione el módulo del que desea saber más"

MODULOS = (
    {
        "key": "guia",
        "titulo": "Guía rápida",
        "descripcion": "Pasos breves para registrar personal y checados",
        "boton": "Ir a la guía",
        "icono": "document_list",
    },
    {
        "key": "preguntas",
        "titulo": "Preguntas Frecuentes",
        "descripcion": "Resuelve dudas sobre reportes, horarios y correcciones.",
        "boton": "Ver preguntas",
        "icono": "question",
    },
    {
        "key": "soporte",
        "titulo": "Soporte",
        "descripcion": "Contacto al administrador en caso de fallos o bloqueos.",
        "boton": "Contactar soporte",
        "icono": "headset",
    },
)

GUIA = (
    {
        "titulo": "Registrar personal",
        "descripcion": (
            "Entra a PERSONAL › Registrar desde la barra lateral. Captura el número de "
            "empleado, nombre, puesto, área, estatus, correo y teléfono, y guarda con "
            "el botón amarillo. El área es obligatoria."
        ),
    },
    {
        "titulo": "Registrar un checado",
        "descripcion": (
            "En CHECADOS › Registrar escribe el número de empleado, elige la fecha y "
            "la hora, selecciona Entrada o Salida y confirma con Guardar cambios."
        ),
    },
    {
        "titulo": "Consultar el historial",
        "descripcion": (
            "En CHECADOS › Historial filtra por número de empleado, rango de fechas y "
            "tipo de registro, y presiona Buscar. Usa la paginación al pie de la tabla."
        ),
    },
    {
        "titulo": "Generar el Excel o el PDF",
        "descripcion": (
            "En PERSONAL › Consultar utiliza los botones «Generar Archivo EXCEL» o "
            "«Generar Archivo PDF» al pie de la pantalla para guardar la lista de personal "
            "que aparece en la tabla."
        ),
    },
)

PREGUNTAS = (
    {
        "pregunta": "¿Cómo genero un reporte de asistencia?",
        "respuesta": (
            "Ve a CHECADOS › Historial, aplica los filtros deseados y presiona Buscar. "
            "El botón «Generar Archivo EXCEL» exporta exactamente los registros visibles."
        ),
    },
    {
        "pregunta": "¿Puedo corregir la hora de una entrada o salida?",
        "respuesta": (
            "Sí. En CHECADOS › Actualizar busca el ID del checado, edita la fecha y la hora "
            "en el formulario y guarda los cambios."
        ),
    },
    {
        "pregunta": "¿Qué hago si un registro quedó como Salida y fue Entrada?",
        "respuesta": (
            "En CHECADOS › Actualizar cambia el control «Tipo de registro» a Entrada y "
            "guarda. El historial se actualiza de inmediato."
        ),
    },
    {
        "pregunta": "¿Cómo elimino un checado duplicado?",
        "respuesta": (
            "En CHECADOS › Eliminar busca el ID del registro, selecciónalo en la tabla y "
            "confirma la eliminación. Revisa los filtros antes de borrar."
        ),
    },
    {
        "pregunta": "¿Cómo consulto los datos de un empleado?",
        "respuesta": (
            "En PERSONAL › Consultar escribe el número de empleado y presiona Buscar; "
            "también puedes seleccionar directamente una fila de la tabla. Desde ahí "
            "puedes editar sus datos o exportar la lista."
        ),
    },
    {
        "pregunta": "¿Qué hago si el sistema se bloquea o no responde?",
        "respuesta": (
            "Cierra sesión y vuelve a entrar. Si el problema continúa, usa la opción "
            "Soporte de este Centro de Ayuda para contactar al administrador."
        ),
    },
)

# Datos del administrador: se editan aquí, nunca dentro de la pantalla.
CONTACTO = {
    "correo": "soporte@secundaria.edu.mx",
    "telefono": "618 123 4567",
    "horario": "Lunes a viernes de 8:00 a 16:00",
}
