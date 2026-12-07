"""Historial de resultados externos; guarda solo los datos entregados por servicios."""
import json
from datetime import datetime, timezone
from decimal import Decimal


class ConsultaExternaDAO:
    def __init__(self, conexion):
        self.conexion = conexion

    def guardar(self, tipo, resultado, id_proyecto=None):
        if tipo not in ("clima", "tipo_cambio"):
            raise ValueError("Tipo de consulta no permitido.")
        if not isinstance(resultado, dict) or not resultado.get("fuente"):
            raise ValueError("El resultado debe incluir su fuente.")
        datos = json.dumps(resultado, ensure_ascii=False, default=self._serializar)
        cursor = self.conexion.execute(
            "INSERT INTO consulta_externa "
            "(tipo, id_proyecto, datos_json, fuente, fecha_dato, fecha_consulta) "
            "VALUES (%s, %s, %s, %s, %s, %s)",
            (tipo, id_proyecto, datos, resultado["fuente"],
             resultado.get("fecha_dato"),
             resultado.get("fecha_consulta") or datetime.now(timezone.utc).isoformat()),
        )
        return cursor.lastrowid

    @staticmethod
    def _serializar(valor):
        if isinstance(valor, Decimal):
            return str(valor)
        raise TypeError(f"Tipo no serializable: {type(valor).__name__}")

    def listar(self, tipo=None, id_proyecto=None):
        sql = ("SELECT id_consulta, tipo, id_proyecto, datos_json, fuente, "
               "fecha_dato, fecha_consulta FROM consulta_externa WHERE 1 = 1")
        parametros = []
        if tipo is not None:
            if tipo not in ("clima", "tipo_cambio"):
                raise ValueError("Tipo de consulta no permitido.")
            sql += " AND tipo = %s"
            parametros.append(tipo)
        if id_proyecto is not None:
            sql += " AND id_proyecto = %s"
            parametros.append(id_proyecto)
        sql += " ORDER BY id_consulta DESC"
        filas = self.conexion.execute(sql, parametros).fetchall()
        campos = ("id_consulta", "tipo", "id_proyecto", "resultado", "fuente",
                  "fecha_dato", "fecha_consulta")
        return [dict(zip(campos, (*fila[:3], json.loads(fila[3]), *fila[4:])))
                for fila in filas]
