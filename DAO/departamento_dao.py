"""Operaciones de departamentos."""
from DAO._base import BaseDAO


class DepartamentoDAO(BaseDAO):
    tabla = "departamento"
    clave = "id_departamento"
    columnas = ("id_departamento", "nombre", "descripcion")
    campos_editables = ("nombre", "descripcion")
