# Bitácora de apoyo de IA

## Integración inicial de APIs del 5 de diciembre de 2026

**Herramienta:** Codex en esta conversación. **Estado:** implementación asistida disponible; revisión y adopción por el equipo pendientes. Este registro no acredita autoría manual ni comprensión individual de los estudiantes.

**Solicitud:** consumir Open-Meteo para el clima de la ubicación ya definida en el proyecto y findic.cl para la parte financiera.

**Resultado generado:** servicios de clima, conversión CLP/USD/EUR y cliente HTTP compartido; dependencia requests, ejemplos de integración y pruebas automatizadas.

**Criterios aplicados por el asistente:** separación de servicios y persistencia, parámetros HTTP, timeout, validación de JSON y campos, errores sin detalles internos, Decimal y fechas comunes para cruces monetarios. Documentación de proveedores enlazada en el [README](../README.md).

**Ajuste a partir de evidencia real:** la geocodificación de Santiago devolvió Santiago de Chile como nombre localizado. Se modificó la búsqueda para reconocer la comuna en lugares poblados, excluyendo aeropuertos de esa coincidencia alternativa. Se agregó una prueba de regresión; no se selecciona automáticamente una coincidencia ambigua.

**Comprobaciones realizadas por el asistente:** 18 pruebas automatizadas satisfactorias y consultas reales de clima para Santiago, conversión CLP/USD y cruce USD/EUR. Los resultados puntuales constan en la [matriz](./matriz_trazabilidad.md). No se implementaron autenticación, menús ni almacenamiento en base de datos.

### Revisión que debe completar el equipo

| Aspecto | Registro pendiente |
|---|---|
| Integrante que revisó y fecha | Pendiente |
| Fragmentos comprendidos y explicados | Pendiente |
| Código adoptado, modificado o descartado | Pendiente |
| Justificación técnica propia | Pendiente |
| Pruebas repetidas por el integrante y resultados | Pendiente |
| Confirmación del redondeo y contrato con Proyecto | Pendiente |
