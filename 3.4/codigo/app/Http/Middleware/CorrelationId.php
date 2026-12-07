<?php

namespace App\Http\Middleware;

use Closure;
use Illuminate\Http\Request;
use Illuminate\Support\Str;
use Symfony\Component\HttpFoundation\Response;

final class CorrelationId
{
    public function handle(Request $request, Closure $next): Response
    {
        if (! $request->is('api/enrollments') && ! $request->is('api/enrollments/*')) {
            return $next($request);
        }

        $candidate = $request->header('X-Correlation-ID');
        $correlationId = is_string($candidate)
            && preg_match('/^[A-Za-z0-9._:-]{1,100}$/', $candidate) === 1
            ? $candidate
            : (string) Str::uuid();

        $request->attributes->set('correlation_id', $correlationId);
        $response = $next($request);
        $response->headers->set('X-Correlation-ID', $correlationId);

        return $response;
    }
}
