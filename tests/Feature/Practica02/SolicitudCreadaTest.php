<?php

namespace Tests\Feature\Practica02;

use App\Data\Enrollment\EnrollCourseData;
use App\Events\SolicitudCreada;
use App\Listeners\NotificarResponsable;
use App\Listeners\RegistrarAuditoria;
use App\Models\Cohort;
use App\Models\Course;
use App\Models\User;
use App\Services\EnrollmentService;
use Illuminate\Database\Eloquent\ModelNotFoundException;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\Event;
use Illuminate\Support\Facades\Log;
use Tests\TestCase;

class SolicitudCreadaTest extends TestCase
{
    use RefreshDatabase;

    public function test_each_new_solicitud_is_persisted_before_event_and_triggers_two_independent_consumers(): void
    {
        $user = User::query()->create(['name' => 'Demo', 'email' => 'demo@test.local', 'password' => 'secret']);
        $course = Course::query()->create(['slug' => 'curso-demo', 'name' => 'Curso demo']);
        $cohort = Cohort::query()->create(['code' => 'DEMO', 'name' => 'Demo']);
        Event::fake([SolicitudCreada::class]);

        $created = app(EnrollmentService::class)->createForUser(
            (string) $user->getKey(),
            new EnrollCourseData($course->slug, $cohort->code),
        );

        Event::assertDispatched(SolicitudCreada::class, function (SolicitudCreada $event) use ($created): bool {
            $this->assertDatabaseHas('enrollments', ['id' => $event->solicitudId]);
            $this->assertSame($created->id, $event->solicitudId);
            $this->assertNotEmpty($event->correlationId);

            return true;
        });

        $event = new SolicitudCreada($created->id, $created->enrolled_at->toISOString(), 'test-correlation');
        (new RegistrarAuditoria)->handle($event);
        Log::shouldReceive('info')->once()->with('solicitud.notificacion_simulada', \Mockery::on(
            fn (array $context): bool => $context['solicitud_id'] === $created->id
                && $context['correlation_id'] === 'test-correlation'
                && $context['accion'] === 'notificacion_simulada',
        ));
        (new NotificarResponsable)->handle($event);

        $this->assertDatabaseHas('solicitud_audits', [
            'solicitud_id' => $created->id,
            'correlation_id' => 'test-correlation',
        ]);
    }

    public function test_failed_creation_does_not_dispatch_solicitud_creada(): void
    {
        Event::fake([SolicitudCreada::class]);

        try {
            app(EnrollmentService::class)->createForUser(
                'missing-user',
                new EnrollCourseData('missing-course', null),
            );
            $this->fail('La creación debía fallar antes de publicar el evento.');
        } catch (ModelNotFoundException) {
            Event::assertNotDispatched(SolicitudCreada::class);
        }
    }

    public function test_post_endpoint_returns_request_id_and_echoes_correlation_id(): void
    {
        $user = User::query()->create(['name' => 'HTTP Demo', 'email' => 'http@test.local', 'password' => 'secret']);
        Course::query()->create(['slug' => 'http-demo', 'name' => 'HTTP Demo']);
        $token = $user->createToken('evidence')->plainTextToken;
        $response = $this->withToken($token)
            ->withHeader('X-Correlation-ID', 'CORR-HTTP-001')
            ->postJson('/api/enrollments', ['course_slug' => 'http-demo']);

        $response->assertCreated();
        $response->assertHeader('X-Correlation-ID', 'CORR-HTTP-001');
        $this->assertDatabaseHas('solicitud_audits', [
            'solicitud_id' => $response->json('data.id'),
            'correlation_id' => 'CORR-HTTP-001',
        ]);
    }
}
