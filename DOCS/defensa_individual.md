# Preparación de la defensa individual

Esta pauta ayuda a explicar el aporte personal al sistema EcoTech Solutions y las decisiones de implementación de U2 y U3. La guía asigna el 50% de esta evaluación a la defensa individual. Cada integrante debe comprender el recorrido completo y respaldar su aporte con evidencia propia.

Actualmente están implementados los servicios de clima y tipo de cambio, con pruebas de contratos y consultas reales; los demás módulos siguen pendientes. Este documento contiene preguntas, argumentos de diseño y espacios por completar; no atribuye aportes personales al equipo. Las respuestas finales deben describir exclusivamente lo implementado, revisado y comprobado por cada integrante.

## 1. Identificación y aporte verificable

| Campo | Completar por cada integrante |
|---|---|
| Nombre | Pendiente |
| Responsabilidad principal | Pendiente |
| Período como líder de proyecto | Pendiente |
| Funcionalidades desarrolladas | Pendiente |
| Archivos, clases y métodos intervenidos | Pendiente |
| Revisiones realizadas a otros módulos | Pendiente |
| Pruebas ejecutadas y resultados | Pendiente |
| Commits u otra evidencia de autoría | Pendiente |
| Apoyo de IA utilizado | Pendiente |

Una responsabilidad asignada no acredita un aporte realizado. Registrar cambios concretos y comprobaciones, diferenciando desarrollo propio, revisión y colaboración.

## 2. Guion de exposición

La duración debe ajustarse a las indicaciones de la profesora. Se propone este orden:

1. **Problema:** qué necesidad de gestión resuelve el sistema y qué parte abordé.
2. **Modelo:** qué clases y relaciones del UML corresponden a mi aporte.
3. **Implementación:** cómo se conectan entidad, servicio, DAO y base de datos.
4. **Seguridad y errores:** qué validé, qué fallas anticipé y qué ocurre cuando aparecen.
5. **Pruebas:** qué caso ejecuté, qué esperaba y qué resultado obtuve.
6. **IA:** qué sugerencia revisé y por qué la adopté, modifiqué o descarté.

Plantilla para completar después del desarrollo:

> Mi aporte fue [funcionalidad]. Corresponde al requisito [criterio] y a [elemento del UML]. Implementé [clase/método] en [archivo]. La regla principal es [regla]. Comprobé su funcionamiento mediante [prueba y evidencia]. Al presentarse [falla], el sistema [comportamiento observado]. Utilicé IA para [solicitud] y decidí [decisión] porque [fundamento comprobado].

## 3. Preguntas de la unidad 2

| Criterio | Preguntas para preparar | Evidencia que debo mostrar |
|---|---|---|
| 2.1.1 UML y código | ¿Dónde están las clases, atributos y constructores del modelo? ¿Cómo representé sus asociaciones? ¿Qué adaptación hice y por qué? | UML definitivo y ubicación exacta de clases, métodos y referencias. |
| 2.1.2 POO | ¿Cómo controlo las modificaciones del salario o de las horas? ¿Por qué separé asignación y registro de tiempo? ¿Se justifica herencia en este modelo? | Métodos de dominio, validaciones y recorrido entre objetos. |
| 2.1.3 Base de datos | ¿Qué gestor y conector elegimos? ¿Qué significan host, puerto, usuario y base? ¿Cómo funcionan INSERT, SELECT, UPDATE y DELETE? | Configuración sin secretos, DAO, parámetros SQL y datos antes/después. |
| 2.1.4 Errores | ¿Qué excepción se captura? ¿Qué diferencia hay entre entrada inválida y caída de la base? ¿Cuándo se confirma o revierte una transacción? | Caso fallido, mensaje controlado y comprobación del estado final. |
| 2.1.5 IA | ¿Qué fragmento recibió apoyo? ¿Qué defecto encontré? ¿Cómo probé la corrección? | Entrada de bitácora, versión revisada y prueba correspondiente. |

Argumentos de diseño para estudiar y contrastar con el resultado final:

- AsignacionProyecto permite registrar participación sin exigir horas previas. RegistroTiempo conserva el trabajo efectivamente realizado.
- El DAO administra persistencia; la entidad mantiene su significado y comportamiento. El servicio coordina operaciones que involucran varias entidades.
- Encapsular implica controlar el acceso y las modificaciones. Un guion bajo en Python expresa una convención y no equivale a cifrar datos ni a autorizar usuarios.
- Las consultas parametrizadas separan instrucciones y valores. Validar entradas es un control adicional, no un sustituto de los parámetros SQL.
- Una asociación del UML debe poder reconocerse en los objetos, además de sus claves foráneas en la base.

## 4. Preguntas de la unidad 3

| Criterio | Preguntas para preparar | Evidencia que debo mostrar |
|---|---|---|
| 3.1.1 APIs | ¿Qué proveedor usamos? ¿Qué enviamos y qué campos recibimos? ¿Cómo interpretamos unidades, fecha y sentido de la tasa? | Contrato de respuesta, consulta y campos procesados, sin exponer claves. |
| 3.1.2 Seguridad | ¿Cómo verificamos una contraseña? ¿Dónde quedan las credenciales? ¿Qué impide ejecutar funciones sin sesión? | Hash almacenado, configuración ficticia y pruebas de acceso denegado. |
| 3.1.3 Fallas externas | ¿Qué pasa ante timeout, 404, 500, JSON inválido o un campo ausente? ¿Cómo distinguimos datos actuales e históricos? | Respuestas controladas y continuidad de la aplicación. |
| 3.1.4 IA y seguridad | ¿Qué riesgo propuso o dejó sin resolver la IA? ¿Qué ajuste hicimos? ¿Cómo lo verificamos? | Bitácora, cambio concreto y prueba del control incorporado. |

Argumentos para estudiar:

- Autenticar identifica a la persona; autorizar determina qué operaciones puede realizar. Tener una sesión no justifica automáticamente todos los permisos.
- La contraseña se verifica mediante un mecanismo de hash para contraseñas con sal. No se necesita recuperar la contraseña original.
- La API puede autenticar a la aplicación mediante una clave o token. Ese control es distinto del inicio de sesión del usuario local.
- Obtener HTTP 200 no garantiza datos correctos: también se validan formato, campos, tipos, unidades y valores.
- El tipo de cambio es una referencia con fecha y convención. No debe utilizarse una tasa inexistente ni presentar una consulta histórica como actual.

## 5. Demostración integrada propuesta

Preparar datos ficticios y una base de prueba. Sustituir este recorrido por el comportamiento real del sistema cuando esté implementado.

| Paso | Acción | Resultado esperado por verificar |
|---|---|---|
| 1 | Intentar ingresar con credenciales incorrectas. | Acceso denegado sin exponer información sensible. |
| 2 | Iniciar sesión con una cuenta activa. | Acceso al menú protegido. |
| 3 | Crear departamento, empleado y proyecto. | Registros persistidos y relacionados. |
| 4 | Asignar el empleado y registrar horas válidas. | Asignación y registro diferenciados. |
| 5 | Intentar registrar horas inválidas o en un proyecto sin asignación. | Rechazo conforme a las reglas acordadas. |
| 6 | Consultar clima y convertir un monto. | Datos interpretados con unidades, monedas y fechas; historial guardado. |
| 7 | Provocar una falla externa controlada. | Mensaje comprensible y regreso al menú. |
| 8 | Actualizar, consultar y eliminar un registro de prueba sin dependencias. | Evidencia de CRUD completo y persistencia. |
| 9 | Cerrar sesión e intentar una función protegida. | Operación bloqueada. |

Cuando se simule una respuesta o una falla de API, indicarlo expresamente. La simulación permite reproducir escenarios; no acredita por sí sola una integración real exitosa.

## 6. Registro de una decisión de IA para explicar

| Elemento | Completar con un caso real |
|---|---|
| Herramienta y fecha | Pendiente |
| Solicitud realizada | Pendiente |
| Fragmento sugerido y ubicación | Pendiente |
| Riesgo o inconsistencia identificada | Pendiente |
| Decisión: adoptar, modificar o descartar | Pendiente |
| Justificación técnica | Pendiente |
| Prueba y resultado observado | Pendiente |
| Referencia en la bitácora | Pendiente |

## 7. Comprobación antes de la defensa

- [ ] Puedo explicar el flujo completo aunque mi aporte principal esté en un módulo.
- [ ] Distingo decisiones propuestas de decisiones implementadas.
- [ ] Identifico mis clases, métodos y cambios concretos.
- [ ] Explico las relaciones del UML y su persistencia.
- [ ] Demuestro un caso válido y un caso fallido con resultados registrados.
- [ ] Explico el mecanismo de contraseña y el tratamiento de secretos sin mostrarlos.
- [ ] Justifico las decisiones de IA con un caso real.
- [ ] Reconozco limitaciones pendientes sin atribuir resultados inexistentes.

Consultar la [matriz de trazabilidad](./matriz_trazabilidad.md), las [decisiones técnicas](./decisiones_tecnicas.md) y la [bitácora de IA](./bitacora_ia.md) para mantener consistente la exposición.
