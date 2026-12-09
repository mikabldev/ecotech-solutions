"""Resumen de horas por proyecto; exportación PDF/Excel aún fuera del alcance."""
from DAO.proyecto_dao import ProyectoDAO
from DAO.registro_tiempo_dao import RegistroTiempoDAO
from SERVICIOS.autenticacion import Autenticacion


class ServicioReportes:
    def __init__(self, conexion):
        self.proyectos = ProyectoDAO(conexion)
        self.tiempos = RegistroTiempoDAO(conexion)

    def horas_por_proyecto(self, sesion, id_proyecto):
        Autenticacion.exigir_rol(sesion, "gerente", "administrador")
        proyecto = self.proyectos.buscar_por_id(id_proyecto)
        if not proyecto:
            raise ValueError("El proyecto no existe.")
        registros = self.tiempos.listar_por_proyecto(id_proyecto)
        return {
            "proyecto": proyecto,
            "total_horas": sum(float(r["horas"]) for r in registros),
            "registros": registros,
        }
