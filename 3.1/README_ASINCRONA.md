# Práctica 3.1 · Infraestructura de comunicación asíncrona

**Estudiante:** Carlos Chile · **Proyecto de aula:** ILIA · **Curso:** IS-803, 8.º A  
**Proceso:** procesar en segundo plano eventos de alta, actualización y cancelación de inscripciones.

## Alcance e implementación

El proyecto ILIA ya contiene un endpoint autenticado para eventos de inscripción, validación del contrato JSON y selección de consumidor por tipo. Antes el controller invocaba directamente el servicio de inscripción y el cliente esperaba el resultado final. La adaptación individual agrega el productor asíncrono al controller y `ProcessEnrollmentEvent`, que implementa `ShouldQueue` y llama a los consumidores existentes solo cuando un worker reserva el trabajo.

El productor valida con `RouteEnrollmentEventRequest`, preserva `X-Correlation-ID` o genera un UUID, selecciona el destino, crea `message_id` y `occurred_at`, y publica un `ProcessEnrollmentEvent` en `inscripciones`. El cliente recibe HTTP `202 Accepted`, `status: recibido`, la cola y los identificadores. **202 confirma aceptación en la cola, no que la inscripción ya se haya procesado.** La ruta existente conserva autenticación Sanctum.

El consumidor es el worker independiente de Laravel (`queue:work`). Ejecuta la misma lógica de dominio ILIA para crear, actualizar o cancelar inscripciones. Al terminar registra `message_consumer.processed`; Laravel confirma y quita el job de `jobs` (ACK lógico). Si la acción arroja una excepción, se registra `message_consumer.failed`, la excepción se relanza para habilitar reintentos (3 intentos) y, agotados estos, el job queda en `failed_jobs` conforme a la configuración Laravel.

La cola usa el driver `database` que ya define `QUEUE_CONNECTION` en `.env.example`; es una cola persistente del proyecto en SQLite, sin credenciales externas. `inscripciones` es el nombre lógico de cola dentro de `jobs`; comprobar con `php artisan queue:monitor inscripciones` o consultar `jobs.queue` y `failed_jobs`. No usar `QUEUE_CONNECTION=sync`, porque ejecutaría el job dentro de la petición.

El cuerpo mantiene `id` (UUID del evento), `type`, `priority` y `data` del contrato ILIA. El job añade:

```json
{
  "message_id": "UUID generado por el productor",
  "correlation_id": "valor de X-Correlation-ID o UUID generado",
  "occurred_at": "fecha ISO-8601",
  "destination": "inscripciones",
  "user_id": "identificador del usuario autenticado",
  "id": "UUID del evento",
  "type": "enrollment.created",
  "priority": "normal",
  "data": { "course_slug": "prompting-para-docentes" }
}
```

`message_id` diferencia cada mensaje publicado; `correlation_id` permite seguir una operación de extremo a extremo en la respuesta y los logs aunque transporte varios mensajes. `id` es el identificador de dominio original. No enviar datos personales en `X-Correlation-ID`.

## Arranque y ejecución

Requisitos: PHP 8.3+, Composer, Postman y el proyecto Laravel instalado. La guía menciona RabbitMQ como ejemplo de broker; en esta implementación se utiliza la cola persistente `database` ya disponible en Laravel, almacenada en SQLite. Es suficiente para reproducir productor, cola y worker en el laboratorio individual, pero no es un broker externo RabbitMQ. No se modifican servicios compartidos del equipo.

Desde la raíz del proyecto, prepara una base SQLite aislada y datos de prueba ficticios: 

```powershell
php artisan practica31:reset-demo
```

El comando prepara `database/practica31-demo.sqlite`, un usuario de laboratorio y un token de Sanctum en `storage/app/private/practica31-demo.local.json`. Ese archivo está excluido de Git; no lo adjuntes ni copies el token al informe.

Abre dos terminales en la raíz del proyecto. En la primera, configura la misma base aislada y ejecuta el consumidor (worker):

```powershell
$env:DB_DATABASE = (Join-Path $PWD 'database/practica31-demo.sqlite')
$env:QUEUE_CONNECTION = 'database'
$env:DB_CONNECTION = 'sqlite'
php artisan queue:work database --queue=inscripciones --tries=3 -v
```

En la segunda, configura las mismas variables e inicia la API:

```powershell
$env:DB_DATABASE = (Join-Path $PWD 'database/practica31-demo.sqlite')
$env:QUEUE_CONNECTION = 'database'
$env:DB_CONNECTION = 'sqlite'
php artisan serve --host=127.0.0.1 --port=8131
```

En Postman importa `3.1/postman/Practica-3.1-Asincrona-ILIA.postman_collection.json`, configura `base_url` como `http://127.0.0.1:8131` y la variable `token` como **secreta/local** usando el valor del archivo generado. Ejecuta los requests 01 y 02 con el worker activo. Para el escenario 03, detén solo la terminal del worker con Ctrl+C, envía el request y comprueba que responde 202 y queda pendiente en `jobs`; vuelve a iniciar el worker para procesar el mensaje. El request 04 comprueba validación 422.

Para inspeccionar la cola usa `php artisan queue:monitor inscripciones` desde una terminal configurada con las mismas variables. Para buscar trazas de correlación usa `Select-String` sobre `storage/logs/laravel.log` con el correlation ID de la respuesta.

La comparación síncrona usa `php artisan practica31:benchmark` y ejecuta la misma operación de dominio directamente. Mide el tiempo de la respuesta 202 con Postman mientras el worker está detenido y el tiempo `RUNNING/DONE` por separado al reanudarlo. Las duraciones dependen del entorno y se reportan como observaciones locales, no como una prueba de carga.

### Pruebas de la guía

1. **Tres mensajes válidos:** los requests 01, 02 y 03 publican tres altas ficticias con cursos e identificadores distintos; Postman CLI obtuvo HTTP 202 en los tres. El worker procesó los tres al reanudarse y se verificaron tres inscripciones.
2. **Consumidor detenido:** la API quedó activa y se detuvo el worker propio antes de enviar la colección. Los tres mensajes permanecieron en la cola `inscripciones` (`jobs=3`). Al iniciar el worker, los tres finalizaron, la cola quedó vacía y no hubo jobs fallidos.
3. **Mensaje inválido:** el request 04 omite `data.course_slug`; la API devolvió HTTP 422 con `errors.data.course_slug` y no publicó un job.
4. **Correlación:** cada request usa un `X-Correlation-ID` distinto. Para `async-31-offline`, el mismo ID enlaza `message_producer.queued`, `message_consumer.started` y `message_consumer.processed`; el mismo `message_id` identifica el trabajo publicado y consumido.

### Comparación síncrona y asíncrona

La prueba local del mismo consumidor `EnrollmentEventConsumer` midió **12,66 ms** para ejecutar y persistir la acción síncrona. Con el worker detenido, Postman CLI midió **53,33 ms** de promedio HTTP 202 para los tres mensajes válidos; esa medición incluye el transporte local, autenticación y validación. Al reanudarlo, los jobs se procesaron en **29,53 ms promedio** cada uno. Son observaciones de una ejecución de laboratorio y no una prueba de carga.

| Aspecto | Síncrona (controller previo) | Asíncrona (controller actual) |
|---|---|---|
| Respuesta inicial | Espera a que termine y persista la operación; 19,38 ms en la prueba local. | HTTP `202` confirma recepción y publicación; 53,33 ms promedio observado. |
| Resultado final | Se devuelve en la misma respuesta. | Se registra tras procesar; 29,53 ms promedio por job. |
| Dependencia del consumidor | La operación ejecuta durante la petición. | Worker independiente; la base conserva trabajos mientras está detenido. |
| Indisponibilidad | Error o espera afecta directamente la petición. | Productor acepta y los trabajos quedan pendientes para reanudación. |
| Trazabilidad | Asociada a la petición HTTP. | `correlation_id` enlaza productor, cola y consumidor; `message_id` distingue cada trabajo. |

La guía propone utilizar un broker disponible, por ejemplo RabbitMQ. Esta entrega aprovecha la cola persistente `database` de Laravel disponible en el proyecto, en SQLite aislada para laboratorio. El flujo sí separa productor, cola y worker, pero no utiliza RabbitMQ ni un broker externo.

## Diagrama

El archivo editable `docs/flujo-asincrono.mmd` contiene el diagrama Mermaid de productor → cola → consumidor → persistencia y muestra `correlation_id`.

## Autoría individual y dificultad

La contribución individual de esta práctica está en el endpoint `app/Http/Controllers/Api/EnrollmentEventController.php`, el job `app/Jobs/ProcessEnrollmentEvent.php`, la colección Postman, el diagrama y este informe. Se reutiliza de forma explícita la lógica de inscripción ILIA del proyecto de aula.

**Dificultad encontrada:** el endpoint existente en la práctica anterior ejecutaba consumidores sincrónicamente, por lo que no permitía observar trabajos pendientes. **Solución:** mover la invocación a un job `ShouldQueue`, configurar la cola persistente `database` y retornar 202 solo tras publicar. El worker independiente procesa y confirma el trabajo, o permite su reintento ante error.

## Archivos entregables y evidencias

- ZIP de entrega individual: `Practica_3_1_Carlos_Chile.zip` (código, colección Postman, informe, diagramas, capturas y pruebas).
- Código fuente y prueba automatizada: job, controller y `tests/Feature/EnrollmentEventRoutingTest.php`.
- Cuatro requests ejecutables: `postman/Practica-3.1-Asincrona-ILIA.postman_collection.json`.
- Diagrama editable: `docs/flujo-asincrono.mmd`.
- Capturas de las cuatro pruebas, monitor de cola antes/después, traza de correlación y comparación: `evidencias/`. Se generaron con una ejecución local real de Postman CLI; el token ficticio no forma parte de los archivos entregables.

La guía exige tres eventos válidos desde Postman, capturas del escenario consumidor detenido y su reanudación, el rechazo inválido y la correlación en los logs. La colección, las cuatro capturas Postman CLI, las capturas de cola antes/después y la traza de correlación están en `evidencias/`. La traza identifica la ejecución con su `message_id` y muestra `correlation_id` en productor y consumidor.
