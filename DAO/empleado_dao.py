from DTO.empleado_dto import Empleado


class EmpleadoDAO:
    def __init__(self, conexion):
        self.conexion = conexion

    def buscar_por_rut(self, rut):
        cursor = self.conexion.cursor()
        cursor.execute(
            "SELECT id_empleado, rut, nombre, apellido, correo, telefono, "
            "cargo, id_departamento, fecha_ingreso, activo "
            "FROM empleado WHERE rut = ?",
            (rut,),
        )
        fila = cursor.fetchone()
        if fila:
            return Empleado(*fila)
        return None