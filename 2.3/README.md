# Práctica individual — Grupo 02, tema 3.4

Implementación del evento de dominio `SolicitudCreada` sobre el proyecto Laravel 13 del curso. El endpoint existente `POST /api/enrollments` crea una inscripción académica y publica el evento tras recibir confirmación de persistencia. Se conecta al caso de práctica de solicitudes de la guía sin alterar el contrato de autenticación del API.

## Componentes

- `../app/Events/SolicitudCreada.php`: evento con identificador del registro (UUID), fecha y `correlation_id` UUID.
- `../app/Listeners/RegistrarAuditoria.php`: consumidor independiente que escribe una fila verificable en `solicitud_audits` y un log estructurado.
- `../app/Listeners/NotificarResponsable.php`: consumidor independiente que registra una notificación simulada con destinatario de demostración.
- `../app/Providers/AppServiceProvider.php`: registro de ambos listeners mediante `Event::listen`.
- `../app/Services/EnrollmentService.php`: publicación tras `firstOrCreate`, únicamente si la fila fue recién creada; solicitudes repetidas idempotentes no emiten una creación falsa.
- `../database/migrations/2026_12_01_000000_create_solicitud_audits_table.php`: persistencia de auditoría vinculada a la correlación.
- `../tests/Feature/Practica02/SolicitudCreadaTest.php`: comprobación automatizada de persistencia previa, emisión y dos efectos.

## Diagrama

```mermaid
flowchart LR
  A[POST /api/enrollments] --> B[EnrollmentService]
  B --> C[(SQLite/PostgreSQL: enrollments)]
  C -->|creación confirmada| D[SolicitudCreada: ID + fecha + correlation_id]
  D --> E[RegistrarAuditoria]
  D --> F[NotificarResponsable]
  E --> G[(solicitud_audits)]
  E --> H[Log de auditoría]
  F --> I[Log de notificación simulada]
```

## Ejecución reproducible

Desde la raíz del proyecto:

```powershell
$env:DB_CONNECTION = 'sqlite'
$env:DB_DATABASE = (Join-Path (Get-Location) '2.3/demo.sqlite')
New-Item -ItemType File -Path $env:DB_DATABASE -Force
php artisan migrate:fresh --seed
php artisan test --filter=SolicitudCreadaTest
```

Para probar por HTTP, iniciar Laravel (`php artisan serve`) y usar un token Sanctum autorizado:

```powershell
$headers = @{ Authorization = "Bearer $env:DEMO_TOKEN"; Accept = 'application/json' }
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/enrollments `
  -Headers $headers -ContentType 'application/json' `
  -Body '{"course_slug":"prompting-para-docentes","cohort_code":"ILIA-DEMO"}'
```

Inspeccionar `storage/logs/laravel.log`: filtrar cada correlation ID y verificar `solicitud.auditoria_registrada` y `solicitud.notificacion_simulada`. La tabla `solicitud_audits` ofrece una segunda evidencia independiente del listener de auditoría. No se incluye token ni secreto en el material.

## Evidencia de ejecución

Las dos solicitudes `SOL-001` y `SOL-002`, sus correlation IDs, UUID persistidos y las dos reacciones independientes se documentan en [EVIDENCIAS_EVENTOS.pdf](EVIDENCIAS_EVENTOS.pdf). Los datos completos también están en [resultados-demo.json](evidencias/resultados-demo.json). La base SQLite usada para la demostración es `demo.sqlite`.

## Síncrono y en cola

Estos listeners son síncronos: Laravel invoca a ambos dentro de la petición y la respuesta espera a que terminen. El patrón es publish/subscribe porque el productor comunica un evento de dominio y los consumidores registrados reaccionan sin que el productor dependa de su implementación. En el modo en cola se agregaría `ShouldQueue`, se configuraría un driver y worker; en ese caso la reacción ocurre después y requiere confirmar despacho, persistencia de la cola y consumo efectivo. Este ejemplo no afirma ejecutar un worker.
