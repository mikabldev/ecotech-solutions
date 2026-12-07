# EcoTech Solutions

## Base de datos MySQL

Los DAO usan MySQL mediante `mysql-connector-python`. Instala las dependencias
con `python -m pip install -r requirements.txt`, crea previamente una base de
datos llamada `ecotech` (o define otro nombre en `ECOTECH_DB_NAME`) y configura
`ECOTECH_DB_USER` y `ECOTECH_DB_PASSWORD`. Opcionalmente puedes definir
`ECOTECH_DB_HOST` y `ECOTECH_DB_PORT`. El esquema está en
`BASE/ecotech_base.sql`; también puede crearse llamando a
`Conexion().crear_tablas()`. No incluyas credenciales reales en el repositorio.

Las escrituras se confirman al salir normalmente de `with Conexion() as conexion`
y se revierten si ocurre una excepción. El menú de `main.py` todavía usa cuentas
de demostración y no autentica contra MySQL.

Sistema académico de gestión de empleados y proyectos. Actualmente están implementados los servicios de clima y conversión de monedas. El modelo de dominio, los menús, la autenticación y la persistencia siguen pendientes; estos servicios no constituyen todavía la aplicación completa ni acreditan acceso autenticado o almacenamiento local.

## Preparación

Requiere Python 3.10 o posterior. Desde la raíz del proyecto, con el entorno virtual activado:

```powershell
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

Las pruebas automatizadas simulan las respuestas HTTP y no necesitan internet. Las consultas reales sí requieren conexión. Se emplean los endpoints públicos sin llave de ambos proveedores; no se agregan credenciales ficticias a sus solicitudes. Revisar las condiciones de uso de Open-Meteo antes de un despliegue comercial.

## Clima del proyecto

El [servicio de clima](./SERVICIOS/servicio_clima.py) recibe el proyecto seleccionado como objeto con atributos o diccionario. Usa su ubicación guardada y no solicita ciudad ni detecta la ubicación del usuario.

Contrato de integración: `id` opcional, `ciudad` y `pais_codigo` obligatorios; `region` opcional para desambiguar. `pais_codigo` utiliza dos letras, por ejemplo `CL`. Si existen `latitud` y `longitud` guardadas, se usan directamente; deben mantenerse consistentes con la ciudad cuando se edite el proyecto.

```python
from SERVICIOS.servicio_clima import ServicioClima
from SERVICIOS.cliente_api import ErrorServicioExterno

# Ejemplo de datos ya cargados del proyecto; no es una consulta a la base.
proyecto = {"id": 1, "ciudad": "Santiago", "pais_codigo": "CL"}
try:
    clima = ServicioClima().consultar_clima(proyecto)
    print(clima["ciudad"], clima["temperatura"], clima["unidad_temperatura"])
    print(clima["humedad"], clima["unidad_humedad"], clima["estado"])
    print(clima["fecha_dato"], clima["zona_horaria"])
except (ValueError, ErrorServicioExterno) as error:
    print(error)
```

Sin coordenadas, se busca una coincidencia de ciudad y país, tolerando mayúsculas y tildes. Se acepta también el nombre de comuna informado por el proveedor para lugares poblados: por ejemplo, Santiago puede aparecer como Santiago de Chile. No se selecciona silenciosamente una localidad ambigua: se pide corregir la ubicación guardada del proyecto mediante región o coordenadas. Si una comuna no está indexada con ese nombre, se debe resolver y guardar su ubicación al crear o editar el proyecto. No se vuelve a pedir su ubicación durante la consulta del clima.

El resultado incluye temperatura en °C, humedad en %, descripción del código WMO, coordenadas, fecha del dato, zona horaria, fecha de consulta UTC y fuente. Son condiciones actuales calculadas por modelos meteorológicos, no una observación garantizada de una estación local ni un pronóstico de varios días.

## Indicadores financieros y conversión

El [servicio de tipo de cambio](./SERVICIOS/servicio_tipo_de_cambio.py) permite CLP, USD y EUR. Obtiene dólar observado y euro de findic.cl, expresados en CLP por unidad de moneda extranjera.

```python
from SERVICIOS.servicio_tipo_de_cambio import ServicioTipoDeCambio
from SERVICIOS.cliente_api import ErrorServicioExterno

try:
    pago = ServicioTipoDeCambio().convertir("950000", "CLP", "USD")
    print(pago["monto_destino"], pago["moneda_destino"])
    print("Fecha de referencia:", pago["fecha_dato"], "Fuente:", pago["fuente"])
except (ValueError, ErrorServicioExterno) as error:
    print(error)
```

La tasa devuelta representa unidades de destino por una unidad de origen. La conversión usa `monto × CLP_por_origen / CLP_por_destino`. Para USD/EUR se elige la fecha más reciente común a ambas series. No se mezclan fechas ni se asume que la última publicación corresponde a hoy. El resultado es referencial; siempre se debe mostrar su fecha.

Se usa Decimal para importes y cálculos: pasar montos como texto, entero o Decimal. Los float se rechazan. El redondeo propuesto es a pesos enteros para CLP y a dos decimales para USD/EUR, con ROUND_HALF_UP; el equipo debe confirmar esta regla de negocio. Una conversión entre la misma moneda no consulta la API y devuelve fecha de dato nula.

## Integración y errores

Los servicios devuelven diccionarios; no imprimen mensajes, solicitan entradas ni ejecutan SQL. El controlador debe validar la sesión, seleccionar el proyecto, invocar el servicio y entregar el resultado al [DAO de consultas externas](./DAO/consulta_externa_dao.py) cuando esté implementado. No se anuncia persistencia hasta que el DAO confirme el guardado. Los Decimal deben convertirse a texto si se serializan a JSON.

Entradas o ubicaciones inválidas producen ValueError (incluida UbicacionAmbigua). Fallas HTTP, conexión y timeout producen ErrorServicioExterno; respuestas no utilizables producen RespuestaInvalida, que hereda de ella. Los mensajes no incluyen URL de consulta ni contenido interno de la excepción. El [cliente compartido](./SERVICIOS/cliente_api.py) usa timeout de 10 segundos y verificación HTTPS habilitada; no aplica reintentos automáticos.

## Documentación

- [Decisiones técnicas](./DOCS/decisiones_tecnicas.md).
- [Matriz de trazabilidad](./DOCS/matriz_trazabilidad.md).
- [Preparación de defensa](./DOCS/defensa_individual.md).
- [Bitácora de IA](./DOCS/bitacora_ia.md): completar con la revisión real del equipo antes de adoptar el código.

Documentación de proveedores consultada el 5 de diciembre de 2026:

- [Open-Meteo Forecast API](https://open-meteo.com/en/docs).
- [Open-Meteo Geocoding API](https://open-meteo.com/en/docs/geocoding-api).
- [findic.cl y sus indicadores](https://findic.cl/docs/).
- [Endpoints de findic.cl](https://findic.cl/docs/endpoints/).
