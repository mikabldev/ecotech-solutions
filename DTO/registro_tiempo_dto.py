class SolicitudHorasExtra:
    def __init__(self, id_solicitud=None, empleado=None, cantidad_horas=0.0, motivo=""):
        self.__id_solicitud = id_solicitud
        self.__empleado = empleado
        self.__cantidad_horas = float(cantidad_horas) if cantidad_horas else 0.0
        self.__motivo = motivo.strip() if isinstance(motivo, str) else ""
        self.__aprobada = None  # None: Pendiente | True: Aprobada | False: Rechazada

    @property
    def id_solicitud(self):
        return self.__id_solicitud

    @property
    def empleado(self):
        return self.__empleado

    @property
    def cantidad_horas(self):
        return self.__cantidad_horas

    @property
    def motivo(self):
        return self.__motivo

    @property
    def aprobada(self):
        return self.__aprobada

    @aprobada.setter
    def aprobada(self, valor: bool):
        if not isinstance(valor, bool):
            raise ValueError("La decisión debe ser un valor booleano (True o False).")
        self.__aprobada = valor

    def __str__(self):
        if self.__aprobada is None:
            estado = "Pendiente"
        elif self.__aprobada:
            estado = "Aprobada"
        else:
            estado = "Rechazada"

        nombre_emp = (
            f"{self.__empleado.nombre} {self.__empleado.apellido}".strip()
            if self.__empleado is not None
            else "Sin asignar"
        )
        return (
            f"Solicitud #{self.__id_solicitud} | Empleado: {nombre_emp} | "
            f"Horas Extra: {self.__cantidad_horas} | Motivo: {self.__motivo} | Estado: {estado}"
        )


class RegistroTiempo:
    JORNADA_NORMAL = 8.0

    def __init__(
        self,
        id_registro=None,
        empleado=None,
        proyecto=None,
        fecha="",
        horas_trabajadas=0.0,
        descripcion=""
    ):
        self.__id_registro = id_registro
        self.__empleado = empleado
        self.__proyecto = proyecto
        self.__fecha = fecha.strip() if isinstance(fecha, str) else str(fecha or "")
        self.__horas_trabajadas = float(horas_trabajadas) if horas_trabajadas else 0.0
        self.__descripcion = descripcion.strip() if isinstance(descripcion, str) else ""
        # Si excede 8.0 horas al crearse, genera la solicitud automáticamente
        self.__solicitud_horas_extra = self._generar_solicitud_si_corresponde()

    def _generar_solicitud_si_corresponde(self):
        if self.__horas_trabajadas > self.JORNADA_NORMAL:
            excedente = round(self.__horas_trabajadas - self.JORNADA_NORMAL, 2)
            motivo_auto = f"Exceso de jornada ({self.__fecha}): {self.__descripcion}".strip(": ")
            return SolicitudHorasExtra(
                id_solicitud=self.__id_registro,
                empleado=self.__empleado,
                cantidad_horas=excedente,
                motivo=motivo_auto
            )
        return None

    @property
    def id_registro(self):
        return self.__id_registro

    @property
    def empleado(self):
        return self.__empleado

    @property
    def proyecto(self):
        return self.__proyecto

    @property
    def fecha(self):
        return self.__fecha

    @property
    def horas_trabajadas(self):
        return self.__horas_trabajadas

    @horas_trabajadas.setter
    def horas_trabajadas(self, valor: float):
        horas = float(valor)
        if horas <= 0 or horas > 24:
            raise ValueError("Las horas trabajadas deben ser mayores a 0 y no exceder 24.")
        self.__horas_trabajadas = horas
        # Actualiza la solicitud si se modifican las horas después de crear el registro
        self.__solicitud_horas_extra = self._generar_solicitud_si_corresponde()

    @property
    def descripcion(self):
        return self.__descripcion

    @property
    def solicitud_horas_extra(self):
        return self.__solicitud_horas_extra

    def __str__(self):
        nombre_emp = (
            f"{self.__empleado.nombre} {self.__empleado.apellido}".strip()
            if self.__empleado is not None
            else "Sin asignar"
        )
        aviso_extra = (
            f" [Solicitud HE generada: {self.__solicitud_horas_extra.cantidad_horas} hrs]"
            if self.__solicitud_horas_extra is not None
            else ""
        )
        return (
            f"Registro #{self.__id_registro} | Empleado: {nombre_emp} | "
            f"Fecha: {self.__fecha} | Horas: {self.__horas_trabajadas}{aviso_extra}"
        )
﻿# Clase pendiente de implementación según el modelo definitivo del proyecto.
# class RegistroTiempo:
#     pass
