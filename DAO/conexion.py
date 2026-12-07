"""Conexión MySQL para los DAO. Credenciales mediante variables de entorno."""

import os
from pathlib import Path


class Resultado:
    def __init__(self, filas, lastrowid, rowcount):
        self._filas = filas
        self.lastrowid = lastrowid
        self.rowcount = rowcount

    def fetchone(self):
        return self._filas[0] if self._filas else None

    def fetchall(self):
        return self._filas

    def close(self):
        pass


class Conexion:
    def __init__(self, *, host=None, puerto=None, usuario=None, clave=None, base=None):
        self.config = {
            "host": host or os.getenv("ECOTECH_DB_HOST", "localhost"),
            "port": int(puerto or os.getenv("ECOTECH_DB_PORT", "3306")),
            "user": usuario or os.getenv("ECOTECH_DB_USER"),
            "password": clave if clave is not None else os.getenv("ECOTECH_DB_PASSWORD"),
            "database": base or os.getenv("ECOTECH_DB_NAME", "ecotech"),
            "autocommit": False,
        }
        self._conexion = None

    def abrir(self):
        if self._conexion is None:
            if not self.config["user"] or self.config["password"] is None:
                raise ValueError("Configure ECOTECH_DB_USER y ECOTECH_DB_PASSWORD.")
            import mysql.connector

            self._conexion = mysql.connector.connect(**self.config)
        return self

    def execute(self, consulta, parametros=()):
        """Ejecuta SQL y devuelve resultados independientes del cursor."""
        self.abrir()
        cursor = self._conexion.cursor(buffered=True)
        try:
            cursor.execute(consulta, tuple(parametros))
            filas = cursor.fetchall() if cursor.with_rows else []
            return Resultado(filas, cursor.lastrowid, cursor.rowcount)
        finally:
            cursor.close()

    def crear_tablas(self):
        """Aplica el esquema MySQL sin eliminar tablas existentes."""
        sql = (Path(__file__).resolve().parent.parent / "BASE" / "ecotech_base.sql").read_text(encoding="utf-8")
        for sentencia in sql.split(";"):
            if sentencia.strip():
                cursor = self.execute(sentencia)
                cursor.close()

    def confirmar(self):
        self.abrir()
        self._conexion.commit()

    def revertir(self):
        self.abrir()
        self._conexion.rollback()

    def cerrar(self):
        if self._conexion is not None:
            self._conexion.close()
            self._conexion = None

    def __enter__(self):
        return self.abrir()

    def __exit__(self, tipo, valor, traza):
        try:
            if tipo is None:
                self.confirmar()
            else:
                self.revertir()
        finally:
            self.cerrar()
