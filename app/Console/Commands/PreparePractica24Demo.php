<?php

namespace App\Console\Commands;

use App\Models\User;
use Illuminate\Console\Command;
use Illuminate\Support\Facades\File;

class PreparePractica24Demo extends Command
{
    protected $signature = 'practica24:prepare-demo';

    protected $description = 'Create local demo identities and Postman tokens for Practice 2.4';

    public function handle(): int
    {
        $authorizedUser = User::query()->firstOrCreate(
            ['email' => 'practica24.autorizado@ilia.test'],
            ['name' => 'Cliente autorizado Práctica 2.4', 'password' => str()->random(48)],
        );
        $unauthorizedUser = User::query()->firstOrCreate(
            ['email' => 'practica24.sinpermiso@ilia.test'],
            ['name' => 'Cliente sin permiso Práctica 2.4', 'password' => str()->random(48)],
        );

        $authorizedUser->tokens()->where('name', 'practica24-local-demo')->delete();
        $unauthorizedUser->tokens()->where('name', 'practica24-local-demo')->delete();

        $authorizedToken = $authorizedUser->createToken(
            'practica24-local-demo',
            ['practica24:summary:read'],
        )->plainTextToken;
        $unauthorizedToken = $unauthorizedUser->createToken(
            'practica24-local-demo',
            ['practica24:summary:other'],
        )->plainTextToken;

        $credentials = [
            'base_url' => rtrim((string) config('app.url'), '/'),
            'authorized_token' => $authorizedToken,
            'unauthorized_token' => $unauthorizedToken,
        ];

        $destination = storage_path('app/private/practica24-demo.local.json');
        File::ensureDirectoryExists(dirname($destination));
        File::put($destination, json_encode($credentials, JSON_PRETTY_PRINT | JSON_THROW_ON_ERROR));
        @chmod($destination, 0600);

        $this->components->info('Tokens de laboratorio creados y guardados en storage/app/private/practica24-demo.local.json. No compartas ese archivo.');

        return self::SUCCESS;
    }
}
