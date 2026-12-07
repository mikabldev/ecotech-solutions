"""Operaciones comunes con nombres de columnas fijos y valores parametrizados."""


class BaseDAO:
    tabla = None
    clave = None
    columnas = ()
    campos_editables = ()

    def __init__(self, conexion):
        self.conexion = conexion

    def _fila(self, fila):
        return dict(zip(self.columnas, fila)) if fila is not None else None

    def buscar_por_id(self, identificador):
        columnas = ", ".join(self.columnas)
        fila = self.conexion.execute(
            f"SELECT {columnas} FROM {self.tabla} WHERE {self.clave} = %s",
            (identificador,),
        ).fetchone()
        return self._fila(fila)

    def listar(self):
        columnas = ", ".join(self.columnas)
        filas = self.conexion.execute(
            f"SELECT {columnas} FROM {self.tabla} ORDER BY {self.clave}"
        ).fetchall()
        return [self._fila(fila) for fila in filas]

    def listar_filtrado(self, campo, valor):
        if campo not in self.columnas:
            raise ValueError("Campo de búsqueda no permitido.")
        columnas = ", ".join(self.columnas)
        filas = self.conexion.execute(
            f"SELECT {columnas} FROM {self.tabla} WHERE {campo} = %s ORDER BY {self.clave}",
            (valor,),
        ).fetchall()
        return [self._fila(fila) for fila in filas]

    def crear(self, **datos):
        if not datos or set(datos) - set(self.campos_editables):
            raise ValueError("Campos de creación no permitidos.")
        campos = tuple(datos)
        nombres = ", ".join(campos)
        marcadores = ", ".join("%s" for _ in campos)
        cursor = self.conexion.execute(
            f"INSERT INTO {self.tabla} ({nombres}) VALUES ({marcadores})",
            tuple(datos[campo] for campo in campos),
        )
        return cursor.lastrowid

    def actualizar(self, identificador, **datos):
        if not datos or set(datos) - set(self.campos_editables):
            raise ValueError("Campos de actualización no permitidos.")
        asignaciones = ", ".join(f"{campo} = %s" for campo in datos)
        cursor = self.conexion.execute(
            f"UPDATE {self.tabla} SET {asignaciones} WHERE {self.clave} = %s",
            (*datos.values(), identificador),
        )
        return cursor.rowcount > 0

    def eliminar(self, identificador):
        cursor = self.conexion.execute(
            f"DELETE FROM {self.tabla} WHERE {self.clave} = %s",
            (identificador,),
        )
        return cursor.rowcount > 0
