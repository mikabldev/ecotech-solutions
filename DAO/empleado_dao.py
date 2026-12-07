"""Operaciones de empleados. Devuelve diccionarios mientras se completa el DTO."""
from DAO._base import BaseDAO


class EmpleadoDAO(BaseDAO):
    tabla = "empleado"
    clave = "id_empleado"
    columnas = ("id_empleado", "rut", "nombre", "apellido", "correo", "telefono",
                "cargo", "id_departamento", "fecha_ingreso", "activo")
    campos_editables = ("rut", "nombre", "apellido", "correo", "telefono",
                       "cargo", "id_departamento", "fecha_ingreso", "activo")

    def buscar_por_rut(self, rut):
        resultados = self.listar_filtrado("rut", rut)
        return resultados[0] if resultados else None

    def buscar_por_correo(self, correo):
        resultados = self.listar_filtrado("correo", correo)
        return resultados[0] if resultados else None

    def listar_por_departamento(self, id_departamento):
        return self.listar_filtrado("id_departamento", id_departamento)
