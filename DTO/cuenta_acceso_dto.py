class Usuario:
    ROLES_VALIDOS = ("empleado", "administrador", "gerente")

    def __init__(
            self,
            id_usuario= None,
            nombre="",
            apellido="",
            correo="",
            rol= "",
            activo= True,
            ):
        self.__id_usuario = id_usuario
        self.__nombre = nombre.strip() if isinstance(nombre, str) else ""
        self.__apellido = apellido.strip() if isinstance(apellido, str) else ""
        self.__correo = correo.strip().lower()if isinstance(correo, str) else ""
        rol_limpio = rol.strip().lower() if isinstance(rol, str) else "empleado"
        self.__rol = rol_limpio if rol_limpio in self.ROLES_VALIDOS else "empleado"
        self.__activo = bool(activo)

    @property
    def id_usuario(self):
        return self.__id_usuario

    @property
    def nombre(self):
        return self.__nombre

    @property
    def apellido(self):
        return self.__apellido

    @property
    def correo(self):
        return self.__correo

    @property
    def rol(self):
        return self.__rol

    @property
    def activo(self):
        return self.__activo

    def empleado(self):
        return self.__rol == "empleado"

    def administrador(self):
        return self.__rol == "administrador"

    def gerente(self):
        return self.__rol == "gerente"

    def diccionario(self):
        return {
            "id_usuario": self.__id_usuario,
            "nombre": self.__nombre,
            "apellido": self.__apellido,
            "correo": self.__correo,
            "rol": self.__rol,
            "activo": self.__activo
        }       

    def __str__(self):
        estado = "Activo" if self.__activo else "Inactivo"
        return (
            f"[{self.__id_usuario}] {self.__nombre} |" 
            f"{self.__correo} | Rol: {self.__rol} | {estado}"
        )
