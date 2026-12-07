"""Consultas del rol administrador sobre cuenta_acceso y empleado.

La creación de empleados y cuentas corresponde a sus DAO respectivos.
"""

from DTO.administrador_dto import Administrador


class AdministradorDAO:
    COLUMNAS = ("id_usuario", "id_empleado", "rut", "nombre", "apellido",
                "correo", "activo")
    SELECT = (
        "SELECT c.id_usuario, e.id_empleado, e.rut, e.nombre, e.apellido, "
        "c.correo, c.activo "
        "FROM cuenta_acceso AS c "
        "JOIN empleado AS e ON e.id_empleado = c.id_empleado "
        "WHERE c.rol = 'administrador'"
    )

    def __init__(self, conexion):
        self.conexion = conexion

    @staticmethod
    def _administrador(fila):
        return Administrador(*fila) if fila is not None else None

    def buscar_por_id(self, id_usuario):
        if not isinstance(id_usuario, int) or id_usuario <= 0:
            raise ValueError("El ID de usuario debe ser positivo.")
        fila = self.conexion.execute(
            self.SELECT + " AND c.id_usuario = %s", (id_usuario,),
        ).fetchone()
        return self._administrador(fila)

    def buscar_por_correo(self, correo):
        if not isinstance(correo, str) or not correo.strip():
            raise ValueError("El correo es obligatorio.")
        fila = self.conexion.execute(
            self.SELECT + " AND c.correo = %s", (correo.strip().lower(),),
        ).fetchone()
        return self._administrador(fila)

    def listar(self, solo_activos=False):
        sql = self.SELECT
        if solo_activos:
            sql += " AND c.activo = 1 AND e.activo = 1"
        sql += " ORDER BY e.apellido, e.nombre, c.id_usuario"
        filas = self.conexion.execute(sql).fetchall()
        return [self._administrador(fila) for fila in filas]
