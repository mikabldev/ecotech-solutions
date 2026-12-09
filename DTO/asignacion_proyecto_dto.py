"""Participación de un empleado en un proyecto."""
from dataclasses import dataclass


@dataclass
class AsignacionProyecto:
    id_asignacion: int | None = None
    id_empleado: int | None = None
    id_proyecto: int | None = None
    fecha_inicio: str = ""
    fecha_fin: str | None = None
    activo: bool = True
