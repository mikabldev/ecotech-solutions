"""Pruebas reproducibles de contratos y fallas, sin conexiones externas."""

import unittest
from decimal import Decimal
from unittest.mock import Mock, patch

import requests

from SERVICIOS.cliente_api import ClienteAPI, ErrorServicioExterno, RespuestaInvalida
from SERVICIOS.servicio_clima import ServicioClima, UbicacionAmbigua
from SERVICIOS.servicio_tipo_de_cambio import ServicioTipoDeCambio


def clima():
    return {
        "current": {"temperature_2m": 22.5, "relative_humidity_2m": 60,
                    "weather_code": 2, "time": "2026-12-05T13:00"},
        "current_units": {"temperature_2m": "°C", "relative_humidity_2m": "%"},
        "timezone": "America/Santiago",
    }


def ubicaciones():
    return {"results": [{"name": "Santiago", "country_code": "CL",
                         "latitude": -33.45, "longitude": -70.67,
                         "admin1": "Región Metropolitana"}]}


def serie(codigo, filas):
    return {"codigo": codigo, "unidad_medida": "Pesos",
            "serie": [{"fecha": fecha, "valor": valor} for fecha, valor in filas]}


class PruebasClima(unittest.TestCase):
    def setUp(self):
        self.cliente = Mock()
        self.servicio = ServicioClima(self.cliente)
        self.proyecto = {"id": 7, "ciudad": "Santiago", "pais_codigo": "CL"}

    def test_consulta_desde_ciudad_guardada(self):
        self.cliente.obtener_json.side_effect = [ubicaciones(), clima()]
        resultado = self.servicio.consultar_clima(self.proyecto)
        self.assertEqual(resultado["proyecto_id"], 7)
        self.assertEqual(resultado["temperatura"], 22.5)
        self.assertEqual(resultado["estado"], "Parcialmente nublado")
        self.assertEqual(self.cliente.obtener_json.call_count, 2)

    def test_objeto_con_coordenadas_no_geocodifica(self):
        proyecto = type("Proyecto", (), {**self.proyecto, "latitud": -33.45, "longitud": -70.67})()
        self.cliente.obtener_json.return_value = clima()
        self.servicio.consultar_clima(proyecto)
        self.cliente.obtener_json.assert_called_once()
        self.assertEqual(self.cliente.obtener_json.call_args.args[0], ServicioClima.PRONOSTICO)

    def test_ciudad_ambigua_no_elige_primera(self):
        datos = ubicaciones()
        datos["results"].append({**datos["results"][0], "admin1": "Otra región"})
        self.cliente.obtener_json.return_value = datos
        with self.assertRaises(UbicacionAmbigua):
            self.servicio.consultar_clima(self.proyecto)

    def test_region_desambigua(self):
        datos = ubicaciones()
        datos["results"].append({**datos["results"][0], "admin1": "Otra región"})
        self.cliente.obtener_json.side_effect = [datos, clima()]
        self.servicio.consultar_clima({**self.proyecto, "region": "Region Metropolitana"})

    def test_nombre_localizado_de_santiago_y_aeropuertos(self):
        datos = ubicaciones()
        datos["results"][0].update(name="Santiago de Chile", admin3="Santiago", feature_code="PPLC")
        datos["results"].append({"name": "Aeropuerto de Santiago", "admin3": "Santiago",
                                  "country_code": "CL", "feature_code": "AIRP"})
        self.cliente.obtener_json.side_effect = [datos, clima()]
        resultado = self.servicio.consultar_clima(self.proyecto)
        self.assertEqual(resultado["latitud"], -33.45)

    def test_ubicacion_inexistente(self):
        self.cliente.obtener_json.return_value = {}
        with self.assertRaises(ValueError):
            self.servicio.consultar_clima(self.proyecto)

    def test_configuracion_invalida_no_consulta(self):
        for cambios in ({"ciudad": ""}, {"pais_codigo": "Chile"},
                        {"latitud": -33}, {"latitud": float("nan"), "longitud": 0}):
            with self.subTest(cambios=cambios), self.assertRaises(ValueError):
                self.servicio.consultar_clima({**self.proyecto, **cambios})
        self.cliente.obtener_json.assert_not_called()

    def test_respuesta_clima_invalida(self):
        for campo, valor in (("temperature_2m", None), ("relative_humidity_2m", 101),
                             ("weather_code", True), ("time", "ayer")):
            datos = clima()
            datos["current"][campo] = valor
            self.cliente.obtener_json.side_effect = [ubicaciones(), datos]
            with self.subTest(campo=campo), self.assertRaises(RespuestaInvalida):
                self.servicio.consultar_clima(self.proyecto)


class PruebasCambio(unittest.TestCase):
    def setUp(self):
        self.cliente = Mock()
        self.servicio = ServicioTipoDeCambio(self.cliente)

    def test_clp_a_usd_divide_y_redondea(self):
        self.cliente.obtener_json.return_value = serie("dolar", [("2026-12-04", 900)])
        resultado = self.servicio.convertir("950000", "CLP", "USD")
        self.assertEqual(resultado["monto_destino"], Decimal("1055.56"))
        self.assertEqual(resultado["fecha_dato"], "2026-12-04")

    def test_usd_a_clp_multiplica(self):
        self.cliente.obtener_json.return_value = serie("dolar", [("2026-12-04", 900)])
        self.assertEqual(self.servicio.convertir("10.5", "USD", "CLP")["monto_destino"], Decimal("9450"))

    def test_cruce_usa_fecha_comun_no_orden_de_serie(self):
        self.cliente.obtener_json.side_effect = [
            serie("dolar", [("2026-12-03", 900), ("2026-12-04", 950)]),
            serie("euro", [("2026-12-03", 1000)]),
        ]
        resultado = self.servicio.convertir("100", "USD", "EUR")
        self.assertEqual(resultado["monto_destino"], Decimal("90.00"))
        self.assertEqual(resultado["fecha_dato"], "2026-12-03")

    def test_cruce_sin_fecha_comun(self):
        self.cliente.obtener_json.side_effect = [serie("dolar", [("2026-12-04", 900)]),
                                                 serie("euro", [("2026-12-03", 1000)])]
        with self.assertRaises(RespuestaInvalida):
            self.servicio.consultar_tasa("USD", "EUR")

    def test_misma_moneda_no_consulta(self):
        resultado = self.servicio.convertir("10.125", "EUR", "EUR")
        self.assertEqual(resultado["monto_destino"], Decimal("10.13"))
        self.assertIsNone(resultado["fecha_dato"])
        self.cliente.obtener_json.assert_not_called()

    def test_montos_invalidos(self):
        for monto in (True, -1, 0.1, "NaN", "Infinity", "hola", "1e19"):
            with self.subTest(monto=monto), self.assertRaises(ValueError):
                self.servicio.convertir(monto, "CLP", "USD")
        self.cliente.obtener_json.assert_not_called()

    def test_moneda_no_soportada(self):
        with self.assertRaises(ValueError):
            self.servicio.convertir("10", "CLP", "GBP")
        self.cliente.obtener_json.assert_not_called()

    def test_serie_invalida(self):
        for datos in (serie("dolar", []), serie("euro", [("2026-12-04", 900)]),
                      serie("dolar", [("ayer", 900)]), serie("dolar", [("2026-12-04", 0)]),
                      serie("dolar", [("2026-12-04", "NaN")])):
            self.cliente.obtener_json.return_value = datos
            with self.subTest(datos=datos), self.assertRaises(RespuestaInvalida):
                self.servicio.consultar_tasa("CLP", "USD")


class PruebasHTTP(unittest.TestCase):
    @patch("SERVICIOS.cliente_api.requests.get")
    def test_timeout_y_conexion_no_filtran_detalles(self, get):
        for error in (requests.exceptions.Timeout("secreto"), requests.exceptions.ConnectionError("secreto")):
            get.side_effect = error
            with self.assertRaises(ErrorServicioExterno) as capturada:
                ClienteAPI().obtener_json("https://example.com")
            self.assertNotIn("secreto", str(capturada.exception))

    @patch("SERVICIOS.cliente_api.requests.get")
    def test_http_y_json_invalidos(self, get):
        respuesta = get.return_value.__enter__.return_value
        for estado in (401, 403, 404, 429, 500):
            respuesta.raise_for_status.side_effect = requests.exceptions.HTTPError(str(estado))
            with self.subTest(estado=estado), self.assertRaises(ErrorServicioExterno):
                ClienteAPI().obtener_json("https://example.com")
        respuesta.raise_for_status.side_effect = None
        respuesta.json.side_effect = ValueError("contenido interno")
        with self.assertRaises(RespuestaInvalida):
            ClienteAPI().obtener_json("https://example.com")
        respuesta.json.side_effect = None
        respuesta.json.return_value = []
        with self.assertRaises(RespuestaInvalida):
            ClienteAPI().obtener_json("https://example.com")


if __name__ == "__main__":
    unittest.main()
