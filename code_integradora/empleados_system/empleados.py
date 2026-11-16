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

    @property
    def numero_empleado(self):
        return self._numero_empleado

    @numero_empleado.setter
    def numero_empleado(self, numero_empleado):
        self._numero_empleado=numero_empleado

    @property
    def nombre1(self):
        return self._nombre

    @nombre1.setter
    def nombre(self, nombre):
        self._nombre=nombre

    @property
    def nombre2(self):
        return self._nombre

    @nombre2.setter
    def nombre(self, nombre):
        self._nombre=nombre

    @property
    def apellido1(self):
        return self._apellido1

    @apellido1.setter
    def apellido1(self, apellido1):
        self._apellido1=apellido1
    
    @property
    def apellido2(self):
        return self._apellido2
    
    @apellido2.setter
    def apellido2(self, apellido2):
        self._apellido2=apellido2

    @property
    def correo(self):
        return self._correo

    @correo.setter
    def correo(self, correo):
        self._correo = correo

    @property
    def cp(self):
        return self._cp

    @cp.setter
    def CP(self,cp):
        self._cp =cp
    
    @property
    def calle(self):
        return self._calle

    @calle.setter
    def calle(self, calle):
        self._calle=calle    

    @property
    def colonia(self):
        return self._colonia

    @colonia.setter
    def colonia(self, colonia):
        self._colonia = colonia

    @property
    def estatus(self):
        return self._estatus

    @estatus.setter
    def estatus(self, estatus):
        self._estatus=estatus

    @property
    def telefono(self):
        return self._telefono

    @telefono.setter
    def telefono(self, telefono):
        self._telefono = telefono

    @property
    def tipo(self):
        return self._tipo

    @tipo.setter
    def tipo(self,tipo):
        self._tipo = tipo

    @property
    def area(self):
        return self._area

    @area.setter
    def area(self,area):
        self._area=area    

    @property
    def especialidad(self):
        return self._especialidad

    @especialidad.setter
    def especialidad(self, especialidad):
        self._especialidad = especialidad 

    @property
    def fecha_ingreso(self):
        return self._fecha_ingreso

    @fecha_ingreso.setter
    def fecha_ingreso(self, fecha_ingreso):
        self._fecha_ingreso = fecha_ingreso

    

