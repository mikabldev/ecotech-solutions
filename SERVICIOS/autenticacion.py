"""Autenticación de cuentas MySQL con PBKDF2 y sal aleatoria."""
import hashlib
import hmac
import os

from DAO.cuenta_acceso_dao import CuentaAccesoDAO
from UTILS.validaciones import correo_valido


ITERACIONES = 600_000


class Autenticacion:
    def __init__(self, conexion):
        self.dao = CuentaAccesoDAO(conexion)

    @staticmethod
    def generar_hash(clave):
        if not isinstance(clave, str) or len(clave) < 8:
            raise ValueError("La contraseña debe tener al menos 8 caracteres.")
        sal = os.urandom(16)
        digest = hashlib.pbkdf2_hmac("sha256", clave.encode(), sal, ITERACIONES)
        return f"pbkdf2_sha256:{ITERACIONES}:{sal.hex()}:{digest.hex()}"

    @staticmethod
    def verificar_hash(clave, almacenado):
        try:
            algoritmo, iteraciones, sal, esperado = almacenado.split(":")
            if algoritmo != "pbkdf2_sha256":
                return False
            numero = int(iteraciones)
            if not 100_000 <= numero <= 1_000_000:
                return False
            calculado = hashlib.pbkdf2_hmac(
                "sha256", clave.encode(), bytes.fromhex(sal), numero
            )
            return hmac.compare_digest(calculado, bytes.fromhex(esperado))
        except (AttributeError, TypeError, ValueError):
            return False

    def registrar(self, id_empleado, correo, clave, rol="empleado"):
        return self.dao.crear(
            id_empleado, correo_valido(correo), self.generar_hash(clave), rol
        )

    def ingresar(self, correo, clave):
        if not isinstance(clave, str) or not clave:
            return None
        try:
            cuenta = self.dao.buscar_por_correo(correo_valido(correo))
        except ValueError:
            return None
        if not cuenta or not cuenta["activo"]:
            return None
        if not self.verificar_hash(clave, cuenta["clave_hash"]):
            return None
        return {campo: cuenta[campo] for campo in
                ("id_usuario", "id_empleado", "correo", "rol", "activo")}

    @staticmethod
    def exigir_rol(sesion, *roles):
        if not sesion or not sesion.get("activo") or sesion.get("rol") not in roles:
            raise PermissionError("No tiene permiso para esta operación.")
