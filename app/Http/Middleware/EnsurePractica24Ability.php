<?php

namespace App\Http\Middleware;

use Closure;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;
use Laravel\Sanctum\TransientToken;
use Symfony\Component\HttpFoundation\Response;

class EnsurePractica24Ability
{
    public function handle(Request $request, Closure $next, string $ability): Response|JsonResponse
    {
        $token = $request->user()?->currentAccessToken();

        if (! $token || $token instanceof TransientToken || ! $token->can($ability)) {
            return response()->json(['message' => 'No tienes permisos para realizar esta acción.'], 403);
        }

        return $next($request);
    }
}
