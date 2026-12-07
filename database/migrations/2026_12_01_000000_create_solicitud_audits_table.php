<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('solicitud_audits', function (Blueprint $table): void {
            $table->id();
            $table->string('solicitud_id');
            $table->string('correlation_id')->index();
            $table->timestampTz('fecha');
            $table->timestampsTz();
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('solicitud_audits');
    }
};
