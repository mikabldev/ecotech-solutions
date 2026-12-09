"""Validaciones compartidas de entrada."""
from datetime import date
from decimal import Decimal, InvalidOperation


def texto_obligatorio(valor, nombre):
    if not isinstance(valor, str) or not valor.strip():
        raise ValueError(f"{nombre} es obligatorio.")
    return valor.strip()


def id_positivo(valor, nombre="ID"):
    if isinstance(valor, bool) or not isinstance(valor, int) or valor <= 0:
        raise ValueError(f"{nombre} debe ser un entero positivo.")
    return valor


def correo_valido(valor):
    correo = texto_obligatorio(valor, "Correo").lower()
    if correo.count("@") != 1 or "." not in correo.split("@")[1]:
        raise ValueError("El correo no es válido.")
    return correo


def fecha_iso(valor):
    try:
        return date.fromisoformat(texto_obligatorio(valor, "Fecha")).isoformat()
    except ValueError as error:
        raise ValueError("La fecha debe tener formato AAAA-MM-DD.") from error


def horas_validas(valor):
    try:
        horas = Decimal(str(valor))
    except (InvalidOperation, ValueError):
        raise ValueError("Las horas deben ser numéricas.") from None
    if not horas.is_finite() or not Decimal("0") < horas <= Decimal("24"):
        raise ValueError("Las horas deben estar entre 0 y 24.")
    return horas
