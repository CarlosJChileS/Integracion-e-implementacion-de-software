# Práctica 4.4 — Estabilidad operativa y observabilidad

Laboratorio individual que une las guías de los grupos 6 y 7. La API Laravel expone liveness (`/api/health`) y readiness (`/api/ready`); PostgreSQL es la dependencia de preparación; NGINX distribuye tráfico entre `api-8001` y `api-8002`. Cada solicitud propaga `X-Correlation-ID` a la respuesta y al log.

## Preparación y ejecución

Requisitos: PHP 8.4, Composer, Docker Desktop y Compose. Esta práctica mantiene su propio proyecto Laravel en `4.4/proyecto`. Para la prueba local, entra a esa carpeta (`Set-Location proyecto`) y ejecuta:

```powershell
php artisan serve --host=127.0.0.1 --port=8000
curl.exe -i http://127.0.0.1:8000/api/health
curl.exe -i http://127.0.0.1:8000/api/ready
```

Regresa a `4.4/` (`Set-Location ..`) y copia `proyecto/.env.example` como `.env`; genera valores locales aleatorios para `APP_KEY` y `DB_PASSWORD`, y usa la misma contraseña para `POSTGRES_PASSWORD`. El archivo `.env` está ignorado por Git y excluido del contexto Docker. Compose suministra secretos en tiempo de ejecución. Nunca añadas `.env` a las evidencias.

```powershell
Copy-Item proyecto/.env.example .env
# Edita APP_KEY y ambas variables de contraseña con valores aleatorios
docker compose config --quiet
docker compose up -d --build --wait
docker compose exec -T nginx nginx -t
```

Ejecuta los comandos de Compose después de entrar a `4.4/`. El contexto Docker de la API es únicamente `proyecto/`, que contiene Laravel, las dependencias declaradas, las pruebas enfocadas y su Dockerfile. Así la entrega no construye desde la raíz compartida ni incluye archivos de 4.2, 4.3 u otras prácticas. En este entorno el proxy se publica en `127.0.0.1:18090` porque un servicio local ya ocupa 8090. Las dos API comparten imagen y puerto interno 8000, pero tienen `INSTANCE_ID` distintos y se publican como 8001 y 8002. PostgreSQL escucha en 5432 dentro de la red bridge, sin publicar puerto del anfitrión.

## Configuración y semántica

`HealthController` contesta 200 si Laravel puede atender, sin consultar la base. `ReadyController` ejecuta `SELECT 1`: 200 si PostgreSQL funciona y 503 genérico si no. Para PostgreSQL, el probe PDO configura `connect_timeout=2` y evita los reintentos extendidos del conector Laravel. `CorrelatedApiTelemetry` valida o genera un UUID; registra correlación, timestamp, ruta, instancia y status. NGINX registra ID, upstream, status y tiempo.

El healthcheck de contenedor usa `/api/health`, así una dependencia caída no equivale a un proceso muerto. NGINX espera 8 segundos, reintenta solo errores de transporte (hasta dos intentos) y propaga 503 sin repetirlo hacia una API que comparte la misma DB.

Archivos clave: `compose.yaml`, `nginx/default.conf`, `proyecto/Dockerfile`, `proyecto/app/Http/Controllers/Api/HealthController.php`, `proyecto/app/Http/Controllers/Api/ReadyController.php`, `proyecto/app/Http/Middleware/CorrelatedApiTelemetry.php`, `proyecto/app/Services/ReadinessDatabaseProbe.php` y `proyecto/routes/api.php`.

## Pruebas reproducibles

Todos los ejemplos generan IDs diferentes; repite cada endpoint tres veces en normalidad, caída y recuperación:

```powershell
1..3 | ForEach-Object {
  $id = "db-down-health-$_"
  curl.exe -sS -i -w "HTTP=%{http_code} TIME=%{time_total}\n" -H "X-Correlation-ID: $id" http://127.0.0.1:18090/api/health
}
# Repite con /api/ready e IDs db-down-ready-1..3

docker compose stop database
# Repite las seis consultas: health 200 y ready 503

docker compose up -d --wait database
# Repite ready: vuelve a 200
```

Para balanceo, envía diez GET a `/api/health`, con IDs `balance-before-1..10`, y cuenta `instance_id`. Luego:

```powershell
docker compose stop api2
# Consulta el proxy; la réplica sobreviviente responde 200 como api-8001
docker compose start api2
docker compose ps
# Espera Health=healthy y manda otras diez llamadas; aparecen ambas instancias
```

Consulta logs filtrando el ID ejecutado:

```powershell
docker compose logs --no-color api1 api2 nginx | Select-String 'db-down-ready-1'
```

## Resultados observados — 5 de diciembre de 2026

| Escenario | Resultado HTTP | Instancias observadas |
|---|---|---|
| Local antes del laboratorio | `/health` 200; `/ready` 200 | local |
| Normal, 3 llamadas por endpoint | Seis 200 | api-8001 en las 6 respuestas iniciales |
| Diez solicitudes balanceadas | Diez 200; reparto 6/4 | api-8001 (6), api-8002 (4) |
| PostgreSQL detenido | health 200; ready 503, 3,97–3,99 s | ambas réplicas; 503 correlacionados |
| PostgreSQL restaurado | ready 200 | ambas réplicas; ID `db-restored-ready-1` confirmado en proxy |
| api-8002 detenida | 200 desde api-8001 | el proxy sigue sirviendo |
| Dos instancias recuperadas | diez 200; reparto 5/5 | api-8001 y api-8002 |

Cada respuesta incluye `instance_id` y `correlation_id`; los logs Laravel y NGINX confirman los mismos IDs y códigos. Las evidencias de respuesta y logs están en `evidencias/`. Los archivos bajo `diagnostico-inicial/` preservan intentos exploratorios, incluidas respuestas 504 anteriores a la corrección del timeout; no son el resultado final. La solución definitiva devolvió readiness 503 en menos de cuatro segundos durante el apagado de PostgreSQL.

El 7 de diciembre se reconstruyó el stack desde el proyecto autónomo `proyecto/` y se repitió la caída/restauración de PostgreSQL y api-8002: resultados 200/503/200 en readiness y health 200 desde api-8001 durante la caída de la réplica. Véase `evidencias/16-verificacion-proyecto-autonomo.txt`.

## Interpretación y límites

Una base detenida causa fallos de readiness, no de liveness: Laravel vive, pero no puede atender operaciones que necesitan PostgreSQL. Al restaurarla, las consultas vuelven a 200. Si una réplica desaparece, el proxy puede reintentar una vez y mantener 200 desde la restante; por eso el estado HTTP final puede ocultar un intento upstream fallido y se deben inspeccionar los logs. El reparto observado no garantiza alternancia exacta en todos los lotes. El laboratorio solo usa GET: repetir POST sin clave de idempotencia podría duplicar efectos.

La prueba mide contenedores y proxy locales en una misma red bridge; no demuestra tolerancia a fallo de anfitrión, alta disponibilidad multi-nodo ni rendimiento de producción. PostgreSQL no tiene puerto publicado al equipo anfitrión; se confirma con `docker compose ps` y el mapa de puertos.

## Código HTTP y pruebas automatizadas

Las pruebas dirigidas cubren liveness independiente de la base, readiness disponible/no disponible, correlación y timeout PDO sin credenciales en el DSN. Resultado: `ReadinessDatabaseProbeTest` 1/1, `OperationalHealthTest` 4/4, `HealthEndpointTest` 1/1; Pint aprobó los archivos modificados. NGINX aprobó `nginx -t`.

Para apagar el laboratorio después de revisar: `docker compose down`. No uses `-v` si necesitas conservar la base de datos.
