<?php

namespace App\Http\Controllers\Api;

use App\Services\ReadinessDatabaseProbe;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;
use Throwable;

final class ReadyController
{
    public function __invoke(Request $request, ReadinessDatabaseProbe $databaseProbe): JsonResponse
    {
        try {
            $databaseProbe->check();

            return response()->json([
                'ready' => true,
                'instance_id' => config('app.instance_id', 'local'),
                'correlation_id' => $request->attributes->get('correlation_id'),
            ]);
        } catch (Throwable) {
            return response()->json([
                'ready' => false,
                'instance_id' => config('app.instance_id', 'local'),
                'correlation_id' => $request->attributes->get('correlation_id'),
            ], 503);
        }
    }
}
