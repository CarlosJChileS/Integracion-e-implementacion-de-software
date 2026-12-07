<?php

namespace Tests\Feature\Practica24\CarlosChile;

use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\Http;
use Laravel\Sanctum\Sanctum;
use Tests\TestCase;

class SecurityAccessTest extends TestCase
{
    use RefreshDatabase;

    protected function setUp(): void
    {
        parent::setUp();
        config([
            'services.practica33.users_url' => 'https://users.test',
            'services.practica33.states_url' => 'https://states.test',
        ]);
        Http::fake([
            'https://users.test/usuarios/7' => Http::response(['id' => 7, 'nombre' => 'Ana']),
            'https://states.test/estados/101' => Http::response(['solicitud_id' => 101, 'estado' => 'pendiente']),
        ]);
    }

    public function test_summary_allows_a_user_with_the_required_ability(): void
    {
        Sanctum::actingAs(User::factory()->create(), ['practica24:summary:read']);
        $this->getJson('/api/resumen-solicitud/101')->assertOk();
    }

    public function test_summary_rejects_an_unauthenticated_request_before_orchestration(): void
    {
        $this->getJson('/api/resumen-solicitud/101')->assertUnauthorized();
        Http::assertNothingSent();
    }

    public function test_summary_forbids_an_authenticated_user_without_the_required_ability(): void
    {
        Sanctum::actingAs(User::factory()->create(), ['other:read']);
        $this->getJson('/api/resumen-solicitud/101')->assertForbidden();
        Http::assertNothingSent();
    }

    public function test_summary_forbids_a_session_user_without_a_personal_access_token(): void
    {
        $this->actingAs(User::factory()->create());

        $this->getJson('/api/resumen-solicitud/101')->assertForbidden();
        Http::assertNothingSent();
    }
}
