"""Tasas referenciales y conversión CLP/USD/EUR con indicadores de findic.cl."""

from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP, localcontext

from SERVICIOS.cliente_api import ClienteAPI, RespuestaInvalida


class ServicioTipoDeCambio:
    INDICADORES = {"USD": "dolar", "EUR": "euro"}
    MONEDAS = {"CLP", "USD", "EUR"}

    def __init__(self, cliente=None):
        self.cliente = cliente if cliente is not None else ClienteAPI()

    @classmethod
    def _moneda(cls, moneda):
        if not isinstance(moneda, str) or moneda.strip().upper() not in cls.MONEDAS:
            raise ValueError("Moneda no soportada. Utilice CLP, USD o EUR.")
        return moneda.strip().upper()

    def _serie(self, moneda):
        if moneda == "CLP":
            return {}
        indicador = self.INDICADORES[moneda]
        datos = self.cliente.obtener_json(f"https://findic.cl/api/{indicador}")
        serie = datos.get("serie")
        if datos.get("codigo") != indicador or datos.get("unidad_medida") != "Pesos" or not isinstance(serie, list) or not serie:
            raise RespuestaInvalida("findic.cl no entregó una serie válida en pesos chilenos.")
        valores = {}
        for item in serie:
            try:
                if not isinstance(item, dict) or isinstance(item.get("valor"), bool):
                    raise ValueError
                fecha = date.fromisoformat(item["fecha"])
                valor = Decimal(str(item["valor"]))
                if not valor.is_finite() or valor <= 0 or fecha > datetime.now(timezone.utc).date():
                    raise ValueError
                if fecha in valores and valores[fecha] != valor:
                    raise ValueError
                valores[fecha] = valor
            except (KeyError, TypeError, ValueError, InvalidOperation):
                raise RespuestaInvalida("findic.cl entregó una fecha o un valor de cambio inválido.") from None
        return valores

    def consultar_tasa(self, moneda_origen, moneda_destino):
        """Devuelve unidades de destino por una unidad de origen.

        Las conversiones cruzadas usan la fecha más reciente común a ambas series,
        evitando combinar cotizaciones de días distintos. CLP equivale a 1 CLP.
        """
        origen, destino = self._moneda(moneda_origen), self._moneda(moneda_destino)
        fecha = None
        valor_origen = valor_destino = Decimal("1")
        if origen != destino:
            serie_origen, serie_destino = self._serie(origen), self._serie(destino)
            fechas = (set(serie_origen) & set(serie_destino) if serie_origen and serie_destino
                      else set(serie_origen or serie_destino))
            if not fechas:
                raise RespuestaInvalida("No hay cotizaciones de ambas monedas para una misma fecha.")
            fecha = max(fechas)
            valor_origen = serie_origen.get(fecha, Decimal("1"))
            valor_destino = serie_destino.get(fecha, Decimal("1"))
        with localcontext() as contexto:
            contexto.prec = 34
            tasa = valor_origen / valor_destino
        return {
            "moneda_origen": origen, "moneda_destino": destino, "tasa": tasa,
            "clp_por_origen": valor_origen, "clp_por_destino": valor_destino,
            "fecha_dato": fecha.isoformat() if fecha else None,
            "fecha_consulta": datetime.now(timezone.utc).isoformat(),
            "fuente": "findic.cl" if origen != destino else "Identidad monetaria (sin consulta externa)",
        }

    def convertir(self, monto, moneda_origen, moneda_destino):
        """Convierte un monto no negativo. Pasar str o Decimal, no float.

        Devuelve Decimal; al persistir como JSON se debe serializar como texto.
        CLP se redondea a pesos enteros; USD/EUR a centavos con ROUND_HALF_UP.
        """
        try:
            if isinstance(monto, (float, bool)) or not isinstance(monto, (str, int, Decimal)):
                raise ValueError
            importe = Decimal(monto)
            if not importe.is_finite() or importe < 0 or importe > Decimal("1e18"):
                raise ValueError
        except (InvalidOperation, ValueError):
            raise ValueError("Ingrese un monto no negativo de hasta 10^18 como texto, entero o Decimal.") from None
        resultado = self.consultar_tasa(moneda_origen, moneda_destino)
        unidad = Decimal("1") if resultado["moneda_destino"] == "CLP" else Decimal("0.01")
        with localcontext() as contexto:
            contexto.prec = 60
            convertido = (importe * resultado["clp_por_origen"] / resultado["clp_por_destino"]).quantize(
                unidad, rounding=ROUND_HALF_UP)
        return {**resultado, "monto_origen": importe, "monto_destino": convertido}
