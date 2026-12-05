"""Transporte HTTP compartido y errores seguros para los servicios externos."""

import requests


class ErrorServicioExterno(Exception):
    """Fallo recuperable que puede mostrarse al usuario sin revelar secretos."""


class RespuestaInvalida(ErrorServicioExterno):
    """El proveedor respondió, pero sus datos no son utilizables."""


class ClienteAPI:
    def __init__(self, timeout=10):
        if isinstance(timeout, bool) or not isinstance(timeout, (int, float)):
            raise ValueError("El tiempo de espera debe ser numérico.")
        if not 0 < timeout <= 60:
            raise ValueError("El tiempo de espera debe estar entre 0 y 60 segundos.")
        self.timeout = timeout

    def obtener_json(self, url, params=None):
        try:
            with requests.get(url, params=params, timeout=self.timeout) as respuesta:
                respuesta.raise_for_status()
                datos = respuesta.json()
        except requests.exceptions.Timeout:
            raise ErrorServicioExterno("El servicio excedió el tiempo de espera.") from None
        except requests.exceptions.HTTPError:
            raise ErrorServicioExterno("El servicio rechazó la consulta o no está disponible.") from None
        except requests.exceptions.RequestException:
            raise ErrorServicioExterno("No fue posible conectar con el servicio externo.") from None
        except ValueError:
            raise RespuestaInvalida("El servicio no entregó un JSON válido.") from None
        if not isinstance(datos, dict):
            raise RespuestaInvalida("La respuesta del servicio tiene un formato inesperado.")
        return datos
