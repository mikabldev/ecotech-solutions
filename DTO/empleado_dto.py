"""Entidad empleado vinculada a un departamento."""
class Empleado:
    def __init__(self, id_empleado=None, rut=None, nombre=None, apellido=None,
                 correo=None, telefono=None, cargo=None, id_departamento=None,
                 fecha_ingreso=None, activo=True):
        self.id_empleado = id_empleado
        self.rut = rut
        self.nombre = nombre
        self.apellido = apellido
        self.correo = correo
        self.telefono = telefono
        self.cargo = cargo
        self.id_departamento = id_departamento
        self.fecha_ingreso = fecha_ingreso
        self.activo = bool(activo)

    def __str__(self):
        return f"{self.nombre} {self.apellido} ({self.rut})"
