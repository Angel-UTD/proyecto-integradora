from conexionBD import cursor, conexion
class Empleados:
    def __init__(self, numero_empleado, nombre1, nombre2, apellido1, apellido2,
                 correo, CP, calle, colonia, estatus, telefono, tipo, area,
                 especialidad, fecha_ingreso):
        self._numero_empleado = numero_empleado
        self._nombre1 = nombre1
        self._nombre2 = nombre2
        self._apellido1 = apellido1
        self._apellido2 = apellido2
        self._correo = correo
        self._CP = CP
        self._calle = calle
        self._colonia = colonia
        self._estatus = estatus
        self._telefono = telefono
        self._tipo = tipo
        self._area = area
        self._especialidad = especialidad
        self._fecha_ingreso = fecha_ingreso

    def agregar(self):
        try:
            cursor.execute("INSERT INTO personal VALUES (NULL, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)", (self._numero_empleado, self._nombre1, self._nombre2, self._apellido1, self._apellido2, self._correo, self._CP, self._calle, self._calle, self._colonia, self._estatus, self._telefono, self._tipo, self._area, self._especialidad, self._fecha_ingreso))
            conexion.commit()
            return True
        except:
            return False