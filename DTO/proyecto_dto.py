"""Entidad proyecto con ubicación para el servicio de clima."""
from dataclasses import dataclass


@dataclass
class Proyecto:
    id_proyecto: int | None = None
    nombre: str = ""
    descripcion: str | None = None
    ciudad: str = ""
    pais_codigo: str = ""
    region: str | None = None
    latitud: float | None = None
    longitud: float | None = None
    activo: bool = True

    def __post_init__(self):
        if self.pais_codigo:
            self.pais_codigo = self.pais_codigo.strip().upper()
            if len(self.pais_codigo) != 2 or not self.pais_codigo.isalpha():
                raise ValueError("El código de país debe tener dos letras.")
