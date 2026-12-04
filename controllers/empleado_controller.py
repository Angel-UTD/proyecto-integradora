"""Controlador de empleados para el sistema CADI."""

from conexionBD import ErrorBD, obtener_conexion
from controllers import validaciones as val

AREAS_DEFAULT = [
    "Académica",
    "Administración",
    "Dirección",
    "Servicios generales",
]

CAMPOS_EMPLEADO = (
    "numero_empleado",
    "nombre1",
    "nombre2",
    "apellido1",
    "apellido2",
    "telefono",
    "CP",
    "calle",
    "colonia",
    "tipo",
    "correo",
    "estatus",
    "area",
    "fecha_ingreso",
)


class EmpleadoController:
    """Gestiona altas, consultas, actualizaciones, áreas y consecutivo en `personal`."""

    def __init__(self, conexion=None):
        self._conexion_inyectada = conexion
        self._areas_cache = None

    def _conectar(self):
        if self._conexion_inyectada is not None:
            return self._conexion_inyectada
        return obtener_conexion()

    def _cerrar(self, conn):
        if conn is not None and conn is not self._conexion_inyectada:
            try:
                conn.close()
            except Exception:
                pass

    def inicializar(self):
        """Verifica conexión sin modificar esquema ni insertar filas en el arranque."""
        conn = None
        try:
            conn = self._conectar()
            cur = conn.cursor()
            cur.execute("SELECT 1")
            cur.fetchall()
        except ErrorBD:
            raise
        except Exception as exc:
            raise ErrorBD(f"Error al verificar conexión con personal: {exc}") from exc
        finally:
            self._cerrar(conn)

    def listar_areas(self, refrescar=False):
        """Obtiene áreas activas desde `areas` o devuelve la lista predeterminada."""
        if not refrescar and self._areas_cache:
            return list(self._areas_cache)

        conn = None
        try:
            conn = self._conectar()
            cur = conn.cursor()
            cur.execute("SELECT nombre FROM areas WHERE activo = 1 ORDER BY nombre ASC")
            filas = cur.fetchall() or []
            nombres = [
                str(fila[0]).strip()
                for fila in filas
                if fila and str(fila[0]).strip()
            ]
            if nombres:
                self._areas_cache = nombres
                return list(nombres)
        except Exception:
            pass
        finally:
            self._cerrar(conn)

        self._areas_cache = list(AREAS_DEFAULT)
        return list(self._areas_cache)

    def listar(self):
        """Devuelve la lista de registros de `personal` como diccionarios."""
        conn = None
        try:
            conn = self._conectar()
            cur = conn.cursor(dictionary=True)
            cur.execute(
                "SELECT * FROM personal ORDER BY CAST(numero_empleado AS UNSIGNED) ASC, numero_empleado ASC"
            )
            filas = cur.fetchall() or []
            return [self._normalizar_fila(fila) for fila in filas]
        except ErrorBD:
            raise
        except Exception as exc:
            raise ErrorBD(f"Error al consultar personal: {exc}") from exc
        finally:
            self._cerrar(conn)

    def obtener(self, numero_empleado):
        """Obtiene un registro de `personal` por `numero_empleado` o devuelve None."""
        numero = str(numero_empleado or "").strip()
        if not numero:
            return None
        conn = None
        try:
            conn = self._conectar()
            cur = conn.cursor(dictionary=True)
            cur.execute(
                "SELECT * FROM personal WHERE numero_empleado = %s LIMIT 1",
                (numero,),
            )
            fila = cur.fetchone()
            return self._normalizar_fila(fila) if fila else None
        except ErrorBD:
            raise
        except Exception as exc:
            raise ErrorBD(f"Error al buscar el registro {numero}: {exc}") from exc
        finally:
            self._cerrar(conn)

    def siguiente_numero_empleado(self):
        """Calcula el siguiente número autoincrementable en `personal` (máximo existente + 1)."""
        conn = None
        try:
            conn = self._conectar()
            cur = conn.cursor()
            cur.execute(
                """
                SELECT MAX(CAST(numero_empleado AS UNSIGNED))
                FROM personal
                WHERE numero_empleado REGEXP '^[0-9]+$'
                """
            )
            fila = cur.fetchone()
            max_num = fila[0] if fila and fila[0] is not None else 0
            return str(int(max_num) + 1)
        except Exception:
            try:
                conn2 = self._conectar()
                cur2 = conn2.cursor()
                cur2.execute("SELECT numero_empleado FROM personal")
                filas = cur2.fetchall() or []
                nums = [
                    int(str(f[0]).strip())
                    for f in filas
                    if f and str(f[0]).strip().isdigit()
                ]
                return str((max(nums) + 1) if nums else 1)
            except Exception:
                return "1"
            finally:
                try:
                    self._cerrar(conn2)
                except Exception:
                    pass
        finally:
            self._cerrar(conn)

    def correo_registrado(self, correo, excluir_numero=None):
        """Indica si el correo ya está asignado a otro registro en `personal`."""
        correo_limpio = str(correo or "").strip().lower()
        if not correo_limpio:
            return False
        conn = None
        try:
            conn = self._conectar()
            cur = conn.cursor()
            if excluir_numero:
                cur.execute(
                    """
                    SELECT 1 FROM personal
                    WHERE LOWER(TRIM(correo)) = %s
                      AND numero_empleado <> %s
                    LIMIT 1
                    """,
                    (correo_limpio, str(excluir_numero).strip()),
                )
            else:
                cur.execute(
                    """
                    SELECT 1 FROM personal
                    WHERE LOWER(TRIM(correo)) = %s
                    LIMIT 1
                    """,
                    (correo_limpio,),
                )
            return cur.fetchone() is not None
        except ErrorBD:
            raise
        except Exception as exc:
            raise ErrorBD(f"Error al verificar correo: {exc}") from exc
        finally:
            self._cerrar(conn)

    def guardar_formulario(self, datos, editar=False, numero_original=None):
        """Valida y guarda (alta o edición) un registro en `personal`."""
        limpio = self._preparar_datos(
            datos, editar=editar, numero_original=numero_original
        )
        errores = self._validar_datos(
            limpio, editar=editar, numero_original=numero_original
        )
        if errores:
            return False, "Revisa los campos marcados antes de guardar.", errores

        conn = None
        try:
            conn = self._conectar()
            cur = conn.cursor()

            if not editar:
                limpio["numero_empleado"] = self.siguiente_numero_empleado()
                cur.execute(
                    """
                    INSERT INTO personal (
                        numero_empleado, nombre1, nombre2, apellido1, apellido2,
                        telefono, CP, calle, colonia, tipo, correo,
                        estatus, area, fecha_ingreso
                    ) VALUES (
                        %s, %s, %s, %s, %s,
                        %s, %s, %s, %s, %s, %s,
                        %s, %s, %s
                    )
                    """,
                    tuple(limpio[k] for k in CAMPOS_EMPLEADO),
                )
                conn.commit()
                if isinstance(datos, dict):
                    datos["numero_empleado"] = limpio["numero_empleado"]
                return True, f"Empleado {limpio['numero_empleado']} registrado.", {}

            objetivo = str(numero_original or limpio["numero_empleado"]).strip()
            cur.execute(
                """
                UPDATE personal
                SET nombre1 = %s,
                    nombre2 = %s,
                    apellido1 = %s,
                    apellido2 = %s,
                    telefono = %s,
                    CP = %s,
                    calle = %s,
                    colonia = %s,
                    tipo = %s,
                    correo = %s,
                    estatus = %s,
                    area = %s,
                    fecha_ingreso = %s
                WHERE numero_empleado = %s
                """,
                (
                    limpio["nombre1"],
                    limpio["nombre2"],
                    limpio["apellido1"],
                    limpio["apellido2"],
                    limpio["telefono"],
                    limpio["CP"],
                    limpio["calle"],
                    limpio["colonia"],
                    limpio["tipo"],
                    limpio["correo"],
                    limpio["estatus"],
                    limpio["area"],
                    limpio["fecha_ingreso"],
                    objetivo,
                ),
            )
            conn.commit()
            if cur.rowcount == 0:
                return (
                    False,
                    f"No se encontró el empleado {objetivo} para actualizar.",
                    {
                        "numero_empleado": getattr(
                            val, "MSG_NO_EXISTE_EMPLEADO", "El empleado no existe."
                        )
                    },
                )
            return True, f"Empleado {objetivo} actualizado.", {}

        except ErrorBD as exc:
            if conn is not None:
                try:
                    conn.rollback()
                except Exception:
                    pass
            return False, exc.mensaje or str(exc), {}
        except Exception as exc:
            if conn is not None:
                try:
                    conn.rollback()
                except Exception:
                    pass
            return False, f"Error al guardar en base de datos: {exc}", {}
        finally:
            self._cerrar(conn)

    def crear(self, datos):
        """Atajo directo para crear un registro en `personal`."""
        payload = dict(datos or {})
        ok, mensaje, errores = self.guardar_formulario(payload, editar=False)
        if not ok:
            detalle = "; ".join(errores.values()) if errores else mensaje
            raise ErrorBD(detalle or "No se pudo registrar el empleado.")
        if isinstance(datos, dict) and payload.get("numero_empleado"):
            datos["numero_empleado"] = payload["numero_empleado"]
        return self.obtener(payload.get("numero_empleado"))

    # ---------------------------------------------------------------- helpers
    def _preparar_datos(self, datos, editar=False, numero_original=None):
        src = dict(datos or {})
        out = {}
        for campo in CAMPOS_EMPLEADO:
            if campo == "CP":
                valor = src.get("CP") if "CP" in src else src.get("cp")
            elif campo == "tipo":
                valor = src.get("tipo") if "tipo" in src else src.get("puesto")
            else:
                valor = src.get(campo)
            out[campo] = str(valor or "").strip()

        if editar and numero_original:
            out["numero_empleado"] = str(numero_original).strip()

        if out["area"].lower().startswith("selecciona"):
            out["area"] = ""
        if out["tipo"].lower().startswith("selecciona"):
            out["tipo"] = ""
        if out["estatus"].lower().startswith("selecciona"):
            out["estatus"] = ""

        out["correo"] = out["correo"].lower()
        return out

    def _validar_datos(self, datos, editar=False, numero_original=None):
        errores = {}
        campos_revisar = (
            "nombre1",
            "nombre2",
            "apellido1",
            "apellido2",
            "telefono",
            "CP",
            "calle",
            "colonia",
            "tipo",
            "correo",
            "estatus",
            "area",
            "fecha_ingreso",
        )
        for campo in campos_revisar:
            valor = datos.get(campo, "")
            if campo == "nombre2" and not valor:
                continue
            clave_val = "cp" if campo == "CP" else ("puesto" if campo == "tipo" else campo)
            if hasattr(val, "validar"):
                try:
                    ok, msg = val.validar(clave_val, valor)
                    if not ok:
                        errores[clave_val] = msg or "Dato inválido."
                    continue
                except Exception:
                    pass
            if not valor:
                errores[clave_val] = "Este campo es obligatorio."

        if "area" not in errores and not datos.get("area"):
            errores["area"] = "Selecciona un área válida."

        if "correo" not in errores and datos.get("correo"):
            excluir = numero_original if editar else None
            try:
                if self.correo_registrado(datos["correo"], excluir_numero=excluir):
                    errores["correo"] = getattr(
                        val, "MSG_CORREO_DUPLICADO", "El correo ya está registrado."
                    )
            except ErrorBD:
                pass

        return errores

    @staticmethod
    def _normalizar_fila(fila):
        if not fila:
            return None
        out = dict(fila)
        for campo in CAMPOS_EMPLEADO:
            if out.get(campo) is None:
                out[campo] = ""
            else:
                out[campo] = str(out[campo])
        out["cp"] = out.get("CP", "")
        out["puesto"] = out.get("tipo", "")
        return out