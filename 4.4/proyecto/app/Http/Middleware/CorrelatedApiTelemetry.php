<?php

namespace App\Http\Middleware;

use Closure;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Log;
use Illuminate\Support\Str;
use Symfony\Component\HttpFoundation\Response;
use Throwable;

final class CorrelatedApiTelemetry
{
    public function handle(Request $request, Closure $next): Response
    {
        $candidate = $request->header('X-Correlation-ID');
        $correlationId = is_string($candidate)
            && preg_match('/^[A-Za-z0-9._:-]{1,100}$/', $candidate) === 1
            ? $candidate
            : (string) Str::uuid();

        $request->attributes->set('correlation_id', $correlationId);

        try {
            $response = $next($request);
        } catch (Throwable $exception) {
            $this->logCompletion($request, $correlationId, 500);
            throw $exception;
        }

        $response->headers->set('X-Correlation-ID', $correlationId);
        $this->logCompletion($request, $correlationId, $response->getStatusCode());

        return $response;
    }

    private function logCompletion(Request $request, string $correlationId, int $status): void
    {
        Log::info('api.request.completed', [
            'correlation_id' => $correlationId,
            'timestamp' => now()->toIso8601String(),
            'path' => '/'.$request->path(),
            'instance_id' => config('app.instance_id', 'local'),
            'status' => $status,
        ]);
    }
}
