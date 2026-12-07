# Registro de uso de IA:
# - Prompt utilizado: "Ayúdame a crear la primera parte del módulo Empleado: la clase Empleado en DTO/empleado_dto.py con atributos básicos y método para mostrar datos, ya que la base de datos aún está vacía."
# - Decisión tomada: Se estructuró la clase Empleado con atributos estándar de identificación, contacto, cargo, departamento y estado activo, dejando valores por defecto para facilitar su instanciación y ajustarlos luego cuando se defina ecotech_base.sql.
from DTO.cuenta_acceso_dto import Usuario

class Empleado(Usuario):
    def __init__(self, id_usuario= None,rut= "", nombre="", apellido="", correo= "", rol= "empleado", activo= True, departamento = "", proyecto = ""):
        super().__init__(id_usuario, rut, nombre, apellido, correo, rol, activo)
        self.__departamento = departamento.strip() if isinstance(departamento, str) else ""
        self.__proyecto = proyecto.strip() if isinstance(proyecto, str) else ""

    @property
    def departamento(self):
        return self.__departamento    

    @property
    def proyecto(self):
        return self.__proyecto
    
    def __str__(self):
        estado = "Activo" if self.activo else "Inactivo"
        return (
        f"ID: {self.id_usuario} | RUT: {self.rut} | "
        f"Nombre: {self.nombre} {self.apellido} | "
        f"Rol: {self.rol} | Departamento: {self.departamento} | "
        f"Proyecto: {self.proyecto} | Correo: {self.correo} | Estado: {estado}"
        )
