# Matriz de trazabilidad de EcoTech Solutions

Esta matriz conecta los criterios de la guía sumativa U2 y U3 con el diseño, los componentes previstos y las pruebas necesarias. Se complementa con las [decisiones técnicas](./decisiones_tecnicas.md) y la [defensa individual](./defensa_individual.md).

El registro inicial se preparó con archivos base vacíos. Al 5 de diciembre de 2026 están implementados los servicios externos; dominio, autenticación y persistencia siguen pendientes. La existencia de una ruta no acredita implementación ni cumplimiento del criterio.

## Avance de los servicios externos

Se ejecutaron 18 [pruebas automatizadas](../tests/test_servicios_api.py) con resultado satisfactorio. Cubren contratos de clima, ambigüedad de ubicación, montos, monedas, fechas comunes, timeout, conexión, HTTP y JSON inválido. Se hicieron además consultas reales con los siguientes resultados observados:

| Escenario | Resultado observado el 5 de diciembre de 2026 | Alcance |
|---|---|---|
| Clima de Santiago, CL | 23,5 °C, humedad 51 %, cubierto; dato 13:45 America/Santiago. | Servicio real verificado; no guardado en base. |
| 950000 CLP a USD | 925,84 USD; dólar 1026,1 CLP, fecha 2026-12-04. | Conversión real verificada; pago e historial pendientes. |
| 100 USD a EUR | 92,47 EUR; ambas cotizaciones del 2026-12-04. | Cruce real verificado, sin mezclar fechas. |

Son evidencias puntuales, no cotizaciones vigentes para consultas futuras. P12 y P13 tienen evidencia de servicio; P14, P15–P18 y P22 siguen pendientes de integración. P19–P21 cuentan con cobertura simulada del servicio HTTP, sin demostración de retorno a un menú todavía. Por ello no se marca ningún criterio completo como verificado. El equipo debe revisar y registrar su adopción del código en la bitácora de IA.

## 1. Convenciones de seguimiento

- **Pendiente:** no existe implementación comprobable.
- **En desarrollo:** existe implementación parcial; falta integración o comprobación.
- **Implementado:** el comportamiento está disponible, pero aún falta cerrar la evidencia.
- **Verificado:** se ejecutó la prueba, se obtuvo el resultado esperado y se registró evidencia.
- **Bloqueado:** existe una dependencia concreta registrada con responsable de resolución.

Cada evidencia final debe identificar fecha, responsable, versión o commit, datos de prueba, resultado esperado y resultado observado. No marcar como verificado un criterio completo a partir de una sola prueba si incluye varios comportamientos.

## 2. Criterios de la unidad 2

| Criterio | Requisito y diseño previsto | Componentes previstos | Verificación y evidencia | Estado |
|---|---|---|---|---|
| 2.1.1 | Traducir el UML validado a clases, atributos, constructores, métodos y relaciones. DT-01 y DT-02. | [DTO](../DTO/), [servicio de reportes](../SERVICIOS/servicio_reportes.py) y UML definitivo pendiente. | P01: cotejo UML–código, incluidas asociaciones y adaptaciones justificadas. | Pendiente |
| 2.1.2 | Aplicar encapsulamiento, responsabilidades coherentes y reutilización. Herencia o abstracción cuando el modelo lo requiera. DT-02 y DT-05. | [DTO](../DTO/), [gestión de personal](../SERVICIOS/gestion_personal.py) y [gestión de proyectos](../SERVICIOS/gestion_proyectos.py). | P02: modificaciones controladas y reglas de asignación y horas; explicación de decisiones POO. | Pendiente |
| 2.1.3 | Conectar la solución con el gestor seleccionado y ejecutar CRUD persistente. DT-03 y DT-04. | [Conexión](../DAO/conexion.py), [DAO](../DAO/), [configuración](../config.py) y [SQL](../BASE/ecotech_base.sql). | P03–P06: registro, lectura, modificación, eliminación e integridad; P07: permanencia tras reiniciar. Documentar gestor y conector. | Pendiente |
| 2.1.4 | Validar entradas y controlar errores de base de datos y ejecución. DT-04, DT-05 y DT-09. | [Validaciones](../UTILS/validaciones.py), [DAO](../DAO/), [servicios](../SERVICIOS/) y [menús](../main.py). | P08–P10: entradas inválidas, caída de base y reversión; mensajes y continuidad comprobados. | Pendiente |
| 2.1.5 | Analizar código sugerido por IA y justificar adopción, modificación o descarte. DT-10. | [Bitácora de IA](./bitacora_ia.md) y fragmentos concretos por identificar. | P11: solicitud, análisis, decisión y prueba vinculados al cambio real. | Pendiente |

## 3. Criterios de la unidad 3

| Criterio | Requisito y diseño previsto | Componentes previstos | Verificación y evidencia | Estado |
|---|---|---|---|---|
| 3.1.1 | Consultar APIs, procesar JSON y seleccionar datos útiles de clima y tipo de cambio. DT-07 y DT-08. | [Clima](../SERVICIOS/servicio_clima.py), [tipo de cambio](../SERVICIOS/servicio_tipo_de_cambio.py) y [persistencia externa](../DAO/consulta_externa_dao.py). | P12–P14: consulta real, campos utilizables, unidades, monedas, cálculo e historial. Proveedores pendientes. | Pendiente |
| 3.1.2 | Autenticar usuarios, validar credenciales y consultas, y proteger secretos. DT-06 y DT-08. | [Cuenta de acceso](../DTO/cuenta_acceso_dto.py), [DAO de cuenta](../DAO/cuenta_acceso_dao.py), [autenticación](../SERVICIOS/autenticacion.py), [validaciones](../UTILS/validaciones.py) y [configuración](../config.py). | P15–P18: acceso válido e inválido, restricciones sin sesión, hash y secretos; validación previa a consultar API. | Pendiente |
| 3.1.3 | Controlar errores de conexión, HTTP y respuestas inválidas sin exponer información sensible. DT-08 y DT-09. | [Clima](../SERVICIOS/servicio_clima.py), [tipo de cambio](../SERVICIOS/servicio_tipo_de_cambio.py), [DAO externo](../DAO/consulta_externa_dao.py) y [menús](../main.py). | P19–P22: timeout, HTTP de error, JSON inválido, campos faltantes y fallo al guardar; retorno controlado. | Pendiente |
| 3.1.4 | Revisar riesgos del código asistido por IA y justificar ajustes de seguridad. DT-06, DT-08 y DT-10. | [Bitácora de IA](./bitacora_ia.md) y módulos revisados por identificar. | P23: riesgo concreto, cambio aplicado y prueba del control de seguridad. | Pendiente |

## 4. Correspondencia del modelo de Vanessa

La lista de atributos y métodos debe cerrarse a partir de la versión definitiva del UML. Esta tabla identifica responsabilidades y rutas existentes; no reemplaza el inventario detallado del modelo.

| Elemento | Responsabilidad y relación por conservar | Ubicación prevista | Pendiente de diseño |
|---|---|---|---|
| Empleado | Datos del trabajador y pertenencia a un departamento. | [Entidad](../DTO/empleado_dto.py) y [DAO](../DAO/empleado_dao.py). | Atributos definitivos, invariantes y referencias entre objetos. |
| Departamento | Agrupar empleados; relación de gerente según UML final. | [Entidad existente](../DTO/departamento.dto.py) y [DAO](../DAO/departamento_dao.py). | Revisar nombre del archivo y cardinalidad de gerente. |
| Proyecto | Datos del proyecto y participación de empleados mediante asignaciones. | [Entidad](../DTO/proyecto_dto.py) y [DAO](../DAO/proyecto_dao.py). | Ubicación y datos de moneda necesarios para U3. |
| AsignacionProyecto | Participación formal independiente de las horas registradas. | [Entidad](../DTO/asignacion_proyecto_dto.py) y [DAO existente](../DAO/asginacion_proyecto_dao.py). | Revisar nombre del DAO y política de duplicados e historial. |
| RegistroTiempo | Fecha, horas y tarea de un empleado en un proyecto. | [Entidad](../DTO/registro_tiempo_dto.py) y [DAO](../DAO/registro_tiempo_dao.py). | Rango permitido y requisito de asignación activa. |
| CuentaAcceso | Usuario, hash, estado y relación con empleado. | [Entidad](../DTO/cuenta_acceso_dto.py), [DAO](../DAO/cuenta_acceso_dao.py) y [servicio](../SERVICIOS/autenticacion.py). | Algoritmo, creación de primera cuenta y permisos. |
| ServicioReportes | Generación y exportación de información. | [Servicio](../SERVICIOS/servicio_reportes.py). | Alcance PDF/Excel del modelo U1 a contrastar con pauta. |

## 5. Catálogo de pruebas previstas

Todas las pruebas están pendientes de ejecución. Los resultados esperados son criterios de aceptación propuestos, que deben ajustarse cuando se cierren las reglas de negocio.

| ID | Escenario | Resultado esperado |
|---|---|---|
| P01 | Comparar UML definitivo con entidades y servicios. | Clases, atributos, métodos y relaciones identificables; diferencias justificadas. |
| P02 | Modificar salario, crear asignación y registrar horas. | Métodos controlados; rechazo de valores y relaciones inválidos según reglas acordadas. |
| P03 | Crear entidades con sus referencias válidas. | Identificadores generados y datos almacenados correctamente. |
| P04 | Listar y buscar identificadores existentes e inexistentes. | Objetos reconstruidos y ausencia informada sin error inesperado. |
| P05 | Actualizar un registro y repetir sus mismos valores. | Cambio persistido; ausencia de cambios distinguible de inexistencia. |
| P06 | Eliminar registro sin dependencias e intentar eliminar uno relacionado. | DELETE demostrado y protección del historial relacionado. |
| P07 | Cerrar y volver a abrir la aplicación. | Datos previamente confirmados disponibles. |
| P08 | Ingresar vacíos, formatos inválidos y caracteres especiales. | Rechazo de valores inválidos y tratamiento seguro de datos válidos mediante parámetros SQL. |
| P09 | Ejecutar una operación con base de datos no disponible. | Mensaje sin secretos y continuidad o salida controlada, sin anunciar éxito. |
| P10 | Provocar fallo intermedio en una operación de varios cambios. | Reversión completa y recursos liberados. |
| P11 | Revisar un fragmento real sugerido por IA para U2. | Decisión técnica registrada y comprobación asociada. |
| P12 | Consultar clima de una ubicación válida mediante API real. | Temperatura, humedad y estado con unidades, fuente y fechas disponibles. |
| P13 | Convertir un monto con una tasa conocida y consultar una tasa real. | Fórmula, sentido de tasa y redondeo correctos; monedas y fecha explícitas. |
| P14 | Guardar y recuperar consultas externas. | Historial persistente con campos relevantes; datos históricos identificados. |
| P15 | Ingresar con cuenta activa y credenciales válidas. | Sesión autenticada y acceso permitido. |
| P16 | Probar vacíos, clave incorrecta y cuenta inactiva. | Acceso denegado sin filtrar datos sensibles. |
| P17 | Invocar funcionalidad protegida sin sesión y después de cerrarla. | Operación bloqueada en ambos casos. |
| P18 | Inspeccionar almacenamiento de claves, configuración y entradas API. | Hash para contraseñas con sal; sin secretos reales en código; entradas inválidas rechazadas antes de consultar. |
| P19 | Simular timeout y error de conexión de API. | Tiempo de espera limitado y recuperación controlada. |
| P20 | Simular HTTP 401/403, 404, 429 y 500. | Respuestas manejadas sin continuar con datos inválidos ni exponer credenciales. |
| P21 | Simular JSON inválido, campos faltantes y tipos inesperados. | Respuesta rechazada sin caída de la aplicación. |
| P22 | Fallar al guardar una consulta externa exitosa. | Se informa que no quedó persistida; no se registra éxito falso. |
| P23 | Revisar y corregir un riesgo de seguridad de una sugerencia real de IA. | Evidencia del riesgo, decisión, ajuste y prueba del control. |

Las simulaciones se identificarán como tales. Se mantendrá al menos una evidencia de integración real por servicio, separada de los casos reproducibles de falla.

## 6. Requisitos transversales y cierre

| Elemento | Evidencia prevista | Estado |
|---|---|---|
| Participación grupal y liderazgo rotativo | Registro de responsables, revisiones y períodos de coordinación. | Pendiente |
| Defensa individual | [Guion personal](./defensa_individual.md) completado con aportes y demostraciones reales. | Pendiente |
| Instalación reproducible | [README](../README.md), [dependencias](../requirements.txt), [entorno de ejemplo](../.env.example) y [SQL](../BASE/ecotech_base.sql) completos. | Pendiente |
| Reportes del modelo U1 | Alcance confirmado con pauta y evidencia de los formatos exigidos. | Pendiente |
| Entrega comprimida | Código y recursos necesarios, sin secretos reales ni entorno virtual; apertura y ejecución verificadas. | Pendiente |
| Revisión de pauta AAI | Comparación final con la escala de apreciación no suministrada. | Pendiente |

## 7. Registro de ejecución

Duplicar la fila por cada ejecución y conservar también los fallos relevantes.

| Prueba | Fecha | Responsable | Versión o commit | Datos y procedimiento | Resultado observado | Evidencia | Estado |
|---|---|---|---|---|---|---|---|
| Por ejecutar | Pendiente | Por asignar | Pendiente | Pendiente | Sin ejecución | Pendiente | Pendiente |
