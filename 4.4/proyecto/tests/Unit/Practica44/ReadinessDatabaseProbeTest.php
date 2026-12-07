<?php

namespace Tests\Unit\Practica44;

use App\Services\ReadinessDatabaseProbe;
use PHPUnit\Framework\TestCase;

class ReadinessDatabaseProbeTest extends TestCase
{
    public function test_postgres_dsn_sets_a_connection_timeout_without_embedding_credentials(): void
    {
        $dsn = ReadinessDatabaseProbe::postgresDsn([
            'host' => 'database',
            'port' => 5432,
            'database' => 'is803_lab',
            'username' => 'is803_lab_user',
            'password' => 'must-not-appear-in-dsn',
        ], 2);

        $this->assertSame(
            'pgsql:host=database;port=5432;dbname=is803_lab;connect_timeout=2',
            $dsn,
        );
        $this->assertStringNotContainsString('must-not-appear-in-dsn', $dsn);
    }
}
