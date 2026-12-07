from DTO.cuenta_acceso_dto import Usuario
from DTO.registro_tiempo_dto import SolicitudHorasExtra

class Gerente(Usuario):
    def __init__(self, id_usuario= None, rut= "", nombre="", apellido="", correo="", rol= "gerente", activo= True, departamento_a_cargo= ""):
        super().__init__(id_usuario, rut, nombre, apellido, correo, rol, activo)
        self.__departamento_a_cargo = departamento_a_cargo.strip() if isinstance(departamento_a_cargo, str) else ""

    @property 
    def departamento_a_cargo(self):
        return self.__departamento_a_cargo

    def aprobar_horas_extra(self, solicitud: SolicitudHorasExtra, aprobar: bool) -> bool:
        if not self.activo:
            return False
        if not isinstance(solicitud, SolicitudHorasExtra):
            raise TypeError("Debe proporcionar un objeto SolicitudHorasExtra válido.")

        solicitud.aprobada = bool(aprobar)
        return bool(solicitud.aprobada)

    



        


    
    


