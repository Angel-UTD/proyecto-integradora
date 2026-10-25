class empleados:
    def __init__(self, num_empelados, nombre, apellido1, apellido2, cp, calle, colonia, estatus, telefono, tipo, area, especialidad):
        self._num_empleados = num_empelados
        self._nombre = nombre
        self._apellido1 = apellido1
        self._apellido2 = apellido2
        self._cp = cp
        self._calle = calle
        self._colonia = colonia
        self._estatus = estatus
        self._telefono = telefono
        self._tipo = tipo
        self._area = area
        self._especialidad = especialidad

    @property
    def num_empleados(self):
        return self._num_empleados
    @property
    def nombre(self):
        return self._nombre
    @property
    def apellido1(self):
        return self._apellido1
 