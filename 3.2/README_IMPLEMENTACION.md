# Ejecución de la implementación

El código vive en la aplicación Laravel raíz del repositorio. Requiere el mismo usuario autenticado que las rutas de inscripciones.

```powershell
php artisan migrate --seed
php artisan serve
```

En otra terminal, inicia el consumidor:

```powershell
php artisan queue:work database --queue=inscripciones --tries=3 -v
```

Obtenga un token Sanctum de desarrollo desde la base local y guárdelo como variable privada `token` en Postman. Importe `postman/Practica-3.2-Enrutamiento-ILIA.postman_collection.json` y configure `base_url` como `http://127.0.0.1:8000`. Ejecute los seis casos; ninguno usa un token distribuido en los archivos.

El flujo de cada mensaje es: autenticación y validación → filtro de prioridad → router por tipo → consumidor. Los eventos de creación y actualización requieren un `course_slug` que exista; los de actualización y cancelación requieren `enrollment_id`. El filtro descarta prioridad `baja` antes del router; la validación no genera decisiones de enrutamiento.

El router (`EnrollmentEventRouter`) selecciona los destinos lógicos `inscripciones`, `actualizaciones` y `cancelaciones`. Los mensajes válidos se publican en la cola Laravel persistente `inscripciones`; el API devuelve HTTP 202 con `message_id` y `correlation_id`. El job independiente `ProcessEnrollmentEvent` llama al `EnrollmentEventConsumer` y ejecuta las operaciones reales mediante `EnrollmentService`. El efecto final se verifica en `enrollments` y en `storage/logs/laravel.log` después de procesarse el job. El evento desconocido se registra como `no_enrutables` sin alterar SQLite.

La ruta `POST /api/enrollment-events` se encuentra en `routes/api.php` y está protegida con `auth:sanctum`. La colección se ejecutó con Postman CLI; las seis capturas, respuestas JSON y trazas correlacionadas están en `evidencias/postman/`.

```powershell
php artisan test tests/Feature/EnrollmentEventRoutingTest.php
```

El transporte usa el driver `database` existente en Laravel, no un broker RabbitMQ. La cola `inscripciones` reside en la tabla `jobs`. Consulte la guía asíncrona individual en `3.1/README_ASINCRONA.md`.
