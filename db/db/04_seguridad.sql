CREATE USER 'asistencia_app'@'%'
IDENTIFIED BY 'PasswordSegura123';

GRANT SELECT, INSERT, UPDATE
ON bd_asistencias.*
TO 'asistencia_app'@'%';

FLUSH PRIVILEGES;
#Ejemplo de consulta
numero_empleado = input()

cursor.execute(
    "SELECT * FROM personal WHERE numero_empleado = %s",
    (numero_empleado,)
)
