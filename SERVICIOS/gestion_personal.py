"""Casos de uso de personal y departamentos."""
from DAO.departamento_dao import DepartamentoDAO
from DAO.empleado_dao import EmpleadoDAO
from SERVICIOS.autenticacion import Autenticacion
from UTILS.validaciones import correo_valido, texto_obligatorio


class GestionPersonal:
    def __init__(self, conexion):
        self.departamentos = DepartamentoDAO(conexion)
        self.empleados = EmpleadoDAO(conexion)

    def crear_departamento(self, sesion, nombre, descripcion=None):
        Autenticacion.exigir_rol(sesion, "administrador")
        return self.departamentos.crear(
            nombre=texto_obligatorio(nombre, "Nombre"), descripcion=descripcion
        )

    def crear_empleado(self, sesion, rut, nombre, apellido, correo, id_departamento,
                      cargo=None, telefono=None, fecha_ingreso=None):
        Autenticacion.exigir_rol(sesion, "administrador")
        if not self.departamentos.buscar_por_id(id_departamento):
            raise ValueError("El departamento no existe.")
        return self.empleados.crear(
            rut=texto_obligatorio(rut, "RUT"),
            nombre=texto_obligatorio(nombre, "Nombre"),
            apellido=texto_obligatorio(apellido, "Apellido"),
            correo=correo_valido(correo),
            id_departamento=id_departamento, cargo=cargo, telefono=telefono,
            fecha_ingreso=fecha_ingreso,
        )

    def mis_datos(self, sesion):
        Autenticacion.exigir_rol(sesion, "empleado", "gerente", "administrador")
        return self.empleados.buscar_por_id(sesion["id_empleado"])
