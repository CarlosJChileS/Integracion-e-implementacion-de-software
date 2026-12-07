<?php

namespace App\Console\Commands;

use App\Jobs\ProcessEnrollmentEvent;
use App\Models\Course;
use App\Models\User;
use App\Services\EnrollmentEvents\EnrollmentEventConsumer;
use App\Services\EnrollmentEvents\EnrollmentEventRouter;
use Illuminate\Console\Command;
use Illuminate\Support\Facades\Log;
use Illuminate\Support\Facades\Queue;
use Illuminate\Support\Str;
use Throwable;

class BenchmarkPractica31 extends Command
{
    protected $signature = 'practica31:benchmark {--url= : Base URL of the local API server}';

    protected $description = 'Compare the synchronous enrollment consumer with queued HTTP acceptance';

    public function handle(EnrollmentEventRouter $router, EnrollmentEventConsumer $consumer): int
    {
        $user = User::query()->firstOrCreate(
            ['email' => 'practica31-benchmark+'.Str::uuid().'@ilia.test'],
            ['name' => 'Cliente ficticio benchmark', 'password' => str()->random(48)],
        );
        $course = Course::query()->firstOrCreate(
            ['slug' => 'prompting-para-docentes'],
            ['name' => 'Prompting para docentes'],
        );
        $now = now();
        $syncMessage = [
            'id' => (string) Str::uuid(), 'type' => 'enrollment.created', 'priority' => 'normal',
            'correlation_id' => 'async-31-benchmark-sync', 'message_id' => (string) Str::uuid(),
            'occurred_at' => $now->toIso8601String(), 'user_id' => (string) $user->getAuthIdentifier(),
            'destination' => $router->destinationFor('enrollment.created'), 'data' => ['course_slug' => $course->slug],
        ];
        $syncStarted = hrtime(true);
        $consumer->consume($syncMessage['destination'], $syncMessage['user_id'], $syncMessage);
        $syncMilliseconds = (hrtime(true) - $syncStarted) / 1e6;
        Log::info('message_consumer.synchronous_benchmark', [
            'message_id' => $syncMessage['message_id'], 'correlation_id' => $syncMessage['correlation_id'],
            'duration_ms' => round($syncMilliseconds, 2), 'status' => 'processed',
        ]);

        $eventId = (string) Str::uuid();
        $correlationId = 'async-31-benchmark-async';
        $this->line('Síncrona: '.round($syncMilliseconds, 2).' ms para ejecutar y persistir la acción.');
        $this->line('Síncrona y asíncrona comparten EnrollmentEventConsumer y el mismo evento enrollment.created.');
        $this->line('Para medir la aceptación asíncrona ejecuta la colección Postman y compara la duración HTTP 202; mide por separado RUNNING/DONE del worker.');

        return self::SUCCESS;
    }
}
