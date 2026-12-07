<?php

namespace App\Console\Commands;

use App\Models\Course;
use Illuminate\Console\Command;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\File;

class ResetPractica31Demo extends Command
{
    protected $signature = 'practica31:reset-demo';

    protected $description = 'Reset the isolated SQLite database for the async communication lab';

    public function handle(): int
    {
        $database = database_path('practica31-demo.sqlite');
        config(['database.connections.sqlite.database' => $database]);
        DB::purge('sqlite');

        if (! File::exists($database)) {
            File::put($database, '');
        }

        $this->call('migrate:fresh', ['--database' => 'sqlite', '--force' => true]);
        $this->call('practica31:prepare-demo');
        $this->line('Base aislada preparada. Verifica la cola con: php artisan queue:monitor inscripciones');

        return self::SUCCESS;
    }
}
