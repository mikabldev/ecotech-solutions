"""Horas trabajadas por empleado en un proyecto."""
from dataclasses import dataclass
from decimal import Decimal


@dataclass
class RegistroTiempo:
    id_registro: int | None = None
    id_empleado: int | None = None
    id_proyecto: int | None = None
    fecha: str = ""
    horas: Decimal = Decimal("0")
    tarea: str = ""

    def __post_init__(self):
        self.horas = Decimal(str(self.horas))
        if not Decimal("0") < self.horas <= Decimal("24"):
            raise ValueError("Las horas deben estar entre 0 y 24.")
        if not self.tarea.strip():
            raise ValueError("La tarea es obligatoria.")
