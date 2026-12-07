<?php

namespace App\Listeners;

use App\Events\SolicitudCreada;
use App\Models\SolicitudAudit;
use Illuminate\Support\Facades\Log;

final class RegistrarAuditoria
{
    public function handle(SolicitudCreada $event): void
    {
        SolicitudAudit::query()->create([
            'solicitud_id' => $event->solicitudId,
            'fecha' => $event->fecha,
            'correlation_id' => $event->correlationId,
        ]);

        Log::info('solicitud.auditoria_registrada', [
            'solicitud_id' => $event->solicitudId,
            'fecha' => $event->fecha,
            'correlation_id' => $event->correlationId,
            'consumidor' => self::class,
            'accion' => 'auditoria_registrada',
        ]);
    }
}
