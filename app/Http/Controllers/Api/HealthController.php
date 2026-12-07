<?php

namespace App\Http\Controllers\Api;

use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;

final class HealthController
{
    public function __invoke(Request $request): JsonResponse
    {
        return response()->json([
            'status' => 'ok',
            'instance_id' => config('app.instance_id', 'local'),
            'correlation_id' => $request->attributes->get('correlation_id'),
        ]);
    }
}
