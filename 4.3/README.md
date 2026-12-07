# Práctica 4.3 — Arquitecturas de ejecución y aislamiento

Implementación reproducible de cinco nodos para IS-803: cliente, proxy NGINX, API Laravel, PostgreSQL y servidor de archivos. El PDF `Evidencias_Practica_4_3_Carlos_Chile.pdf` contiene la portada institucional, el diagrama, los archivos de configuración comentados, los comandos realmente ejecutados y los resultados observados.

## Requisitos y variables

Docker Desktop con Compose y PHP 8.4/Composer para la prueba local inicial. Esta práctica tiene un proyecto Laravel autocontenido en `4.3/proyecto`. Desde esa carpeta se comprueba la API con `php artisan serve --host=127.0.0.1 --port=8000` y `curl.exe -i http://127.0.0.1:8000/api/health`.

En esta carpeta, copia `.env.example` a `.env` y establece valores aleatorios para `APP_KEY`, `DB_PASSWORD` y `POSTGRES_PASSWORD` (los dos últimos deben coincidir). `.env` está excluido por `.gitignore` y `.dockerignore`: Compose lo entrega a los contenedores en tiempo de ejecución, no a la imagen. No publiques credenciales reales.

## Construir y ejecutar

Desde `4.3/`:

```powershell
Copy-Item .env.example .env  # editar las claves locales antes del arranque
docker compose config --quiet
docker compose build backend
docker compose up -d --wait
```

Solo NGINX publica el puerto 8088 del anfitrión, conectado al puerto 8080 del proxy. Laravel escucha en 8000, archivos en 80 y PostgreSQL en 5432; esos tres puertos se anuncian solo dentro de la red Docker privada y no tienen mapeo al anfitrión. Las dependencias Composer de producción se instalan desde `proyecto/composer.lock` con `proyecto/Dockerfile`. El contexto Docker es exclusivamente `4.3/proyecto`, de modo que esta práctica no depende del Laravel compartido en la raíz ni de archivos de otra entrega.

## Verificar

```powershell
docker compose ps
docker compose exec -T proxy nginx -t
docker compose exec -T proxy nginx -s reload
curl.exe -i http://127.0.0.1:8088/api/health
docker compose exec -T cliente curl -i http://proxy:8080/api/health
docker compose exec -T cliente curl -i http://proxy:8080/files/README.txt
docker compose exec -T cliente curl -i http://proxy:8080/ruta-no-permitida
Test-NetConnection 127.0.0.1 -Port 5432 -InformationLevel Quiet
```

La configuración permite las rutas `/api/` y `/files/`; las demás devuelven 404. El cliente pertenece solo a la red `borde`; backend, base de datos y archivos pertenecen a `privado`, marcada `internal`. El proxy conecta ambas redes. El PDF y `evidencias/` registran resultados: las consultas autorizadas devolvieron 200, la ruta restante 404, los intentos del cliente a las IP privadas de Laravel/PostgreSQL agotaron su tiempo y el puerto 5432 del anfitrión no aceptó TCP.

El 7 de diciembre se reconstruyó la imagen con el contexto local `proyecto/`: NGINX aprobó `nginx -t`, el API y el servidor de archivos respondieron 200 por el proxy, la ruta no permitida dio 404 y la conexión del cliente al backend/DB y el puerto 5432 del host siguieron bloqueados. La comprobación está guardada en `evidencias/08-verificacion-proyecto-autonomo.txt`.

## Apagar el laboratorio

```powershell
docker compose down
```

El comando no borra el volumen persistente de PostgreSQL. Usa `docker compose down -v` solo si deseas eliminar también ese volumen de laboratorio.
