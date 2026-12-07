"""Operaciones de proyectos y su ubicación para el clima."""
from DAO._base import BaseDAO


class ProyectoDAO(BaseDAO):
    tabla = "proyecto"
    clave = "id_proyecto"
    columnas = ("id_proyecto", "nombre", "descripcion", "ciudad", "pais_codigo",
                "region", "latitud", "longitud", "activo")
    campos_editables = ("nombre", "descripcion", "ciudad", "pais_codigo",
                       "region", "latitud", "longitud", "activo")
