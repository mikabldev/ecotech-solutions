from DAO.empleado_dao import EmpleadoDAO


def menu_empleado(conexion):
    dao = EmpleadoDAO(conexion)

    while True:
        print("\n--- MENÚ EMPLEADO ---")
        print("1. Ver mis datos")
        print("2. Actualizar mi correo y teléfono")
        print("3. Salir")
        opcion = input("Opción: ").strip()

        if opcion == "1":
            rut = input("Ingresa tu RUT: ").strip()
            if not rut:
                print("El RUT no puede estar vacío.")
                continue
            empleado = dao.buscar_por_rut(rut)
            print(empleado if empleado else "No se encontró ese RUT.")

        elif opcion == "2":
            rut = input("Ingresa tu RUT: ").strip()
            empleado = dao.buscar_por_rut(rut)
            if not empleado:
                print("No se encontró ese RUT.")
                continue
            try:
                empleado.correo = input("Nuevo correo: ")
                empleado.telefono = input("Nuevo teléfono: ").strip() or None
            except ValueError as error:
                print(f"Dato inválido: {error}")
                continue
            if dao.actualizar(empleado):
                print("Datos actualizados.")

        elif opcion == "3":
            break
        else:
            print("Opción no válida.")