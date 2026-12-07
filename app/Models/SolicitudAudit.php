<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

final class SolicitudAudit extends Model
{
    protected $fillable = ['solicitud_id', 'correlation_id', 'fecha'];

    protected function casts(): array
    {
        return ['fecha' => 'immutable_datetime'];
    }
}
