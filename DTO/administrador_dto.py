"""Vista de una cuenta con rol administrador y sus datos de empleado.

No almacena ni expone el hash de contraseña.
"""

from DTO.cuenta_acceso_dto import Usuario


class Administrador(Usuario):
    def __init__(
        self, id_usuario, id_empleado, rut, nombre, apellido, correo,
        activo=True,
    ):
        if not isinstance(id_usuario, int) or id_usuario <= 0:
            raise ValueError("El ID de usuario debe ser positivo.")
        if not isinstance(id_empleado, int) or id_empleado <= 0:
            raise ValueError("El ID de empleado debe ser positivo.")
        if not isinstance(rut, str) or not rut.strip():
            raise ValueError("El RUT es obligatorio.")
        if not isinstance(correo, str) or not correo.strip():
            raise ValueError("El correo es obligatorio.")
        super().__init__(id_usuario, nombre, apellido, correo, "administrador", activo)
        self._id_empleado = id_empleado
        self._rut = rut.strip()

    @property
    def id_empleado(self):
        return self._id_empleado

    @property
    def rut(self):
        return self._rut

    def diccionario(self):
        datos = super().diccionario()
        datos.update(id_empleado=self.id_empleado, rut=self.rut)
        return datos
