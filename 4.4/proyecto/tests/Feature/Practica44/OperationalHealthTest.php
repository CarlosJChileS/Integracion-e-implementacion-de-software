<?php

namespace Tests\Feature\Practica44;

use App\Services\ReadinessDatabaseProbe;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Log;
use Mockery;
use Tests\TestCase;

class OperationalHealthTest extends TestCase
{
    public function test_health_is_live_without_database_and_logs_correlated_instance_result(): void
    {
        config(['app.instance_id' => 'api-test']);
        DB::shouldReceive('select')->never();
        Log::shouldReceive('info')
            ->once()
            ->with('api.request.completed', Mockery::on(fn (array $context): bool => (
                $context['correlation_id'] === 'health-check-44'
                && $context['path'] === '/api/health'
                && $context['status'] === 200
                && $context['instance_id'] === 'api-test'
                && is_string($context['timestamp'])
                && $context['timestamp'] !== ''
            )));

        $this->withHeader('X-Correlation-ID', 'health-check-44')
            ->getJson('/api/health')
            ->assertOk()
            ->assertExactJson([
                'status' => 'ok',
                'instance_id' => 'api-test',
                'correlation_id' => 'health-check-44',
            ])
            ->assertHeader('X-Correlation-ID', 'health-check-44');
    }

    public function test_ready_returns_success_when_database_query_succeeds(): void
    {
        config(['app.instance_id' => 'api-test']);
        $this->mock(ReadinessDatabaseProbe::class)
            ->shouldReceive('check')
            ->once();
        Log::shouldReceive('info')->once();

        $this->withHeader('X-Correlation-ID', 'ready-check-44')
            ->getJson('/api/ready')
            ->assertOk()
            ->assertExactJson([
                'ready' => true,
                'instance_id' => 'api-test',
                'correlation_id' => 'ready-check-44',
            ])
            ->assertHeader('X-Correlation-ID', 'ready-check-44');
    }

    public function test_ready_returns_generic_unavailable_response_and_logs_503_on_database_failure(): void
    {
        config(['app.instance_id' => 'api-test']);
        $this->mock(ReadinessDatabaseProbe::class)
            ->shouldReceive('check')
            ->once()
            ->andThrow(new \RuntimeException('private database detail'));
        Log::shouldReceive('info')
            ->once()
            ->with('api.request.completed', Mockery::on(fn (array $context): bool => (
                $context['correlation_id'] === 'ready-down-44'
                && $context['path'] === '/api/ready'
                && $context['status'] === 503
                && $context['instance_id'] === 'api-test'
                && is_string($context['timestamp'])
                && $context['timestamp'] !== ''
            )));

        $this->withHeader('X-Correlation-ID', 'ready-down-44')
            ->getJson('/api/ready')
            ->assertStatus(503)
            ->assertExactJson([
                'ready' => false,
                'instance_id' => 'api-test',
                'correlation_id' => 'ready-down-44',
            ])
            ->assertHeader('X-Correlation-ID', 'ready-down-44')
            ->assertDontSee('private database detail');
    }

    public function test_invalid_correlation_id_is_replaced_with_a_uuid(): void
    {
        Log::shouldReceive('info')
            ->once()
            ->with('api.request.completed', Mockery::on(fn (array $context): bool => (
                $context['correlation_id'] !== 'unsafe correlation id'
                && $context['path'] === '/api/health'
                && $context['status'] === 200
            )));

        $response = $this->withHeader('X-Correlation-ID', 'unsafe correlation id')
            ->getJson('/api/health')
            ->assertOk();

        $this->assertSame(
            $response->headers->get('X-Correlation-ID'),
            $response->json('correlation_id'),
        );
        $this->assertTrue((bool) preg_match(
            '/^[0-9a-f-]{36}$/i',
            $response->headers->get('X-Correlation-ID'),
        ));
    }
}
