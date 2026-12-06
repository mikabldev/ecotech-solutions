# Registro de uso de IA:
# - Prompt utilizado: "Ayúdame a crear la primera parte del módulo Empleado: la clase Empleado en DTO/empleado_dto.py con atributos básicos y método para mostrar datos, ya que la base de datos aún está vacía."
# - Decisión tomada: Se estructuró la clase Empleado con atributos estándar de identificación, contacto, cargo, departamento y estado activo, dejando valores por defecto para facilitar su instanciación y ajustarlos luego cuando se defina ecotech_base.sql.


class Empleado:
    def _init_(
        self,
        id_empleado=None,
        rut=None,
        nombre=None,
        apellido=None,
        correo=None,
        telefono=None,
        cargo=None,
        id_departamento=None,
        fecha_ingreso=None,
        activo=True,
    ):
        self.id_empleado = id_empleado
        self.rut = rut
        self.nombre = nombre
        self.apellido = apellido
        self.correo = correo
        self.telefono = telefono
        self.cargo = cargo
        self.id_departamento = id_departamento
        self.fecha_ingreso = fecha_ingreso
        self.activo = activo

    def _str_(self):
        estado = "Activo" if self.activo else "Inactivo"
        return (
            f"ID: {self.id_empleado} | RUT: {self.rut} | "
            f"Nombre: {self.nombre} {self.apellido} | "
            f"Cargo: {self.cargo} | Correo: {self.correo} | Estado: {estado}"
        )