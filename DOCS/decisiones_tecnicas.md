# Decisiones técnicas de EcoTech Solutions

Este documento registra el diseño previsto para implementar la segunda entrega del sistema de gestión de EcoTech Solutions. Se basa en la guía sumativa de U2 y U3, el modelo definitivo del informe de Vanessa Santander y el ejemplo de servicio técnico trabajado en clases.

El registro inicial se preparó con módulos vacíos. Las decisiones de dominio, persistencia y autenticación siguen siendo propuestas. La actualización de integración siguiente describe el avance real de los servicios externos y prevalece sobre los estados iniciales de DT-07 a DT-09 únicamente en ese alcance.

## Actualización de integración del 5 de diciembre de 2026

- Se implementaron [clima](../SERVICIOS/servicio_clima.py), [tipo de cambio](../SERVICIOS/servicio_tipo_de_cambio.py) y [transporte HTTP](../SERVICIOS/cliente_api.py), con requests y timeout de 10 segundos.
- Clima recibe la ciudad y el código de país del proyecto seleccionado; no solicita ubicación al consultar. Resuelve coordenadas con Open-Meteo o utiliza las guardadas. Una ubicación ambigua requiere corregir región o coordenadas del proyecto. Se verificó que Santiago se entrega como Santiago de Chile y se admite su nombre de comuna para lugares poblados.
- findic.cl proporciona dólar y euro en CLP por unidad. Se implementaron CLP/USD/EUR con Decimal, fecha de referencia y redondeo ROUND_HALF_UP a pesos para CLP y centavos para USD/EUR. Los cruces usan la última fecha común. Este redondeo permanece sujeto a confirmación de negocio.
- Ambos servicios devuelven datos sin SQL ni interacción de consola. La sesión, selección del proyecto y persistencia deben integrarse en los módulos del equipo; no están implementadas.
- Se ejecutaron 18 [pruebas automatizadas](../tests/test_servicios_api.py) satisfactorias, con respuestas simuladas. También se comprobaron consultas reales para clima de Santiago, CLP/USD y USD/EUR. Esto no acredita los criterios completos de autenticación ni persistencia.
- [README](../README.md) contiene contratos, ejemplos, limitaciones y enlaces a la documentación de los proveedores.

## 1. Alcance y criterios de trabajo

- Implementar el modelo orientado a objetos validado, su persistencia y operaciones CRUD.
- Integrar autenticación, consulta de clima, consulta de tipo de cambio y almacenamiento de los resultados relevantes.
- Mantener trazabilidad entre requisito, UML, código y prueba mediante la [matriz de trazabilidad](./matriz_trazabilidad.md).
- Documentar las sugerencias de IA y su evaluación en la [bitácora de IA](./bitacora_ia.md).
- Preparar la [defensa individual](./defensa_individual.md) con aportes y resultados verificables.

La escala de apreciación del AAI no fue suministrada. Antes de cerrar el alcance, el equipo deberá contrastar estos acuerdos con ese instrumento y las indicaciones de la profesora.

## 2. Registro de decisiones

### DT-01 Conservar el modelo definitivo de la unidad 1

**Estado:** propuesta, pendiente de consolidar en un UML único.

Se conservarán Empleado, Departamento, Proyecto, RegistroTiempo, AsignacionProyecto, CuentaAcceso y ServicioReportes. Las seis primeras representan información persistente; ServicioReportes coordina consultas y exportaciones, por lo que no requiere una tabla propia solo por existir como clase.

AsignacionProyecto representa la participación formal de un empleado. RegistroTiempo representa el trabajo realizado. No se deducirá una asignación exclusivamente a partir de la existencia de horas.

Antes de implementar se debe cerrar el inventario de atributos, porque el informe presenta versiones sucesivas. Se revisarán expresamente dirección, teléfono y fecha de contratación, además de las cardinalidades de gerente y cuenta de acceso. Los cambios de nombres a la convención de Python deberán registrarse sin alterar el significado de los métodos.

**Verificación prevista:** comparar cada clase, atributo, método y relación del UML final con su implementación y esquema de datos.

### DT-02 Separar presentación, dominio, persistencia y servicios

**Estado:** propuesta, con carpetas y archivos base existentes.

Se conservará la organización del ejemplo de clases:

| Componente | Responsabilidad |
|---|---|
| [Punto de entrada](../main.py) | Menús de consola, captura de entradas y presentación de resultados. |
| [DTO](../DTO/) | Entidades del modelo, referencias entre objetos y comportamientos propios. |
| [DAO](../DAO/) | SQL parametrizado, persistencia y reconstrucción de objetos. |
| [Servicios](../SERVICIOS/) | Coordinación de casos de uso que involucran varias entidades o servicios externos. |
| [Validaciones](../UTILS/validaciones.py) | Reglas de formato compartidas; las invariantes del dominio también se controlan en las entidades. |
| [Configuración](../config.py) | Lectura y comprobación de parámetros del entorno. |

La carpeta DTO conserva el nombre utilizado en clases. Las entidades que representen el UML deberán incluir comportamiento y encapsulamiento; no bastará con almacenar atributos públicos. Los servicios no reemplazarán los métodos del modelo sin justificar y reflejar la adaptación en el UML.

No se incorporará herencia de forma artificial. Se aplicará cuando exista una relación de especialización sustentada en el modelo.

**Verificación prevista:** comprobar que las entidades no contienen SQL y que los menús no concentran reglas de asignación, autenticación o conversión.

### DT-03 Persistencia relacional y elección del conector

**Estado:** MySQL propuesto; conector pendiente de confirmar.

Se propone MySQL para mantener continuidad con el ejemplo. La lectura utiliza PyMySQL, pero debe confirmarse cómo interpreta la profesora el requisito de “librería oficial”. PyMySQL es una biblioteca externa; no forma parte de la biblioteca estándar de Python. Se documentará la elección final y sus versiones en las dependencias del proyecto.

El [script de base de datos](../BASE/ecotech_base.sql) deberá definir claves primarias, claves foráneas, restricciones y datos ficticios para demostración. No deberá eliminar una base existente como parte del inicio normal de la aplicación.

Tablas previstas: departamentos, empleados, proyectos, asignaciones_proyecto, registros_tiempo, cuentas_acceso y tablas de historial para clima y tipo de cambio. Las relaciones del UML se representarán también mediante referencias entre objetos; una clave foránea no sustituye por sí sola esa representación.

**Verificación prevista:** instalación en una base de prueba, operaciones CRUD, reinicio de la aplicación y comprobación de persistencia e integridad referencial.

### DT-04 Consultas seguras y transacciones

**Estado:** propuesta.

Los DAO separarán el SQL de sus valores mediante parámetros del conector elegido. No se construirán consultas concatenando entradas del usuario. Las operaciones de escritura confirmarán los cambios al completarse y revertirán la transacción si fallan; se liberarán cursores y conexiones.

Las operaciones que deban ser atómicas compartirán una transacción. Por ejemplo, si se crea un empleado junto con su cuenta, un fallo no debe dejar un registro parcial sin que esa situación sea una decisión explícita.

El usuario de la aplicación tendrá permisos limitados sobre su base. Las credenciales de administración se reservarán para la preparación del entorno.

**Verificación prevista:** entradas con caracteres especiales, fallos de escritura y comprobación de que no se conservan cambios parciales.

### DT-05 Reglas de asignación, horas y eliminación

**Estado:** propuestas sujetas a validación del equipo y UML.

- Cada empleado pertenece a un departamento y puede participar en varios proyectos.
- Se impedirá duplicar una asignación activa del mismo empleado al mismo proyecto.
- Cada registro de tiempo identifica un empleado y un proyecto. Se propone exigir una asignación activa para registrar horas.
- Salarios, fechas y horas se validarán antes de guardar. El rango diario de horas y la posibilidad de salario cero deben definirse como reglas de negocio, no asumirse silenciosamente.
- Se demostrará eliminación física con registros de prueba sin dependencias. Se bloqueará la eliminación que destruiría historial relacionado; la baja lógica, si se incorpora, se documentará como comportamiento adicional.

**Verificación prevista:** duplicados, referencias inexistentes, horas fuera del rango acordado y eliminación de entidades con dependencias.

### DT-06 Autenticación y protección de secretos

**Estado:** propuesta; algoritmo y parámetros pendientes de selección.

CuentaAcceso mantendrá las credenciales separadas de Empleado. Aunque la guía utiliza el término “encriptadas”, se almacenará un hash de contraseña con sal mediante un mecanismo diseñado para contraseñas. No se almacenará la contraseña original ni se utilizará un hash rápido aislado como protección suficiente.

El servicio de autenticación coordinará la búsqueda de la cuenta y la comprobación de credenciales respetando las responsabilidades del UML. Se rechazará el acceso con usuario vacío, contraseña incorrecta o cuenta inactiva. Cada operación protegida comprobará la sesión; ocultar el menú no será el único control.

Las credenciales de base de datos y claves API se obtendrán del entorno. El [archivo de ejemplo](../.env.example) contendrá nombres de variables y valores ficticios. Debe decidirse si se usarán variables del sistema o un cargador de archivos de entorno: crear un archivo .env no hace que Python lo lea automáticamente.

Se documentará la creación de la primera cuenta sin incluir contraseñas reales en el repositorio. Si se incorporan roles, se acordará una matriz de permisos; autenticación y autorización se explicarán como controles distintos.

**Verificación prevista:** accesos válidos e inválidos, cuenta inactiva, cierre de sesión y bloqueo de operaciones sin sesión.

### DT-07 Integración de clima y tipo de cambio

**Estado:** propuesta; proveedores y contratos de respuesta pendientes.

Se emplearán servicios separados para clima y tipo de cambio, con una biblioteca HTTP acorde con la guía, que menciona requests. Los proveedores se seleccionarán revisando documentación, campos disponibles, autenticación, límites y condiciones de uso. No se considera validado ningún endpoint en este documento.

Clima deberá entregar temperatura, humedad y estado del tiempo asociados a la ubicación de un proyecto. La incorporación de ubicación al modelo será una extensión documentada de U3.

Tipo de cambio deberá identificar moneda de origen, moneda de destino, tasa y fecha del dato. Se propone una conversión de referencia para pagos internacionales, no un sistema completo de remuneraciones. La moneda del salario o monto de origen debe quedar explícita. Se definirán precisión y redondeo con Decimal y tipos decimales en la base de datos para los importes monetarios.

Si la tasa significa unidades de destino por una unidad de origen, el cálculo será monto_destino = monto_origen × tasa. Si el proveedor usa otra convención, se normalizará antes de calcular y se documentará la transformación.

**Verificación prevista:** respuestas conocidas, unidades, sentido de conversión, monedas iguales y resultados de redondeo acordados.

### DT-08 Validar respuestas y conservar evidencia de consultas

**Estado:** propuesta.

Se validarán entradas, estado HTTP, formato JSON, campos obligatorios, tipos, unidades y valores utilizables. Las consultas tendrán tiempo máximo de espera y conexión HTTPS con verificación de certificados habilitada.

Se guardarán únicamente datos relevantes, su fuente, fecha de consulta y fecha del dato cuando el proveedor la informe. Se propone utilizar la base local para el historial; no es necesario duplicar todo en CSV para cumplir persistencia. No se guardarán tokens ni respuestas completas con información innecesaria.

Si la API falla, las operaciones internas seguirán disponibles. Un dato histórico podrá mostrarse con su fecha y condición de histórico; no se presentará como actualizado ni se reemplazará una tasa faltante por cero. Si falla la persistencia, se informará que el resultado no quedó guardado.

**Verificación prevista:** timeout, error HTTP, JSON inválido, campos faltantes, datos históricos y fallo de almacenamiento.

### DT-09 Manejo de errores y mensajes

**Estado:** propuesta.

Se distinguirán errores de uso, fallas de base de datos, fallas externas y errores de escritura local. Se capturarán excepciones específicas en los puntos adecuados, con recuperación o retorno controlado al menú. No se silenciarán fallos ni se anunciará éxito sin comprobar el resultado.

Los mensajes al usuario no incluirán contraseñas, tokens, cadenas de conexión ni trazas internas. Si se agrega un registro técnico, también deberá excluir secretos. Una actualización sin cambios se distinguirá, cuando corresponda, de un identificador inexistente.

**Verificación prevista:** provocar fallas controladas y comprobar mensaje, continuidad y estado final de los datos.

### DT-10 Reportes y documentación de IA

**Estado:** propuesta.

Se conservará ServicioReportes para mantener coherencia con el modelo definitivo. El informe de U1 contempla PDF y Excel; su alcance se contrastará con la pauta y se planificará sin sustituir los requisitos de CRUD, seguridad y APIs. CSV no se presentará como equivalente a un libro Excel si se exige ese formato.

La IA se utilizará como apoyo para fragmentos delimitados. Cada incorporación tendrá una revisión de coherencia con UML, seguridad, manejo de errores e integración. La bitácora registrará solicitud, resultado, adopción/modificación/descarte, justificación, responsable y comprobación. No se inventarán iteraciones ni resultados de pruebas.

**Verificación prevista:** cotejar la bitácora con el código final y demostrar que cada integrante puede explicar su aporte.

## 3. Pendientes antes de iniciar la implementación

1. Consolidar el UML y el inventario definitivo de atributos y métodos.
2. Revisar la escala del AAI y cerrar el alcance de reportes y permisos.
3. Confirmar conector, dependencias y parámetros de seguridad de contraseñas.
4. Definir proveedores API, ubicación, monedas y reglas de cálculo.
5. Asignar responsables y registrar fechas de revisión.
6. Revisar los nombres existentes [departamento.dto.py](../DTO/departamento.dto.py) y [asginacion_proyecto_dao.py](../DAO/asginacion_proyecto_dao.py) antes de definir imports. Este documento no los renombra.

## 4. Historial de revisión

| Fecha | Responsable | Decisión revisada | Cambio y motivo | Evidencia |
|---|---|---|---|---|
| Pendiente | Por asignar | Registro inicial | Propuesta de planificación, sin implementación | Documentos de referencia de la evaluación |
