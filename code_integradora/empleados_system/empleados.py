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
    @property
    def apellido2(self):
        return self._apellido2
    @property
    def cp(self):
        return self._cp
    @property
    def calle(self):
        return self._calle
    @property
    def colonia(self):
        return self._colonia
    @property
    def estatus(self):
        return self._estatus
    @property
    def telefono(self):
        return self._telefono
    @property
    def tipo(self):
        return self._tipo
    @property
    def area(self):
        return self._area
    @property
    def especialidad(self):
        return self._especialidad

    @num_empleados.setter
    def num_empleados(self, empleados):
        self._num_empleados = empleados
    @nombre.setter
    def nombre(self, nombre):
        self._nombre = nombre
    @apellido1.setter
    def apellido1(self, apellido1):
        self._apellido1 = apellido1
    @apellido2.setter
    def apellido2(self, apellido2):
        self._apellido2 = apellido2
    @cp.setter
    def cp(self, cp):
        self._cp = cp
    @calle.setter
    def calle(self, calle):
        self._calle = calle
    @colonia.setter
    def colonia(self, colonia):
        self._colonia = colonia
    @estatus.setter
    def estatus(self, estatus):
        self._estatus = estatus
    @telefono.setter
    def telefono(self, telefono):
        self._telefono = telefono
    @tipo.setter
    def tipo(self, tipo):
        self._tipo = tipo
    @area.setter
    def area(self, area):
        self._area = area
    @especialidad.setter
    def especialidad(self, especialidad):
        self._especialidad = especialidad
    
 