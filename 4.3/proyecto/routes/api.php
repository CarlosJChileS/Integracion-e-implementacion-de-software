<?php

use App\Http\Controllers\Api\HealthController;
use App\Http\Middleware\CorrelatedApiTelemetry;
use Illuminate\Support\Facades\Route;

Route::get('/health', HealthController::class)->middleware(CorrelatedApiTelemetry::class);
