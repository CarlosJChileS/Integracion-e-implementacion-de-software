<?php

return [
    // Límite del probe directo PDO PostgreSQL; evita ciclos de reconexión de Laravel.
    'db_connect_timeout' => (int) env('READINESS_DB_CONNECT_TIMEOUT', 2),
];
