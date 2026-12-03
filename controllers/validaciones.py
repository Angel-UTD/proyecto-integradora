"""Reglas puras de captura y validación de los formularios.

Aquí viven los límites, los caracteres permitidos, los mensajes y las
funciones de filtrado, normalización y validación. No dependen de
CustomTkinter ni de MySQL: las vistas las usan para prevenir al teclear y los
controladores para volver a validar antes de guardar.
"""

import re
from datetime import date, datetime

FORMATOS_FECHA = ("%Y/%m/%d", "%d/%m/%Y", "%Y-%m-%d")
FECHA_MINIMA = date(1980, 1, 1)

# Límites de las columnas de la base de datos (un solo lugar para cambiarlos).
MAX_NUMERO = 6
MAX_NOMBRE = 25
MAX_APELLIDO = 25
LONGITUD_CP = 5
MAX_CALLE = 40
MAX_COLONIA = 40
LONGITUD_TELEFONO = 10
MAX_CORREO = 60
MAX_AREA = 30
MAX_ESPECIALIDAD = 30
MAX_OBSERVACION = 100
MAX_BUSQUEDA = 30
MAX_CONTRASENA = 30

# Mensajes cortos: deben caber junto a la etiqueta.
MSG_OBLIGATORIO = "Campo obligatorio"
MSG_SOLO_NUMEROS = "Solo números"
MSG_MAX_NUMERO = "Máximo 6 dígitos"
MSG_NUMERO_INVALIDO = "Número no válido"
MSG_YA_EXISTE_NUMERO = "Ya existe ese número"
MSG_NO_EXISTE_EMPLEADO = "No existe el empleado"
MSG_SOLO_LETRAS = "Solo letras"
MSG_MAX_NOMBRE = "Máximo 25 letras por nombre"
MSG_CP = "Debe tener 5 dígitos"
MSG_CARACTERES = "Caracteres no permitidos"
MSG_MAX_CALLE = "Máximo 40 caracteres"
MSG_MAX_COLONIA = "Máximo 40 caracteres"
MSG_CORREO = "Correo no válido"
MSG_CORREO_DUPLICADO = "Ese correo ya está registrado"
MSG_MAX_CORREO = "Máximo 60 caracteres"
MSG_TELEFONO = "Debe tener 10 dígitos"
MSG_FECHA = "Fecha no válida"
MSG_FECHA_FUTURA = "No puede ser futura"
MSG_ANIO = "Año no válido"
MSG_HORA = "Hora no válida"
MSG_MAX_AREA = "Máximo 30 caracteres"
MSG_MAX_OBSERVACION = "Máximo 100 caracteres"
MSG_MAX_BUSQUEDA = "Máximo 30 caracteres"
MSG_MAX_CONTRASENA = "Máximo 30 caracteres"
MSG_SIN_ESPACIO_INICIO = "Sin espacios al inicio"
MSG_SELECCIONA_PUESTO = "Selecciona un puesto"
MSG_SELECCIONA_ESTATUS = "Selecciona un estatus"
MSG_SELECCIONA_TIPO = "Selecciona el tipo"
MSG_TIPO = "Tipo no válido"
MSG_ID = "ID no válido"
MSG_RANGO = "Rango no válido"
MSG_PEGADO = "Se quitaron caracteres"
MSG_REVISA = "Revisa los campos marcados"
MSG_CHECADO_DUPLICADO = "Ese checado ya existe"
MSG_NO_EXISTE_CHECADO = "No existe el checado"

LETRAS = "A-Za-zÁÉÍÓÚÜÑáéíóúüñ"
CONECTORES = {"de", "del", "la", "las", "los", "y", "e"}

_RE_NOMBRE = re.compile(rf"^[{LETRAS}]+(?:[ '{LETRAS}-]+)*$")
_RE_TEXTO = re.compile(rf"^[{LETRAS}0-9\s.,#°/'-]+$")
_RE_AREA = re.compile(rf"^[{LETRAS}0-9\s.,-]+$")
_RE_CORREO_CARACTERES = re.compile(r"^[A-Za-z0-9._%+\-@]+$")
_RE_CORREO = re.compile(
    r"^[A-Za-z0-9_%+\-]+(?:\.[A-Za-z0-9_%+\-]+)*"
    r"@[A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)*\.[A-Za-z]{2,}$"
)
_RE_OBSERVACION = re.compile(rf"^[{LETRAS}0-9\s.,;:()¿?¡!/#%+\"'-]*$")
_RE_BUSQUEDA = re.compile(rf"^[{LETRAS}0-9\s]*$")
_RE_FECHA = re.compile(r"^(\d{4})/(\d{2})/(\d{2})$")
_RE_HORA = re.compile(r"^(\d{1,2}):(\d{2})(?::(\d{2}))?(am|pm)?$")

# Regla por campo: obligatorio y máximo. Los mensajes están en constantes.
REGLAS = {
    "numero_empleado": {"obligatorio": True, "max": MAX_NUMERO},
    "nombre": {"obligatorio": True, "max": MAX_NOMBRE * 2 + 1},
    "nombre1": {"obligatorio": True, "max": MAX_NOMBRE},
    "nombre2": {"obligatorio": False, "max": MAX_NOMBRE},
    "apellido1": {"obligatorio": True, "max": MAX_APELLIDO},
    "apellido2": {"obligatorio": True, "max": MAX_APELLIDO},
    "cp": {"obligatorio": True, "max": LONGITUD_CP},
    "calle": {"obligatorio": True, "max": MAX_CALLE},
    "colonia": {"obligatorio": True, "max": MAX_COLONIA},
    "correo": {"obligatorio": True, "max": MAX_CORREO},
    "telefono": {"obligatorio": True, "max": LONGITUD_TELEFONO},
    "puesto": {"obligatorio": True, "max": 20},
    "estatus": {"obligatorio": True, "max": 10},
    "area": {"obligatorio": True, "max": MAX_AREA},
    "fecha_ingreso": {"obligatorio": True, "max": 10},
    "fecha": {"obligatorio": True, "max": 10},
    "fecha_desde": {"obligatorio": False, "max": 10},
    "fecha_hasta": {"obligatorio": False, "max": 10},
    "hora": {"obligatorio": True, "max": 12},
    "tipo": {"obligatorio": True, "max": 10},
    "observacion": {"obligatorio": False, "max": MAX_OBSERVACION},
    "id_checado": {"obligatorio": True, "max": MAX_NUMERO},
    "busqueda": {"obligatorio": False, "max": MAX_BUSQUEDA},
    "usuario": {"obligatorio": True, "max": MAX_NUMERO},
    "contrasena": {"obligatorio": True, "max": MAX_CONTRASENA},
}


# ---------------------------------------------------------------------------
# Utilidades de formato
# ---------------------------------------------------------------------------
def _solo_digitos(texto):
    return "".join(c for c in str(texto or "") if c.isdigit())


def separar_nombre(texto):
    """Separa ``Nombre(s)`` en nombre1 (primera palabra) y nombre2 (resto)."""
    partes = str(texto or "").split()
    if not partes:
        return "", ""
    return partes[0], " ".join(partes[1:])


def unir_nombre(nombre1, nombre2):
    """Une nombre1 y nombre2 en el campo único ``Nombre(s)``."""
    return " ".join(
        p for p in (str(nombre1 or "").strip(), str(nombre2 or "").strip()) if p
    )


def capitalizar(texto):
    """Mayúscula inicial por palabra, respetando conectores (de, del, la...)."""
    palabras = str(texto or "").split()
    resultado = []
    for indice, palabra in enumerate(palabras):
        minuscula = palabra.lower()
        if indice > 0 and minuscula in CONECTORES:
            resultado.append(minuscula)
        else:
            resultado.append(palabra[:1].upper() + palabra[1:].lower())
    return " ".join(resultado)


def _colapsar_espacios(texto):
    return " ".join(str(texto or "").split())


def _digitos_telefono(texto):
    """Dígitos locales: quita el prefijo 52 cuando el número lo trae."""
    digitos = _solo_digitos(texto)
    if digitos.startswith("52") and len(digitos) > LONGITUD_TELEFONO:
        digitos = digitos[2:]
    return digitos[:LONGITUD_TELEFONO]


def formatear_telefono(texto):
    """Devuelve el teléfono visible ``618 123 4567`` a partir de 10 dígitos."""
    digitos = _digitos_telefono(texto)
    if len(digitos) <= 3:
        return digitos
    if len(digitos) <= 6:
        return f"{digitos[:3]} {digitos[3:]}"
    return f"{digitos[:3]} {digitos[3:6]} {digitos[6:]}"


def telefono_digitos(texto):
    """Solo los 10 dígitos que se guardan en la base de datos."""
    return _digitos_telefono(texto)


def _formatear_fecha(texto):
    """Máscara aaaa/mm/dd con diagonales automáticas."""
    digitos = _solo_digitos(texto)[:8]
    if len(digitos) < 4:
        return digitos
    if len(digitos) == 4:
        return f"{digitos[:4]}/"
    if len(digitos) < 6:
        return f"{digitos[:4]}/{digitos[4:]}"
    if len(digitos) == 6:
        return f"{digitos[:4]}/{digitos[4:6]}/"
    return f"{digitos[:4]}/{digitos[4:6]}/{digitos[6:]}"


def _fecha_como_date(texto):
    """Convierte ``aaaa/mm/dd`` a date; None si no es una fecha real."""
    valor = str(texto or "").strip()
    coincidencia = _RE_FECHA.fullmatch(valor)
    if not coincidencia:
        return None
    try:
        return date(*map(int, coincidencia.groups()))
    except ValueError:
        return None


def _partes_hora(texto):
    """Devuelve (hora, minuto, segundo) en formato de 24 h, o None."""
    valor = str(texto or "").strip().lower()
    for original, sustituto in (
        ("a. m.", "am"),
        ("p. m.", "pm"),
        ("a.m.", "am"),
        ("p.m.", "pm"),
        ("a m", "am"),
        ("p m", "pm"),
    ):
        valor = valor.replace(original, sustituto)
    valor = valor.replace(".", "").replace(" ", "")
    coincidencia = _RE_HORA.fullmatch(valor)
    if not coincidencia:
        return None
    horas = int(coincidencia.group(1))
    minutos = int(coincidencia.group(2))
    segundos = int(coincidencia.group(3) or 0)
    meridiano = coincidencia.group(4)
    if not (0 <= minutos <= 59 and 0 <= segundos <= 59):
        return None
    if meridiano:
        if not 1 <= horas <= 12:
            return None
        if meridiano == "am":
            horas = 0 if horas == 12 else horas
        else:
            horas = 12 if horas == 12 else horas + 12
    elif not 0 <= horas <= 23:
        return None
    return horas, minutos, segundos


def normalizar_hora(texto):
    """Pasa ``8:45 am`` a ``08:45 a. m.``; deja el texto si no es una hora."""
    partes = _partes_hora(texto)
    if partes is None:
        return str(texto or "").strip()
    horas, minutos, _segundos = partes
    sufijo = "a. m." if horas < 12 else "p. m."
    hora12 = horas % 12 or 12
    return f"{hora12:02d}:{minutos:02d} {sufijo}"


def es_vacio(campo, texto):
    """True si el campo está vacío o todavía muestra su opción de selección."""
    valor = str(texto or "").strip()
    if not valor:
        return True
    if campo in ("puesto", "estatus", "tipo"):
        return valor.lower().startswith("selecciona")
    return False


def _es_vacio(campo, texto):
    return es_vacio(campo, texto)


# ---------------------------------------------------------------------------
# Prevenir: filtro mientras se escribe o se pega
# ---------------------------------------------------------------------------
def filtrar(campo, texto):
    """Quita lo que el campo no admite y aplica la máscara visible.

    Es puro: recibe el texto tal como llegó y devuelve el texto que debe
    quedar en el control. Para teléfono y fecha devuelve también el formato
    visible.
    """
    valor = "" if texto is None else str(texto)
    regla = REGLAS.get(campo, {})
    maximo = regla.get("max")

    if campo in ("numero_empleado", "id_checado", "usuario"):
        limpio = _solo_digitos(valor)
    elif campo == "cp":
        limpio = _solo_digitos(valor)
    elif campo in ("nombre", "nombre1", "nombre2", "apellido1", "apellido2"):
        limpio = "".join(c for c in valor if re.match(rf"[{LETRAS} ' -]", c))
        limpio = limpio.lstrip(" ")
        limpio = re.sub(r" {2,}", " ", limpio)
        if campo == "nombre":
            limpio = " ".join(p[:MAX_NOMBRE] for p in limpio.split(" "))
        else:
            limpio = limpio[:MAX_NOMBRE]
    elif campo in ("calle", "colonia"):
        limpio = "".join(c for c in valor if re.match(rf"[{LETRAS}0-9\s.,#°/'-]", c))
    elif campo == "area":
        limpio = "".join(c for c in valor if re.match(rf"[{LETRAS}0-9\s.,-]", c))
    elif campo == "correo":
        limpio = "".join(c for c in valor if re.match(r"[A-Za-z0-9._%+\-@]", c))
    elif campo == "telefono":
        limpio = formatear_telefono(valor)
    elif campo in ("fecha", "fecha_ingreso", "fecha_desde", "fecha_hasta"):
        limpio = _formatear_fecha(valor)
    elif campo == "hora":
        limpio = "".join(c for c in valor if re.match(r"[0-9aApPmM:.\s]", c))
        limpio = re.sub(r" {2,}", " ", limpio)
    elif campo == "observacion":
        limpio = "".join(c for c in valor if _RE_OBSERVACION.match(c))
    elif campo == "busqueda":
        limpio = "".join(c for c in valor if _RE_BUSQUEDA.match(c))
    elif campo == "contrasena":
        limpio = valor.lstrip(" ")
    else:
        limpio = valor

    if maximo is not None and campo not in (
        "nombre",
        "nombre1",
        "nombre2",
        "apellido1",
        "apellido2",
        "telefono",
        "fecha",
        "fecha_ingreso",
        "fecha_desde",
        "fecha_hasta",
    ):
        limpio = limpio[:maximo]
    return limpio


# ---------------------------------------------------------------------------
# Corregir: normalización al salir del campo
# ---------------------------------------------------------------------------
def normalizar(campo, texto):
    """Recorta, colapsa espacios y aplica el formato propio del campo."""
    valor = str(texto or "").strip()
    if campo in (
        "nombre",
        "nombre1",
        "nombre2",
        "apellido1",
        "apellido2",
        "calle",
        "colonia",
        "area",
    ):
        return capitalizar(_colapsar_espacios(valor))
    if campo == "correo":
        return valor.replace(" ", "").lower()
    if campo == "telefono":
        return formatear_telefono(valor)
    if campo in ("fecha", "fecha_ingreso", "fecha_desde", "fecha_hasta"):
        return _formatear_fecha(valor)
    if campo == "hora":
        return normalizar_hora(valor)
    if campo in ("puesto", "estatus", "tipo"):
        return valor[:1].upper() + valor[1:].lower()
    return valor


# ---------------------------------------------------------------------------
# Bloquear: validación del valor completo
# ---------------------------------------------------------------------------
def validar(campo, texto):
    """Devuelve ``(ok, mensaje)`` para el valor actual de un campo."""
    valor = str(texto or "").strip()
    regla = REGLAS.get(campo, {"obligatorio": False})
    if _es_vacio(campo, valor):
        if regla.get("obligatorio"):
            return False, MSG_OBLIGATORIO
        return True, ""

    if campo in ("numero_empleado", "usuario", "id_checado"):
        if not valor.isdigit():
            return False, MSG_SOLO_NUMEROS
        if len(valor) > MAX_NUMERO:
            return False, MSG_MAX_NUMERO
        if len(valor) < 1 or valor.startswith("0"):
            return False, MSG_ID if campo == "id_checado" else MSG_NUMERO_INVALIDO
        return True, ""

    if campo in ("nombre", "nombre1", "nombre2", "apellido1", "apellido2"):
        if not _RE_NOMBRE.fullmatch(valor):
            return False, MSG_SOLO_LETRAS
        if campo == "nombre":
            for palabra in valor.split():
                if len(palabra) > MAX_NOMBRE:
                    return False, MSG_MAX_NOMBRE
        elif len(valor) > MAX_NOMBRE:
            return False, MSG_MAX_NOMBRE
        return True, ""

    if campo == "cp":
        if not valor.isdigit():
            return False, MSG_SOLO_NUMEROS
        if len(valor) != LONGITUD_CP:
            return False, MSG_CP
        return True, ""

    if campo in ("calle", "colonia"):
        if not _RE_TEXTO.fullmatch(valor):
            return False, MSG_CARACTERES
        maximo = MAX_CALLE if campo == "calle" else MAX_COLONIA
        if len(valor) > maximo:
            return False, MSG_MAX_CALLE if campo == "calle" else MSG_MAX_COLONIA
        return True, ""

    if campo == "area":
        if not _RE_AREA.fullmatch(valor):
            return False, MSG_CARACTERES
        if len(valor) > MAX_AREA:
            return False, MSG_MAX_AREA
        return True, ""

    if campo == "correo":
        if len(valor) > MAX_CORREO:
            return False, MSG_MAX_CORREO
        if not _RE_CORREO_CARACTERES.fullmatch(valor):
            return False, MSG_CORREO
        if ".." in valor or not _RE_CORREO.fullmatch(valor):
            return False, MSG_CORREO
        return True, ""

    if campo == "telefono":
        if any(not (c.isdigit() or c.isspace()) for c in valor):
            return False, MSG_TELEFONO
        if len(telefono_digitos(valor)) != LONGITUD_TELEFONO:
            return False, MSG_TELEFONO
        return True, ""

    if campo in ("fecha", "fecha_ingreso", "fecha_desde", "fecha_hasta"):
        return _validar_fecha(valor)

    if campo == "hora":
        return (True, "") if _partes_hora(valor) else (False, MSG_HORA)

    if campo == "puesto":
        return (
            (True, "")
            if valor.lower() in ("docente", "administrativo")
            else (False, MSG_SELECCIONA_PUESTO)
        )

    if campo == "estatus":
        return (
            (True, "")
            if valor.lower() in ("activo", "inactivo")
            else (False, MSG_SELECCIONA_ESTATUS)
        )

    if campo == "tipo":
        return (
            (True, "")
            if valor.lower() in ("entrada", "salida")
            else (False, MSG_SELECCIONA_TIPO)
        )

    if campo == "observacion":
        if not _RE_OBSERVACION.fullmatch(valor):
            return False, MSG_CARACTERES
        if len(valor) > MAX_OBSERVACION:
            return False, MSG_MAX_OBSERVACION
        return True, ""

    if campo == "busqueda":
        if not _RE_BUSQUEDA.fullmatch(valor):
            return False, MSG_CARACTERES
        if len(valor) > MAX_BUSQUEDA:
            return False, MSG_MAX_BUSQUEDA
        return True, ""

    if campo == "contrasena":
        if valor.startswith(" ") or str(texto or "").startswith(" "):
            return False, MSG_SIN_ESPACIO_INICIO
        if len(valor) > MAX_CONTRASENA:
            return False, MSG_MAX_CONTRASENA
        return True, ""

    return True, ""


def _validar_fecha(valor):
    fecha = _fecha_como_date(valor)
    if fecha is None:
        return False, MSG_FECHA
    if fecha.year < FECHA_MINIMA.year:
        return False, MSG_ANIO
    if fecha > date.today():
        return False, MSG_FECHA_FUTURA
    return True, ""


def validar_formulario(pantalla, datos):
    """Valida todos los campos de una pantalla.

    Devuelve ``(ok, mensaje, errores_por_campo)`` con mensajes listos para
    mostrarse junto a la etiqueta.
    """
    datos = dict(datos or {})
    errores = {}

    if pantalla == "personal":
        if "nombre1" in datos or "nombre2" in datos:
            campos_nombre = (
                ("nombre1", datos.get("nombre1")),
                ("nombre2", datos.get("nombre2")),
            )
        else:
            campos_nombre = (("nombre", datos.get("nombre")),)
        campos = (
            ("numero_empleado", datos.get("numero_empleado")),
            *campos_nombre,
            ("apellido1", datos.get("apellido1")),
            ("apellido2", datos.get("apellido2")),
            ("cp", datos.get("cp") or datos.get("CP")),
            ("calle", datos.get("calle")),
            ("colonia", datos.get("colonia")),
            ("correo", datos.get("correo")),
            ("telefono", datos.get("telefono")),
            ("puesto", datos.get("puesto")),
            ("estatus", datos.get("estatus")),
            ("area", datos.get("area")),
            ("fecha_ingreso", datos.get("fecha_ingreso")),
        )
    elif pantalla == "checado":
        campos = (
            ("numero_empleado", datos.get("numero_empleado")),
            ("fecha", datos.get("fecha")),
            ("hora", datos.get("hora")),
            ("tipo", datos.get("tipo")),
            ("observacion", datos.get("observacion")),
        )
    elif pantalla == "login":
        campos = (
            ("usuario", datos.get("usuario") or datos.get("numero_empleado")),
            ("contrasena", datos.get("contrasena") or datos.get("password")),
        )
    elif pantalla == "filtros":
        campos = (
            ("busqueda", datos.get("busqueda")),
            ("fecha_desde", datos.get("fecha_desde")),
            ("fecha_hasta", datos.get("fecha_hasta")),
        )
    elif pantalla == "id":
        campos = (("id_checado", datos.get("id_checado")),)
    else:
        campos = tuple(
            (clave, valor) for clave, valor in datos.items() if clave in REGLAS
        )

    for campo, valor in campos:
        ok, mensaje = validar(campo, valor)
        if not ok:
            errores[campo] = mensaje

    if pantalla in ("filtros", "checado") and not errores:
        desde, hasta = datos.get("fecha_desde"), datos.get("fecha_hasta")
        if desde and hasta and not rango_valido(desde, hasta):
            errores["fecha_hasta"] = MSG_RANGO

    return (not errores, MSG_REVISA if errores else "", errores)


# ---------------------------------------------------------------------------
# Compatibilidad con el código existente
# ---------------------------------------------------------------------------
def fecha_valida(texto, obligatoria=False):
    """True si la fecha usa uno de los formatos que ya acepta la app."""
    valor = str(texto or "").strip()
    if not valor:
        return not obligatoria
    for formato in FORMATOS_FECHA:
        try:
            datetime.strptime(valor, formato)
            return True
        except (TypeError, ValueError):
            continue
    return False


def fecha_como_date(texto):
    """Devuelve date o None, sin importar el formato usado en la vista."""
    valor = str(texto or "").strip()
    for formato in FORMATOS_FECHA:
        try:
            return datetime.strptime(valor, formato).date()
        except (TypeError, ValueError):
            continue
    return None


def hora_valida(texto, obligatoria=False):
    """Acepta 07:02 a. m., 2:03 p. m., 14:00 y 14:00:00."""
    valor = str(texto or "").strip()
    if not valor:
        return not obligatoria
    return _partes_hora(valor) is not None


def entero_valido(texto, obligatorio=False):
    """Número entero positivo; opcional cuando el campo puede autogenerarse."""
    valor = str(texto or "").strip()
    if not valor:
        return not obligatorio
    return valor.isdigit()


def nombre_valido(texto, obligatorio=True):
    """Solo letras (con acentos), espacios, apóstrofo y guion."""
    valor = str(texto or "").strip()
    if not valor:
        return not obligatorio
    return bool(_RE_NOMBRE.fullmatch(valor))


def correo_valido(texto):
    """Formato de correo: usuario@dominio.ext."""
    valor = str(texto or "").strip()
    return bool(_RE_CORREO.fullmatch(valor)) and ".." not in valor


def telefono_valido(texto, obligatorio=False):
    """Exactamente 10 dígitos; se toleran espacios como en el placeholder."""
    valor = str(texto or "").strip()
    if not valor:
        return not obligatorio
    if any(not (c.isdigit() or c.isspace()) for c in valor):
        return False
    return len(telefono_digitos(valor)) == LONGITUD_TELEFONO


def longitud_valida(texto, maximo, obligatorio=False):
    """True si el texto respeta el máximo de su columna en la base de datos."""
    valor = str(texto or "").strip()
    if not valor:
        return not obligatorio
    return len(valor) <= maximo


def errores_longitud_personal(data):
    """Diccionario campo -> mensaje para los textos que exceden su columna."""
    reglas = (
        ("nombre1", MAX_NOMBRE),
        ("nombre2", MAX_NOMBRE),
        ("apellido1", MAX_APELLIDO),
        ("apellido2", MAX_APELLIDO),
        ("calle", MAX_CALLE),
        ("colonia", MAX_COLONIA),
        ("correo", MAX_CORREO),
        ("area", MAX_AREA),
    )
    errores = {}
    for clave, maximo in reglas:
        texto = str(data.get(clave) or "").strip()
        if texto and len(texto) > maximo:
            errores[clave] = f"Máximo {maximo} caracteres"
    return errores


def errores_longitud_checado(data):
    """Diccionario campo -> mensaje para los textos del checado."""
    observacion = str(data.get("observacion") or "").strip()
    if len(observacion) > MAX_OBSERVACION:
        return {"observacion": MSG_MAX_OBSERVACION}
    return {}


def fecha_no_futura(texto):
    """La fecha no puede ser mayor a hoy (se compara solo la fecha)."""
    fecha = fecha_como_date(texto)
    return fecha is not None and fecha <= date.today()


def tipo_valido(texto):
    """Entrada/Salida en cualquiera de las capitalizaciones del mockup."""
    return str(texto or "").strip().lower() in ("entrada", "salida")


def rango_valido(desde, hasta):
    """Rango de fechas opcional y ordenado (desde <= hasta)."""
    texto_desde, texto_hasta = str(desde or "").strip(), str(hasta or "").strip()
    if texto_desde and not fecha_valida(texto_desde):
        return False
    if texto_hasta and not fecha_valida(texto_hasta):
        return False
    inicio, fin = fecha_como_date(texto_desde), fecha_como_date(texto_hasta)
    if inicio and fin:
        return inicio <= fin
    return True