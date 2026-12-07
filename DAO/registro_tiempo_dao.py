"""Acceso a registro_tiempo; requiere una conexión DB-API con parámetros %s.

Columnas previstas: id_registro, id_empleado, id_proyecto, fecha, horas, tarea.
El llamador confirma o revierte la transacción.
"""


class RegistroTiempoDAO:
    COLUMNAS = "id_registro, id_empleado, id_proyecto, fecha, horas, tarea"

    def __init__(self, conexion):
        self.conexion = conexion

    @staticmethod
    def _registro(fila):
        return dict(zip(("id_registro", "id_empleado", "id_proyecto", "fecha", "horas", "tarea"), fila)) if fila else None

    def crear(self, id_empleado, id_proyecto, fecha, horas, tarea):
        if not isinstance(id_empleado, int) or id_empleado <= 0:
            raise ValueError("El empleado debe tener un ID positivo.")
        if not isinstance(id_proyecto, int) or id_proyecto <= 0:
            raise ValueError("El proyecto debe tener un ID positivo.")
        if not fecha or not tarea or not str(tarea).strip():
            raise ValueError("La fecha y la tarea son obligatorias.")
        if isinstance(horas, bool) or not isinstance(horas, (int, float)) or not 0 < horas <= 24:
            raise ValueError("Las horas deben estar entre 0 y 24.")
        cursor = self.conexion.execute(
            "INSERT INTO registro_tiempo (id_empleado, id_proyecto, fecha, horas, tarea) "
            "VALUES (%s, %s, %s, %s, %s)",
            (id_empleado, id_proyecto, fecha, horas, str(tarea).strip()),
        )
        return cursor.lastrowid

    def buscar_por_id(self, id_registro):
        fila = self.conexion.execute(
            f"SELECT {self.COLUMNAS} FROM registro_tiempo WHERE id_registro = %s",
            (id_registro,),
        ).fetchone()
        return self._registro(fila)

    def listar_por_empleado(self, id_empleado):
        filas = self.conexion.execute(
            f"SELECT {self.COLUMNAS} FROM registro_tiempo WHERE id_empleado = %s "
            "ORDER BY fecha DESC, id_registro DESC", (id_empleado,),
        ).fetchall()
        return [self._registro(fila) for fila in filas]

    def listar_por_proyecto(self, id_proyecto):
        filas = self.conexion.execute(
            f"SELECT {self.COLUMNAS} FROM registro_tiempo WHERE id_proyecto = %s "
            "ORDER BY fecha DESC, id_registro DESC", (id_proyecto,),
        ).fetchall()
        return [self._registro(fila) for fila in filas]

    def actualizar(self, id_registro, fecha, horas, tarea):
        if not fecha or not tarea or not str(tarea).strip():
            raise ValueError("La fecha y la tarea son obligatorias.")
        if isinstance(horas, bool) or not isinstance(horas, (int, float)) or not 0 < horas <= 24:
            raise ValueError("Las horas deben estar entre 0 y 24.")
        cursor = self.conexion.execute(
            "UPDATE registro_tiempo SET fecha = %s, horas = %s, tarea = %s WHERE id_registro = %s",
            (fecha, horas, str(tarea).strip(), id_registro),
        )
        return cursor.rowcount > 0

    def eliminar(self, id_registro):
        cursor = self.conexion.execute(
            "DELETE FROM registro_tiempo WHERE id_registro = %s", (id_registro,),
        )
        return cursor.rowcount > 0
