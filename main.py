"""Interfaz de consola provisional para recorrer los flujos por rol.

Las cuentas de demostración no sustituyen la autenticación ni la persistencia.
"""

from getpass import getpass

from SERVICIOS.cliente_api import ErrorServicioExterno
from SERVICIOS.servicio_clima import ServicioClima
from SERVICIOS.servicio_tipo_de_cambio import ServicioTipoDeCambio


# Solo para la demostración local. Sustituir por Autenticacion y CuentaAccesoDAO.
CUENTAS_DEMO = {
    "empleado": ("empleado@demo.local", "demo-empleado"),
    "gerente": ("gerente@demo.local", "demo-gerente"),
    "administrador": ("admin@demo.local", "demo-admin"),
}


def validar_ingreso(rol, correo, clave):
    """Valida los datos de la sesión simulada y devuelve True o False."""
    if rol not in CUENTAS_DEMO or not correo or not clave:
        return False
    correo_demo, clave_demo = CUENTAS_DEMO[rol]
    return correo.strip().lower() == correo_demo and clave == clave_demo


def ingresar(rol):
    print(f"\nIngreso de {rol.title()} (demostración)")
    print(f"Cuenta de prueba: {CUENTAS_DEMO[rol][0]} / {CUENTAS_DEMO[rol][1]}")
    correo = input("Correo: ").strip()
    clave = getpass("Contraseña: ")
    if not validar_ingreso(rol, correo, clave):
        print("Datos de ingreso incorrectos. No se abrió sesión.")
        return False
    print(f"Sesión de demostración iniciada como {rol}.")
    return True


def consultar_clima():
    print("\nClima de proyecto (ubicación temporal; no se guarda)")
    proyecto = {
        "ciudad": input("Ciudad: ").strip(),
        "pais_codigo": input("Código de país (ej. CL): ").strip().upper(),
    }
    region = input("Región (opcional): ").strip()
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
    print("\nConversión referencial; no se registra un pago")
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


def pendiente(nombre):
    print(f"{nombre}: flujo previsto; falta implementar servicio y persistencia.")


MENUS = {
    "empleado": {
        "1": ("Ver mis datos", lambda: pendiente("Mis datos")),
        "2": ("Ver mis proyectos", lambda: pendiente("Mis proyectos")),
        "3": ("Registrar horas", lambda: pendiente("Registro de horas")),
        "4": ("Consultar clima de un proyecto", consultar_clima),
    },
    "gerente": {
        "1": ("Ver equipo y proyectos", lambda: pendiente("Equipo y proyectos")),
        "2": ("Asignar empleados a proyectos", lambda: pendiente("Asignaciones")),
        "3": ("Revisar registros de tiempo", lambda: pendiente("Registros de tiempo")),
        "4": ("Consultar clima de un proyecto", consultar_clima),
        "5": ("Convertir moneda", convertir_moneda),
        "6": ("Generar reportes", lambda: pendiente("Reportes")),
    },
    "administrador": {
        "1": ("Gestionar empleados", lambda: pendiente("Empleados")),
        "2": ("Gestionar departamentos", lambda: pendiente("Departamentos")),
        "3": ("Gestionar proyectos", lambda: pendiente("Proyectos")),
        "4": ("Gestionar cuentas de acceso", lambda: pendiente("Cuentas de acceso")),
        "5": ("Consultar clima de un proyecto", consultar_clima),
        "6": ("Convertir moneda", convertir_moneda),
        "7": ("Generar reportes", lambda: pendiente("Reportes")),
    },
}


def menu_rol(rol):
    """Solo se llama después de validar el ingreso."""
    opciones = MENUS[rol]
    while True:
        print(f"\n--- Menú {rol.title()} ---")
        for numero, (titulo, _) in opciones.items():
            print(f"{numero}. {titulo}")
        print("0. Cerrar sesión")
        opcion = input("Opción: ").strip()
        if opcion == "0":
            print("Sesión cerrada.")
            return
        accion = opciones.get(opcion)
        if accion is None:
            print("Opción no válida.")
        else:
            accion[1]()


def main():
    roles = {"1": "empleado", "2": "gerente", "3": "administrador"}
    while True:
        try:
            print("\n=== EcoTech Solutions ===")
            print("1. Ingresar como Empleado")
            print("2. Ingresar como Gerente")
            print("3. Ingresar como Administrador")
            print("0. Salir")
            opcion = input("Opción: ").strip()
            if opcion == "0":
                print("Hasta luego.")
                return
            rol = roles.get(opcion)
            if rol is None:
                print("Opción no válida.")
            elif ingresar(rol):
                menu_rol(rol)
        except (EOFError, KeyboardInterrupt):
            print("\nHasta luego.")
            return


if __name__ == "__main__":
    main()
