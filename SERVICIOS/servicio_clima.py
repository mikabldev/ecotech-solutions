"""Clima actual del proyecto mediante geocodificación y pronóstico de Open-Meteo."""

from collections.abc import Mapping
from datetime import datetime, timedelta, timezone
import math
import re
import unicodedata
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from SERVICIOS.cliente_api import ClienteAPI, RespuestaInvalida


class UbicacionAmbigua(ValueError):
    """Para obtener la ubicación del proyecto es necesario detallar región o coordenadas."""


ESTADOS_WMO = {
    0: "Despejado", 1: "Mayormente despejado", 2: "Parcialmente nublado",
    3: "Cubierto", 45: "Niebla", 48: "Niebla con escarcha",
    51: "Llovizna ligera", 53: "Llovizna moderada", 55: "Llovizna intensa",
    56: "Llovizna helada ligera", 57: "Llovizna helada intensa",
    61: "Lluvia ligera", 63: "Lluvia moderada", 65: "Lluvia intensa",
    66: "Lluvia helada ligera", 67: "Lluvia helada intensa",
    71: "Nieve ligera", 73: "Nieve moderada", 75: "Nieve intensa",
    77: "Granos de nieve", 80: "Chubascos ligeros", 81: "Chubascos moderados",
    82: "Chubascos intensos", 85: "Chubascos de nieve ligeros",
    86: "Chubascos de nieve intensos", 95: "Tormenta",
    96: "Tormenta con granizo ligero", 99: "Tormenta con granizo intenso",
}


def _campo(proyecto, nombre):
    return proyecto.get(nombre) if isinstance(proyecto, Mapping) else getattr(proyecto, nombre, None)


def _normalizar(texto):
    return "".join(c for c in unicodedata.normalize("NFKD", texto.casefold())
                   if not unicodedata.combining(c)).strip()


def _numero(valor, minimo, maximo):
    return (not isinstance(valor, bool) and isinstance(valor, (int, float))
            and minimo <= valor <= maximo and math.isfinite(valor))


class ServicioClima:
    # Usamos dos servicios de open-meteo ya que la API del tiempo solo recibe coordenadas. El uso de ambos enlaces ayudan a aplicar los conceptos de usabilidad.
    GEOCODIFICACION = "https://geocoding-api.open-meteo.com/v1/search"
    PRONOSTICO = "https://api.open-meteo.com/v1/forecast"
    # Margen para retrasos del proveedor y pequeños desfases del reloj.
    ANTIGUEDAD_MAXIMA = timedelta(hours=2)
    ADELANTO_MAXIMO = timedelta(minutes=15)

    def __init__(self, cliente=None):
        self.cliente = cliente if cliente is not None else ClienteAPI()

    def consultar_clima(self, proyecto):
        """Recibe objeto o dict con ciudad, pais_codigo y, opcionalmente, región/coordenadas.

        No pide entradas ni detecta la ubicación del usuario. Devuelve datos preparados
        para presentación y persistencia; ValueError indica configuración inválida.
        """
        ciudad = _campo(proyecto, "ciudad")
        pais = _campo(proyecto, "pais_codigo")
        region = _campo(proyecto, "region")
        if not isinstance(ciudad, str) or not 2 <= len(ciudad.strip()) <= 100:
            raise ValueError("El proyecto debe tener una ciudad o comuna válida.")
        if not isinstance(pais, str) or len(pais.strip()) != 2 or not pais.strip().isascii() or not pais.strip().isalpha():
            raise ValueError("El proyecto debe tener un código de país de dos letras, por ejemplo CL.")
        if region is not None and (not isinstance(region, str) or not region.strip()):
            raise ValueError("La región del proyecto debe ser un texto no vacío.")
        ciudad, pais = ciudad.strip(), pais.strip().upper()
        latitud, longitud = _campo(proyecto, "latitud"), _campo(proyecto, "longitud")
        if latitud is None and longitud is None:
            latitud, longitud = self._resolver_ubicacion(ciudad, pais, region)
        elif not (_numero(latitud, -90, 90) and _numero(longitud, -180, 180)):
            raise ValueError("Las coordenadas guardadas en el proyecto son inválidas o incompletas.")

        datos = self.cliente.obtener_json(self.PRONOSTICO, {
            "latitude": latitud, "longitude": longitud,
            "current": "temperature_2m,relative_humidity_2m,weather_code",
            "temperature_unit": "celsius", "timezone": "auto", "forecast_days": 1,
        })
        actual, unidades = datos.get("current"), datos.get("current_units")

        if not isinstance(actual, dict) or not isinstance(unidades, dict):
            raise RespuestaInvalida("Open-Meteo no entregó las condiciones actuales.")
        
        temperatura = actual.get("temperature_2m")
        humedad = actual.get("relative_humidity_2m")
        codigo = actual.get("weather_code")
        
        if (not _numero(temperatura, -100, 100) or not _numero(humedad, 0, 100)
                or type(codigo) is not int or codigo not in ESTADOS_WMO
                or unidades.get("temperature_2m") != "°C"
                or unidades.get("relative_humidity_2m") != "%"):
            raise RespuestaInvalida("Open-Meteo entregó valores o unidades de clima inválidos.")
        fecha = actual.get("time")
        zona = datos.get("timezone")
        ahora = datetime.now(timezone.utc)
        try:
            if not isinstance(zona, str) or not zona:
                raise ValueError
            zona_validada = ZoneInfo(zona)
        except (ValueError, ZoneInfoNotFoundError):
            raise RespuestaInvalida("Open-Meteo entregó una zona horaria inválida.") from None
        try:
            # El contrato solicitado devuelve una hora local ISO, sin offset.
            if not isinstance(fecha, str) or not re.fullmatch(
                    r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}(?::[0-9]{2})?", fecha):
                raise ValueError
            local = datetime.fromisoformat(fecha)
            instantes = []
            for fold in (0, 1):
                instante = local.replace(tzinfo=zona_validada, fold=fold).astimezone(timezone.utc)
                # Descarta horas inexistentes durante el salto de horario de verano.
                if instante.astimezone(zona_validada).replace(tzinfo=None) == local:
                    instantes.append(instante)
            if not instantes:
                raise ValueError
        except (TypeError, ValueError, OverflowError):
            raise RespuestaInvalida("Open-Meteo entregó una fecha inválida.") from None
        if not any(-self.ADELANTO_MAXIMO <= ahora - instante <= self.ANTIGUEDAD_MAXIMA
                   for instante in instantes):
            raise RespuestaInvalida("Open-Meteo entregó condiciones desactualizadas o futuras.")
        return {
            "proyecto_id": _campo(proyecto, "id"), "ciudad": ciudad, "pais_codigo": pais,
            "latitud": latitud, "longitud": longitud,
            "temperatura": temperatura, "unidad_temperatura": "°C",
            "humedad": humedad, "unidad_humedad": "%",
            "codigo_clima": codigo, "estado": ESTADOS_WMO[codigo],
            "fecha_dato": fecha, "zona_horaria": zona,
            "fecha_consulta": ahora.isoformat(), "fuente": "Open-Meteo",
        }

    def _resolver_ubicacion(self, ciudad, pais, region):
        datos = self.cliente.obtener_json(self.GEOCODIFICACION, {
            "name": ciudad, "countryCode": pais, "count": 100, "language": "es",
        })
        resultados = datos.get("results", [])
        if not isinstance(resultados, list) or any(not isinstance(r, dict) for r in resultados):
            raise RespuestaInvalida("Open-Meteo entregó ubicaciones con formato inválido.")
        coincidencias = []
        for lugar in resultados:
            # El nombre localizado puede ser "Santiago de Chile" y la comuna
            # "Santiago". Solo se admite ese alias para lugares poblados, no aeropuertos.
            nombre = lugar.get("name")
            comuna = lugar.get("admin3")
            coincide_nombre = isinstance(nombre, str) and _normalizar(nombre) == _normalizar(ciudad)
            coincide_comuna = (str(lugar.get("feature_code", "")).startswith("PPL")
                               and isinstance(comuna, str) and _normalizar(comuna) == _normalizar(ciudad))
            if ((coincide_nombre or coincide_comuna)
                    and lugar.get("country_code") == pais
                    and (region is None or _normalizar(str(lugar.get("admin1", ""))) == _normalizar(region))):
                coincidencias.append(lugar)
        if not coincidencias:
            raise ValueError("No se encontró la ciudad del proyecto. Revise su ubicación guardada.")
        if len(coincidencias) != 1:
            raise UbicacionAmbigua("La ciudad del proyecto es ambigua. Guarde su región o coordenadas al editarlo.")
        lugar = coincidencias[0]
        latitud, longitud = lugar.get("latitude"), lugar.get("longitude")
        if not (_numero(latitud, -90, 90) and _numero(longitud, -180, 180)):
            raise RespuestaInvalida("Open-Meteo entregó coordenadas inválidas.")
        return latitud, longitud
