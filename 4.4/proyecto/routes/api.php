<?php

use App\Http\Controllers\Api\HealthController;
use App\Http\Controllers\Api\ReadyController;
use App\Http\Middleware\CorrelatedApiTelemetry;
use Illuminate\Support\Facades\Route;

Route::middleware(CorrelatedApiTelemetry::class)->group(function (): void {
    Route::get('/health', HealthController::class);
    Route::get('/ready', ReadyController::class);
});
