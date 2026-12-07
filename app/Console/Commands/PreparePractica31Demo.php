<?php

namespace App\Console\Commands;

use App\Models\Course;
use App\Models\Enrollment;
use App\Models\User;
use Illuminate\Console\Command;
use Illuminate\Support\Facades\File;

class PreparePractica31Demo extends Command
{
    protected $signature = 'practica31:prepare-demo';

    protected $description = 'Prepare a fictional, isolated ILIA API identity for the async communication lab';

    public function handle(): int
    {
        $course = Course::query()->firstOrCreate(
            ['slug' => 'prompting-para-docentes'],
            ['name' => 'Prompting para docentes'],
        );
        Course::query()->firstOrCreate(
            ['slug' => 'notebooklm-en-el-aula'],
            ['name' => 'NotebookLM en el aula'],
        );
        Course::query()->firstOrCreate(
            ['slug' => 'evaluacion-formativa-digital'],
            ['name' => 'Evaluación formativa digital'],
        );

        $user = User::query()->firstOrCreate(
            ['email' => 'practica31.estudiante@ilia.test'],
            ['name' => 'Cliente ficticio Práctica 3.1', 'password' => str()->random(48)],
        );
        $user->tokens()->where('name', 'practica31-local-demo')->delete();
        Enrollment::query()->firstOrCreate(
            ['user_id' => $user->id, 'course_id' => $course->id],
            ['enrolled_at' => now()],
        );
        $token = $user->createToken('practica31-local-demo')->plainTextToken;

        $destination = storage_path('app/private/practica31-demo.local.json');
        File::ensureDirectoryExists(dirname($destination));
        File::put($destination, json_encode([
            'base_url' => 'http://127.0.0.1:8131',
            'token' => $token,
            'warning' => 'Solo demo local. No compartir. Excluido de Git.',
        ], JSON_PRETTY_PRINT | JSON_THROW_ON_ERROR));
        @chmod($destination, 0600);

        $this->components->info('Identidad ficticia y token local creados en storage/app/private/practica31-demo.local.json. No compartas ese archivo.');

        return self::SUCCESS;
    }
}
