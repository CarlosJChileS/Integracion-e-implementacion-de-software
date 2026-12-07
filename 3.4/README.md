# Práctica 3.4 — Grupo 02

**Arquitecturas reactivas y de eventos**  
Estudiante: Carlos Chile · IS-803 · Octavo / A  
Universidad Laica Eloy Alfaro de Manabí · Facultad Ciencias de la Vida y Tecnología · Ingeniería de Software  
Docente: Ing. Junior José Zamora Mendoza

## Entrega

- `Evidencias_Practica_3_4_Carlos_Chile.pdf`: informe con carátula institucional, arquitectura, verificación, resultados y capturas visuales de evidencia.
- `evidencias/`: respuestas HTTP 201 de las dos solicitudes, respuesta HTTP 422 del caso inválido, registros auténticos de `laravel.log`, capturas presentadas desde esos resultados y salidas de pruebas.
- `codigo/`: copia de los archivos PHP agregados o modificados y prueba automatizada.
- `demo.sqlite`: base local aislada para reproducir la demostración. Contiene usuario/cursos demo, dos solicitudes y sus auditorías; no tiene tokens activos.

## Implementación

`POST /api/enrollments` valida `course_slug` y persiste la solicitud en `EnrollmentService`. Solo si `firstOrCreate` creó una fila se emite `SolicitudCreada`. El middleware propaga un `X-Correlation-ID` válido o genera un UUID; el controlador devuelve la misma correlación en la respuesta. Laravel 13 auto-descubre `RegistrarAuditoria` y `NotificarResponsable`, cada uno ejecutado una vez.

`RegistrarAuditoria` persiste una fila en `solicitud_audits` y escribe `solicitud.auditoria_registrada`. `NotificarResponsable` escribe `solicitud.notificacion_simulada`. Son consumidores independientes y síncronos.

## Reproducir desde la raíz del repositorio

```powershell
$env:DB_CONNECTION = 'sqlite'
$env:DB_DATABASE = (Join-Path (Get-Location) '3.4/demo.sqlite')
php artisan migrate:fresh --seed
php artisan test --filter=SolicitudCreadaTest
php artisan event:list --event=SolicitudCreada
php artisan serve --host=127.0.0.1 --port=8014
```

Para probar HTTP, crea un token Sanctum local para `docente.demo@ilia.test`; no guardes ni compartas ese token. Envía `POST /api/enrollments` con `Accept: application/json`, `Authorization: Bearer <token>`, `X-Correlation-ID: CORR-IS803-001` y `{"course_slug":"prompting-para-docentes"}`. Repite con `CORR-IS803-002` y `notebooklm-en-el-aula`. Cada respuesta debe ser HTTP 201. Un curso inexistente responde HTTP 422.

Comprueba `storage/logs/laravel.log` por cada correlación: una línea `solicitud.auditoria_registrada` y una `solicitud.notificacion_simulada`. La auditoría también queda en `solicitud_audits`.

## Cómo se comprobó el orden

`tests/Feature/Practica02/SolicitudCreadaTest.php` intercepta el despacho con `Event::fake`. Dentro de la aserción de `SolicitudCreada`, consulta `enrollments` con el `solicitud_id` del evento y exige que exista. Verifica además el correlation ID y que la creación fallida no despache el evento. En el productor, la emisión se encuentra después de `firstOrCreate` y solo ocurre para una fila nueva.

## Resultados

Laravel 13.42.0. Las pruebas de esta práctica pasaron (3 pruebas, 11 aserciones); el contrato de inscripciones pasó (14 pruebas, 63 aserciones); la suite completa pasó (44 pruebas, 186 aserciones). Pint aprobó los archivos PHP modificados. Las solicitudes de evidencia se ejecutaron localmente por HTTP. Los listeners son síncronos; no se afirma ejecución con worker.

Nota de integración: también se aplicó `auth:sanctum` y la ability prevista a `/api/resumen-solicitud`; sus pruebas de autorización ya pasan.
