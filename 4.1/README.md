# Práctica 4.1 — Arquitecturas de ejecución y aislamiento

## Preparar el entorno

Desde la raíz del proyecto, comprobar que Laravel responde localmente:

```powershell
php artisan serve --host=127.0.0.1 --port=8000
curl.exe -i http://127.0.0.1:8000/api/health
```

La respuesta esperada es HTTP 200 y `{"status":"ok"}`. El endpoint no requiere base de datos.

## Construir la imagen

La guía propone `php:8.3-cli`, pero el `composer.lock` del proyecto fija Symfony 8, que requiere PHP >= 8.4. Composer rechazó PHP 8.3 con ese lock. Para conservar sin cambios las dependencias del proyecto, la imagen usa `php:8.4-cli`. Instala extensiones PHP para Laravel y SQLite, resuelve las dependencias de producción con Composer y expone el puerto interno 8000. `artisan serve` es únicamente el servidor de laboratorio. El chequeo de Composer en host aprobó los requisitos de producción con PHP 8.4.

El Dockerfile está en esta carpeta y el contexto es la raíz del proyecto:

```powershell
docker build -f 4.1/Dockerfile -t is803-api:v1 .
docker images is803-api
```

El `.dockerignore` de la raíz excluye `.env`, todos los archivos `.env.*` y credenciales, además de vendor, bases SQLite locales y artefactos de desarrollo. Composer instala `vendor` dentro de la imagen; no se copia la carpeta del host.

## Variables de entorno

Duplica `4.1/.env.docker.example` como `4.1/.env.docker`. Genera una clave local con `php artisan key:generate --show` y asígnala a `APP_KEY` en ese archivo. No guardes el archivo real en Git ni lo incluyas en el contexto de construcción. Docker recibe estas variables al ejecutar cada contenedor con `--env-file`; la imagen no contiene esos valores.

## Dos instancias y aislamiento

```powershell
docker run -d --name is803-api-a --env-file 4.1/.env.docker -p 8000:8000 is803-api:v1
docker run -d --name is803-api-b --env-file 4.1/.env.docker -p 8001:8000 is803-api:v1
curl.exe -i http://127.0.0.1:8000/api/health
curl.exe -i http://127.0.0.1:8001/api/health
docker ps --filter name=is803-api-
docker stop is803-api-a
curl.exe -i http://127.0.0.1:8000/api/health
curl.exe -i http://127.0.0.1:8001/api/health
docker stop is803-api-b
```

Los puertos 8000 y 8001 del equipo se mapean al mismo puerto 8000 dentro de contenedores distintos. El nombre y el mapeo identifican cada instancia. Al detener A, solo falla la dirección 8000; la 8001 sigue respondiendo. Esto demuestra que tienen procesos y ciclos de vida separados. No constituye una auditoría de seguridad del aislamiento del motor Docker.

## Evidencia

Las salidas exactas de la comprobación local, construcción, consultas antes/después del `docker stop`, `docker ps` y resumen de aislamiento están en `evidencias/` y en el PDF entregado en esta carpeta.
