"""Interfaz de consola de EcoTech Solutions conectada a MySQL."""
from getpass import getpass

from DAO.conexion import Conexion
from DAO.cuenta_acceso_dao import CuentaAccesoDAO
from DAO.departamento_dao import DepartamentoDAO
from DAO.empleado_dao import EmpleadoDAO
from DAO.proyecto_dao import ProyectoDAO
from DAO.consulta_externa_dao import ConsultaExternaDAO
from SERVICIOS.autenticacion import Autenticacion
from SERVICIOS.gestion_personal import GestionPersonal
from SERVICIOS.gestion_proyectos import GestionProyectos
from SERVICIOS.servicio_reportes import ServicioReportes
from SERVICIOS.servicio_clima import ServicioClima
from SERVICIOS.servicio_tipo_de_cambio import ServicioTipoDeCambio
from SERVICIOS.cliente_api import ErrorServicioExterno


def numero(etiqueta):
    valor = int(input(etiqueta).strip())
    if valor <= 0:
        raise ValueError("El ID debe ser positivo.")
    return valor


def mostrar(filas):
    if isinstance(filas, list):
        for fila in filas:
            print(fila)
        if not filas:
            print("No hay registros.")
    else:
        print(filas if filas is not None else "No se encontró el registro.")


def elegir_proyecto(conexion, sesion):
    gestion = GestionProyectos(conexion)
    if sesion["rol"] == "empleado":
        proyectos = gestion.proyectos_de_empleado(sesion)
    else:
        proyectos = gestion.proyectos.listar()
    mostrar([{"id_proyecto": p["id_proyecto"], "nombre": p["nombre"]}
             for p in proyectos if p and p["activo"]])
    elegido = numero("ID del proyecto: ")
    proyecto = next((p for p in proyectos if p and p["activo"]
                     and p["id_proyecto"] == elegido), None)
    if proyecto is None:
        raise ValueError("El proyecto no está disponible para esta cuenta.")
    return proyecto


def menu_proyecto(conexion, sesion):
    proyecto = elegir_proyecto(conexion, sesion)
    while True:
        print(f"\nProyecto: {proyecto['nombre']}")
        print("1. Consultar clima")
        if sesion["rol"] == "empleado":
            print("2. Registrar horas")
        print("0. Volver")
        opcion = input("Opción: ").strip()
        if opcion == "0":
            return
        if opcion == "1":
            resultado = ServicioClima().consultar_clima(proyecto)
            identificador = ConsultaExternaDAO(conexion).guardar(
                "clima", resultado, proyecto["id_proyecto"]
            )
            print(resultado)
            print(f"Consulta guardada: {identificador}")
        elif opcion == "2" and sesion["rol"] == "empleado":
            identificador = GestionProyectos(conexion).registrar_horas(
                sesion, proyecto["id_proyecto"], input("Fecha (AAAA-MM-DD): "),
                input("Horas: "), input("Tarea: ")
            )
            print(f"Registro creado: {identificador}")
        else:
            print("Opción no válida.")


def convertir(conexion):
    resultado = ServicioTipoDeCambio().convertir(
        input("Monto: ").strip(), input("Moneda origen: ").strip().upper(),
        input("Moneda destino: ").strip().upper()
    )
    identificador = ConsultaExternaDAO(conexion).guardar("tipo_cambio", resultado)
    print(resultado)
    print(f"Consulta guardada: {identificador}")


def crear_primer_administrador():
    """Inicializa el sistema una sola vez, si no hay cuentas."""
    with Conexion() as conexion:
        conexion.crear_tablas()
        cantidad = conexion.execute("SELECT COUNT(*) FROM cuenta_acceso").fetchone()[0]
        if cantidad:
            print("Ya existen cuentas. Inicie sesión como administrador.")
            return
        print("\nConfiguración inicial de administrador")
        personal = GestionPersonal(conexion)
        sesion_inicial = {"rol": "administrador", "activo": True}
        departamento = personal.crear_departamento(
            sesion_inicial, input("Nombre del departamento inicial: ")
        )
        correo = input("Correo del administrador: ")
        empleado = personal.crear_empleado(
            sesion_inicial, input("RUT: "), input("Nombre: "),
            input("Apellido: "), correo, departamento
        )
        cuenta = Autenticacion(conexion).registrar(
            empleado, correo, getpass("Contraseña (mínimo 8 caracteres): "),
            "administrador"
        )
        print(f"Cuenta administradora creada: {cuenta}")


def menu_empleado(conexion, sesion, opcion):
    if opcion == "1":
        mostrar(GestionPersonal(conexion).mis_datos(sesion))
    elif opcion == "2":
        mostrar(GestionProyectos(conexion).proyectos_de_empleado(sesion))
    elif opcion == "3":
        menu_proyecto(conexion, sesion)
    else:
        print("Opción no válida.")


def menu_gerente(conexion, sesion, opcion):
    gestion = GestionProyectos(conexion)
    if opcion == "1":
        mostrar(EmpleadoDAO(conexion).listar())
    elif opcion == "2":
        mostrar(gestion.proyectos.listar())
    elif opcion == "3":
        identificador = gestion.asignar(
            sesion, numero("ID empleado: "), numero("ID proyecto: "),
            input("Fecha inicio (AAAA-MM-DD): ")
        )
        print(f"Asignación creada: {identificador}")
    elif opcion == "4":
        proyecto = elegir_proyecto(conexion, sesion)
        mostrar(ServicioReportes(conexion).horas_por_proyecto(
            sesion, proyecto["id_proyecto"]
        ))
    elif opcion == "5":
        menu_proyecto(conexion, sesion)
    elif opcion == "6":
        convertir(conexion)
    else:
        print("Opción no válida.")


def menu_administrador(conexion, sesion, opcion):
    personal = GestionPersonal(conexion)
    proyectos = GestionProyectos(conexion)
    if opcion == "1":
        mostrar(DepartamentoDAO(conexion).listar())
        identificador = personal.crear_departamento(
            sesion, input("Nombre del nuevo departamento: ")
        )
        print(f"Departamento creado: {identificador}")
    elif opcion == "2":
        mostrar(EmpleadoDAO(conexion).listar())
        identificador = personal.crear_empleado(
            sesion, input("RUT: "), input("Nombre: "), input("Apellido: "),
            input("Correo: "), numero("ID departamento: ")
        )
        print(f"Empleado creado: {identificador}")
    elif opcion == "3":
        mostrar(ProyectoDAO(conexion).listar())
        identificador = proyectos.crear_proyecto(
            sesion, input("Nombre: "), input("Ciudad: "), input("País (2 letras): ")
        )
        print(f"Proyecto creado: {identificador}")
    elif opcion == "4":
        id_empleado = numero("ID empleado: ")
        if not EmpleadoDAO(conexion).buscar_por_id(id_empleado):
            raise ValueError("El empleado no existe.")
        identificador = Autenticacion(conexion).registrar(
            id_empleado, input("Correo de acceso: "), getpass("Contraseña: "),
            input("Rol (empleado/gerente/administrador): ").strip().lower()
        )
        print(f"Cuenta creada: {identificador}")
    elif opcion == "5":
        menu_proyecto(conexion, sesion)
    elif opcion == "6":
        convertir(conexion)
    elif opcion == "7":
        proyecto = elegir_proyecto(conexion, sesion)
        mostrar(ServicioReportes(conexion).horas_por_proyecto(
            sesion, proyecto["id_proyecto"]
        ))
    else:
        print("Opción no válida.")


MENUS = {
    "empleado": ("Ver mis datos", "Ver mis proyectos", "Elegir proyecto"),
    "gerente": ("Ver empleados", "Ver proyectos", "Asignar empleado",
                "Reporte de horas", "Elegir proyecto", "Convertir moneda"),
    "administrador": ("Crear departamento", "Crear empleado", "Crear proyecto",
                      "Crear cuenta", "Elegir proyecto", "Convertir moneda",
                      "Reporte de horas"),
}


def menu_rol(conexion, sesion):
    rol = sesion["rol"]
    while True:
        print(f"\n--- Menú {rol.title()} ---")
        for numero_opcion, titulo in enumerate(MENUS[rol], 1):
            print(f"{numero_opcion}. {titulo}")
        print("0. Cerrar sesión")
        opcion = input("Opción: ").strip()
        if opcion == "0":
            return
        try:
            with conexion:
                {"empleado": menu_empleado, "gerente": menu_gerente,
                 "administrador": menu_administrador}[rol](conexion, sesion, opcion)
        except (ValueError, PermissionError, ErrorServicioExterno) as error:
            print(f"Operación no completada: {error}")
        except Exception as error:
            if error.__class__.__module__.startswith("mysql"):
                print("Error de base de datos. Operación revertida.")
            else:
                raise


def main():
    while True:
        try:
            print("\n=== EcoTech Solutions ===")
            print("1. Iniciar sesión")
            print("2. Configuración inicial (solo si no existen cuentas)")
            print("0. Salir")
            opcion = input("Opción: ").strip()
            if opcion == "0":
                return
            if opcion == "2":
                crear_primer_administrador()
                continue
            if opcion != "1":
                print("Opción no válida.")
                continue
            with Conexion() as conexion:
                sesion = Autenticacion(conexion).ingresar(
                    input("Correo: "), getpass("Contraseña: ")
                )
            if sesion is None:
                print("Credenciales incorrectas o cuenta inactiva.")
                continue
            menu_rol(Conexion(), sesion)
        except (EOFError, KeyboardInterrupt):
            print("\nHasta luego.")
            return
        except ValueError as error:
            print(f"Configuración o entrada inválida: {error}")
        except ModuleNotFoundError:
            print("Instale las dependencias con: python -m pip install -r requirements.txt")
            return
        except Exception as error:
            if error.__class__.__module__.startswith("mysql"):
                print("No se pudo conectar a MySQL.")
            else:
                raise


if __name__ == "__main__":
    main()
