"""Asignaciones y registros de tiempo sobre proyectos persistidos."""
from DAO.asignacion_proyecto_dao import AsignacionProyectoDAO
from DAO.empleado_dao import EmpleadoDAO
from DAO.proyecto_dao import ProyectoDAO
from DAO.registro_tiempo_dao import RegistroTiempoDAO
from SERVICIOS.autenticacion import Autenticacion
from UTILS.validaciones import fecha_iso, horas_validas, texto_obligatorio


class GestionProyectos:
    def __init__(self, conexion):
        self.proyectos = ProyectoDAO(conexion)
        self.empleados = EmpleadoDAO(conexion)
        self.asignaciones = AsignacionProyectoDAO(conexion)
        self.tiempos = RegistroTiempoDAO(conexion)

    def crear_proyecto(self, sesion, nombre, ciudad, pais_codigo, descripcion=None,
                      region=None):
        Autenticacion.exigir_rol(sesion, "administrador")
        pais = texto_obligatorio(pais_codigo, "País").upper()
        if len(pais) != 2 or not pais.isalpha():
            raise ValueError("El código de país debe tener dos letras.")
        return self.proyectos.crear(
            nombre=texto_obligatorio(nombre, "Nombre"), ciudad=texto_obligatorio(ciudad, "Ciudad"),
            pais_codigo=pais, descripcion=descripcion, region=region
        )

    def asignar(self, sesion, id_empleado, id_proyecto, fecha_inicio):
        Autenticacion.exigir_rol(sesion, "gerente", "administrador")
        if not self.empleados.buscar_por_id(id_empleado):
            raise ValueError("El empleado no existe.")
        if not self.proyectos.buscar_por_id(id_proyecto):
            raise ValueError("El proyecto no existe.")
        if any(a["activo"] and a["id_proyecto"] == id_proyecto
               for a in self.asignaciones.listar_por_empleado(id_empleado)):
            raise ValueError("El empleado ya tiene una asignación activa en ese proyecto.")
        return self.asignaciones.crear(
            id_empleado=id_empleado, id_proyecto=id_proyecto,
            fecha_inicio=fecha_iso(fecha_inicio), activo=True
        )

    def proyectos_de_empleado(self, sesion):
        Autenticacion.exigir_rol(sesion, "empleado", "gerente", "administrador")
        return [
            self.proyectos.buscar_por_id(a["id_proyecto"])
            for a in self.asignaciones.listar_por_empleado(sesion["id_empleado"])
            if a["activo"]
        ]

    def registrar_horas(self, sesion, id_proyecto, fecha, horas, tarea):
        Autenticacion.exigir_rol(sesion, "empleado", "gerente", "administrador")
        if not any(a["activo"] and a["id_proyecto"] == id_proyecto
                   for a in self.asignaciones.listar_por_empleado(sesion["id_empleado"])):
            raise ValueError("Debe tener una asignación activa al proyecto.")
        return self.tiempos.crear(
            sesion["id_empleado"], id_proyecto, fecha_iso(fecha),
            float(horas_validas(horas)), texto_obligatorio(tarea, "Tarea")
        )
