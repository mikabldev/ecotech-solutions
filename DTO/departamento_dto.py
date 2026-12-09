"""Entidad departamento."""
from dataclasses import dataclass


@dataclass
class Departamento:
    id_departamento: int | None = None
    nombre: str = ""
    descripcion: str | None = None
