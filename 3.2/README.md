# Práctica 3.2 Patrones de enrutamiento y distribución lógica

**Estudiante:** Carlos Chile · **Curso:** 8.º nivel / A · **Proyecto:** ILIA

## Entrega

- [Informe PDF](entrega/Informe_Practica_3_2.pdf).
- [ZIP completo para Moodle](entrega/Practica_3_2_Carlos_Chile.zip), con guía, código fuente, documentación y evidencias.
- [Guía práctica original](referencia/Guia_Practica_Individual_3_2_IS803.docx).
- [Código fuente Laravel](../app/Http/Controllers/Api/EnrollmentEventController.php) y [prueba funcional](../tests/Feature/EnrollmentEventRoutingTest.php) del proyecto ILIA versionado en este repositorio.
- [Colección Postman](postman/Practica-3.2-Enrutamiento-ILIA.postman_collection.json).
- [Diagrama Mermaid](docs/flujo-mensajes.mmd).
- [Tabla de reglas con justificación](docs/tabla-reglas-enrutamiento.md).
- Seis solicitudes y respuestas JSON verificadas en `evidencias/`.
- [Seis capturas Postman CLI con respuesta, consumidor y traza](evidencias/postman/).
- La carpeta `entrega` contiene el PDF final.

## Resumen

La ruta protegida `POST /api/enrollment-events` valida el contrato, filtra prioridad baja antes del router y publica los tres tipos válidos en la cola persistente Laravel `inscripciones`. El API devuelve HTTP 202 con `message_id` y `correlation_id`; el worker independiente ejecuta las operaciones de inscripción y escribe el resultado en el log. La cola usa el driver de base de datos; no requiere broker externo. Consulte [la guía de ejecución, reglas y componentes](README_IMPLEMENTACION.md).
