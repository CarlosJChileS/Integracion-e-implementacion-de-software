<?php

namespace App\Events;

use Illuminate\Foundation\Events\Dispatchable;

final class SolicitudCreada
{
    use Dispatchable;

    public function __construct(
        public readonly string $solicitudId,
        public readonly string $fecha,
        public readonly string $correlationId,
    ) {}
}
