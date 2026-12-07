<?php

namespace App\Listeners;

use App\Events\SolicitudCreada;
use Illuminate\Support\Facades\Log;

final class NotificarResponsable
{
    public function handle(SolicitudCreada $event): void
    {
        Log::info('solicitud.notificacion_simulada', [
            'solicitud_id' => $event->solicitudId,
            'fecha' => $event->fecha,
            'correlation_id' => $event->correlationId,
            'consumidor' => self::class,
            'accion' => 'notificacion_simulada',
            'destinatario' => 'responsable@demo.local',
        ]);
    }
}
