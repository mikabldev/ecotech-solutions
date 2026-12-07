"""Cuentas con conexión DB-API (marcadores %s); transacciones a cargo del llamador.

Esquema previsto: id_usuario, id_empleado, correo, clave_hash, rol, activo.
El servicio de autenticación genera y verifica el hash.
"""


class CuentaAccesoDAO:
    COLUMNAS = "id_usuario, id_empleado, correo, clave_hash, rol, activo"
    ROLES = frozenset(("empleado", "administrador", "gerente"))

    def __init__(self, conexion):
        self.conexion = conexion

    @staticmethod
    def _cuenta(fila):
        campos = ("id_usuario", "id_empleado", "correo", "clave_hash", "rol", "activo")
        return dict(zip(campos, fila)) if fila else None

    @classmethod
    def _validar(cls, correo, clave_hash, rol):
        if not isinstance(correo, str) or not correo.strip() or "@" not in correo:
            raise ValueError("El correo no es válido.")
        if not isinstance(clave_hash, str) or not clave_hash.strip():
            raise ValueError("Se requiere un hash de contraseña.")
        if rol not in cls.ROLES:
            raise ValueError("El rol no es válido.")

    def crear(self, id_empleado, correo, clave_hash, rol="empleado", activo=True):
        self._validar(correo, clave_hash, rol)
        if not isinstance(id_empleado, int) or id_empleado <= 0:
            raise ValueError("El empleado debe tener un ID positivo.")
        cursor = self.conexion.execute(
            "INSERT INTO cuenta_acceso (id_empleado, correo, clave_hash, rol, activo) "
            "VALUES (%s, %s, %s, %s, %s)",
            (id_empleado, correo.strip().lower(), clave_hash, rol, int(activo)),
        )
        return cursor.lastrowid

    def buscar_por_id(self, id_usuario):
        fila = self.conexion.execute(
            f"SELECT {self.COLUMNAS} FROM cuenta_acceso WHERE id_usuario = %s",
            (id_usuario,),
        ).fetchone()
        return self._cuenta(fila)

    def buscar_por_correo(self, correo):
        if not isinstance(correo, str) or not correo.strip():
            return None
        fila = self.conexion.execute(
            f"SELECT {self.COLUMNAS} FROM cuenta_acceso WHERE correo = %s",
            (correo.strip().lower(),),
        ).fetchone()
        return self._cuenta(fila)

    def actualizar_hash(self, id_usuario, clave_hash):
        if not isinstance(clave_hash, str) or not clave_hash.strip():
            raise ValueError("Se requiere un hash de contraseña.")
        cursor = self.conexion.execute(
            "UPDATE cuenta_acceso SET clave_hash = %s WHERE id_usuario = %s",
            (clave_hash, id_usuario),
        )
        return cursor.rowcount > 0

    def cambiar_estado(self, id_usuario, activo):
        cursor = self.conexion.execute(
            "UPDATE cuenta_acceso SET activo = %s WHERE id_usuario = %s",
            (int(bool(activo)), id_usuario),
        )
        return cursor.rowcount > 0
