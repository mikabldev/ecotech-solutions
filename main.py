"""Punto de entrada de EcoTech Solutions.

La persistencia y autenticación se integrarán cuando sus módulos estén listos.
"""

from SERVICIOS.cliente_api import ErrorServicioExterno
from SERVICIOS.servicio_clima import ServicioClima
from SERVICIOS.servicio_tipo_de_cambio import ServicioTipoDeCambio


def consultar_clima():
    print("\nConsulta de clima (ubicación temporal; aún no hay proyectos guardados)")
    ciudad = input("Ciudad del proyecto: ").strip()
    pais_codigo = input("Código de país (ej. CL): ").strip().upper()
    region = input("Región (opcional): ").strip()
    proyecto = {"ciudad": ciudad, "pais_codigo": pais_codigo}
    if region:
        proyecto["region"] = region
    try:
        clima = ServicioClima().consultar_clima(proyecto)
    except (ValueError, ErrorServicioExterno) as error:
        print(f"No se pudo consultar el clima: {error}")
        return
    print(f"{clima['ciudad']}: {clima['temperatura']} {clima['unidad_temperatura']}, "
          f"humedad {clima['humedad']} {clima['unidad_humedad']}, {clima['estado']}")
    print(f"Dato: {clima['fecha_dato']} ({clima['zona_horaria']}). Fuente: {clima['fuente']}")


def convertir_moneda():
    print("\nConversión referencial (sin registro de pagos)")
    monto = input("Monto: ").strip()
    origen = input("Moneda de origen (CLP, USD, EUR): ").strip().upper()
    destino = input("Moneda de destino (CLP, USD, EUR): ").strip().upper()
    try:
        resultado = ServicioTipoDeCambio().convertir(monto, origen, destino)
    except (ValueError, ErrorServicioExterno) as error:
        print(f"No se pudo convertir: {error}")
        return
    print(f"{resultado['monto_destino']} {resultado['moneda_destino']}")
    print(f"Fecha de referencia: {resultado['fecha_dato'] or 'no aplica'}. "
          f"Fuente: {resultado['fuente']}")


def main():
    while True:
        print("\n=== EcoTech Solutions ===")
        print("1. Consultar clima de una ubicación de proyecto")
        print("2. Convertir moneda")
        print("0. Salir")
        try:
            opcion = input("Opción: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nHasta luego.")
            return
        if opcion == "1":
            consultar_clima()
        elif opcion == "2":
            convertir_moneda()
        elif opcion == "0":
            print("Hasta luego.")
            return
        else:
            print("Opción no válida.")


if __name__ == "__main__":
    main()
