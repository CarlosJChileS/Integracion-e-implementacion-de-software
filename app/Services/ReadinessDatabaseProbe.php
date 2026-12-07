<?php

namespace App\Services;

use Illuminate\Support\Facades\DB;
use PDO;

class ReadinessDatabaseProbe
{
    public function check(): void
    {
        $connectionName = (string) config('database.default');
        $connection = (array) config("database.connections.{$connectionName}", []);

        if (($connection['driver'] ?? null) === 'pgsql') {
            $timeout = max(1, (int) config('readiness.db_connect_timeout', 2));
            $pdo = new PDO(
                self::postgresDsn($connection, $timeout),
                (string) ($connection['username'] ?? ''),
                (string) ($connection['password'] ?? ''),
                [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION],
            );
            $pdo->query('SELECT 1')->fetchColumn();

            return;
        }

        DB::connection($connectionName)->select('SELECT 1');
    }

    public static function postgresDsn(array $config, int $timeout): string
    {
        $parts = [
            'host='.(string) ($config['host'] ?? '127.0.0.1'),
            'port='.(string) ($config['port'] ?? 5432),
            'dbname='.(string) ($config['database'] ?? ''),
            'connect_timeout='.max(1, $timeout),
        ];

        return 'pgsql:'.implode(';', $parts);
    }
}
