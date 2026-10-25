class Empleados:
    def _init_(self, numero_empleado, nombre, apellido1, apellido2, 
                 correo, CP, calle, colonia, estatus, 
                 telefono,tipo,area,especialidad):
        self._numero_empleado=numero_empleado
        self._nombre=nombre
        self._apellido1=apellido1
        self._apellido2=apellido2
        self._correo=correo
        self._CP=CP
        self._calle=calle
        self._colonia=colonia
        self._estatus=estatus
        self._telefono=telefono
        self._tipo=tipo
        self._area=area
        self._especialidad=especialidad

    def agregar(self):
        pass
    def consultar(self):
        return ()
    def modificar(self):
        pass
    def eliminar(self):
        pass

    @property
    def numero_empleado(self):
        return self._numero_empleado

    @numero_empleado.setter
    def numero_empleado(self, numero_empleado):
        self._numero_empleado=numero_empleado

    @property
    def nombre(self):
        return self._nombre

    @nombre.setter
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
    def correo(self,correo):
        self._correo = correo

    @property
    def CP(self):
        return self._CP

    @CP.setter
    def CP(self,CP):
        self._CP =CP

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
    def especialidad(self,especialidad):
        self._especialidad=especialidad
