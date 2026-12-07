# Práctica 2.4 – Seguridad de la información en tránsito

**Estudiante:** Carlos Chile  
**Curso / paralelo:** 8.º nivel / A  
**Fecha:** 20 de noviembre de 2026

## Alcance individual

El módulo propio `CarlosChile` aplica autorización por ability de Sanctum al resumen compuesto de la práctica 3.3. El cliente autenticado debe presentar la ability `practica24:summary:read`; Laravel autentica primero y luego el middleware `practica24.ability` autoriza la operación. Las solicitudes no autorizadas se detienen antes de contactar a los servicios de usuarios y estados.

El CRUD de inscripciones conserva la autenticación `auth:sanctum` existente. El servicio consulta, actualiza y elimina usando el identificador del usuario autenticado; un recurso ajeno se devuelve como 404 para no revelar si existe.

## Matriz de acceso

| Endpoint | Método | Público | Usuario autenticado | Usuario con permiso | Resultado si no cumple |
|---|---|---:|---:|---:|---|
| `/api/enrollments` | GET | No | Sí, solo propias | Sí | 401 sin token |
| `/api/enrollments` | POST | No | Sí, crea para su identidad | Sí | 401 sin token |
| `/api/enrollments/{id}` | GET | No | Solo recurso propio | Sí | 401 o 404 si ajeno |
| `/api/enrollments/{id}` | PATCH | No | Solo recurso propio | Sí | 401 o 404 si ajeno |
| `/api/enrollments/{id}` | DELETE | No | Solo recurso propio | Sí | 401 o 404 si ajeno |
| `/api/integrations/enrollments/normalize` | POST | No | Sí | Sí | 401 sin token |
| `/api/resumen-solicitud/{solicitudId}` | GET | No | No basta con autenticarse | Sí, ability `practica24:summary:read` | 401 sin token; 403 sin ability |

Roles/components: el cliente anónimo no accede a la API protegida; el usuario autenticado gestiona solo sus inscripciones; el cliente de integración autorizado puede solicitar el resumen con un token limitado a la ability indicada. No se definió un rol administrador en el dominio actual.

## Credenciales y configuración

El repositorio excluye `.env` mediante `.gitignore`; la comprobación local `git check-ignore .env` devuelve `.env`, y Git no rastrea ese archivo. La plantilla `.env.example` contiene nombres y valores locales de ejemplo, no credenciales reales. `APP_DEBUG=false` es el valor predeterminado de la plantilla.

Variables relevantes (solo nombres):

- `APP_KEY`, `APP_ENV`, `APP_DEBUG`, `APP_URL`
- `DB_CONNECTION`, `DB_HOST`, `DB_PORT`, `DB_DATABASE`, `DB_USERNAME`, `DB_PASSWORD`
- `PRACTICA33_USERS_URL`, `PRACTICA33_STATES_URL`

El token se envía en `Authorization: Bearer` y se almacena únicamente en la tabla de tokens personales de Sanctum como hash. El comando `php artisan practica24:prepare-demo` crea dos identidades y tokens locales ficticios: `authorized_token` tiene la ability mínima y `unauthorized_token` tiene otra ability. Los valores se guardan en `storage/app/private/practica24-demo.local.json`, archivo excluido de Git; revócalos al terminar la práctica. Nunca exportes el archivo ni incluyas sus valores en capturas.

## Transporte y TLS

Las pruebas automatizadas usan `Http::fake` y no envían tráfico externo. El laboratorio documentado en `http://127.0.0.1` utiliza HTTP sin cifrar; por tanto, no se afirma que el tráfico local esté protegido por TLS. En despliegue, se debe publicar la API solo detrás de un proxy inverso con certificado TLS vigente, redirigir HTTP a HTTPS y configurar `APP_URL=https://…`; los servicios upstream también deben usar HTTPS cuando salgan de la máquina local o de una red de confianza. No se verificó un despliegue HTTPS durante esta práctica.

## Pruebas de acceso

| Caso | Condición | Resultado esperado | Verificación |
|---|---|---|---|
| P1 | Token ficticio con `practica24:summary:read` | HTTP 200 | [`local-http-P1.json`](evidencias/local-http-P1.json) y prueba PHPUnit |
| P2 | Sin autenticación | HTTP 401 JSON; no consulta upstream | [`local-http-P2.json`](evidencias/local-http-P2.json) y prueba PHPUnit |
| P3 | Usuario autenticado con otra ability | HTTP 403 JSON; no consulta upstream | [`local-http-P3.json`](evidencias/local-http-P3.json) y prueba PHPUnit |
| P4 | Sin autenticación para inscripciones y revisión de configuración | HTTP 401; `.env` ignorado/no rastreado y tokens locales ignorados | [`local-http-P4.json`](evidencias/local-http-P4.json), [`local-security-check.json`](evidencias/local-security-check.json) |

Las pruebas usan Laravel/PHPUnit y SQLite en memoria. Para ejecutarlas desde la raíz del backend:

```powershell
php artisan test tests/Feature/Practica24/CarlosChile/SecurityAccessTest.php
php artisan test tests/Feature/EnrollmentContractTest.php
php artisan test tests/Feature/Practica33/Orchestration/SolicitudSummaryTest.php
```

Para repetir la evidencia HTTP en el laboratorio SQLite local, ejecuta `scripts/Run-Practica24.ps1`. El script crea la base SQLite ignorada si falta, aplica migraciones, siembra los datos demo, crea los tokens locales, inicia brevemente los servicios de 3.3 y el servidor Laravel, captura P1–P4 con Authorization redactado y vuelve a detener los procesos. También puedes importar `postman/Practica-2.4-Seguridad.postman_collection.json`; copia los dos tokens solo desde el archivo local ignorado. No incluyas ese archivo ni el editor de variables en capturas.

Las respuestas HTTP de esta carpeta se capturaron realmente desde el servidor local el 20 de noviembre de 2026. Los JSON muestran códigos y respuestas observadas, pero sustituyen el header Authorization por `[REDACTED]`.

La captura PNG [`Captura_Evidencias_Practica_2_4.png`](evidencias/Captura_Evidencias_Practica_2_4.png) muestra los resultados HTTP reales y la revisión P4 con los tokens ocultos; es una captura de la hoja de evidencias, no de la interfaz de Postman. La versión visual imprimible está en [`Evidencias_Practica_2_4.html`](evidencias/Evidencias_Practica_2_4.html), el informe final en [`Entrega_Practica_2_4_Carlos_Chile.pdf`](Entrega_Practica_2_4_Carlos_Chile.pdf) y el paquete de entrega autocontenido en [`Entrega_Practica_2_4_Carlos_Chile.zip`](Entrega_Practica_2_4_Carlos_Chile.zip). El PDF usa la carátula institucional de las prácticas anteriores. El ZIP abre con una sola carpeta raíz `Entrega_Practica_2_4_Carlos_Chile`, que contiene el módulo, evidencias y código. No incluye `.env`, tokens locales ni la base SQLite.

## Reflexión individual

El problema de integración era que el resumen distribuido agregaba datos de dos servicios pero aceptaba cualquier cliente, sin distinguir autenticación de autorización. Elegí Sanctum, ya instalado en el proyecto, y una ability de mínimo privilegio aplicada por middleware después de autenticar. Verifiqué el caso permitido, el 401 anónimo, el 403 autenticado sin permiso y que las solicitudes rechazadas no alcanzan los servicios upstream; también conservé las pruebas de propiedad de inscripciones.
