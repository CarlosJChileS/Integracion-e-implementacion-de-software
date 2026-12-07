# Entrega de la práctica 3.3

Este ZIP contiene una copia ejecutable del proyecto Laravel y los materiales de orquestación de la carpeta `3.3`.

## Requisitos

- PHP 8.3 o superior con cURL y SQLite.
- Composer 2.
- Windows PowerShell o una terminal compatible con PHP.

## Instalar

Desde la raíz extraída del ZIP:

```powershell
composer install
Copy-Item .env.example .env
php artisan key:generate
```

## Iniciar el laboratorio

Abre tres terminales desde la raíz del proyecto y deja cada servidor activo:

```powershell
php -S 127.0.0.1:8091 3.3/servicios/usuarios/router.php
```

```powershell
php -S 127.0.0.1:8092 3.3/servicios/estados/router.php
```

```powershell
php artisan serve --host=127.0.0.1 --port=8000
```

Importa `3.3/postman/Practica-3.3-Orquestacion.postman_collection.json`. Ejecuta el flujo normal. Luego detén el servicio de estados en el puerto 8092 y ejecuta el caso de fallo. Laravel responderá con HTTP 502 y registrará la causa con el mismo `X-Correlation-ID`.

## Ejecutar las pruebas

```powershell
php artisan test tests/Feature/Practica33/Orchestration/SolicitudSummaryTest.php
```

La descripción de la actividad, el diagrama y las evidencias se encuentran en la carpeta `3.3`.
