"""Participación formal de empleados en proyectos."""
from DAO._base import BaseDAO


class AsignacionProyectoDAO(BaseDAO):
    tabla = "asignacion_proyecto"
    clave = "id_asignacion"
    columnas = ("id_asignacion", "id_empleado", "id_proyecto", "fecha_inicio",
                "fecha_fin", "activo")
    campos_editables = ("id_empleado", "id_proyecto", "fecha_inicio",
                       "fecha_fin", "activo")

    def listar_por_empleado(self, id_empleado):
        return self.listar_filtrado("id_empleado", id_empleado)

    def listar_por_proyecto(self, id_proyecto):
        return self.listar_filtrado("id_proyecto", id_proyecto)
