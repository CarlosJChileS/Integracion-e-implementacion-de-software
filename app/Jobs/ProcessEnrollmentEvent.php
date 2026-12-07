<?php

namespace App\Jobs;

use App\Services\EnrollmentEvents\EnrollmentEventConsumer;
use Illuminate\Bus\Queueable;
use Illuminate\Contracts\Queue\ShouldQueue;
use Illuminate\Foundation\Bus\Dispatchable;
use Illuminate\Queue\InteractsWithQueue;
use Illuminate\Queue\SerializesModels;
use Illuminate\Support\Facades\Log;
use Throwable;

class ProcessEnrollmentEvent implements ShouldQueue
{
    use Dispatchable, InteractsWithQueue, Queueable, SerializesModels;

    public int $tries = 3;

    /** @param array<string, mixed> $message */
    public function __construct(public array $message)
    {
        $this->onQueue('inscripciones');
    }

    public function handle(EnrollmentEventConsumer $consumer): void
    {
        $message = $this->message;
        Log::info('message_consumer.started', [
            'message_id' => $message['message_id'],
            'correlation_id' => $message['correlation_id'],
            'queue' => 'inscripciones',
            'status' => 'processing',
        ]);

        try {
            $effect = $consumer->consume(
                $message['destination'],
                $message['user_id'],
                $message,
            );
        } catch (Throwable $exception) {
            Log::error('message_consumer.failed', [
                'message_id' => $message['message_id'],
                'correlation_id' => $message['correlation_id'],
                'status' => 'failed',
                'attempt' => $this->attempts(),
                'error' => $exception->getMessage(),
            ]);

            throw $exception;
        }

        Log::info('message_consumer.processed', [
            'message_id' => $message['message_id'],
            'correlation_id' => $message['correlation_id'],
            'consumer' => $message['destination'],
            'event_id' => $message['id'],
            'action' => $effect['action'],
            'effect' => $effect,
            'status' => 'processed',
        ]);
    }
}
