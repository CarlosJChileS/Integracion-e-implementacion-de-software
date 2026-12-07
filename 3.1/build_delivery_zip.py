from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


ROOT = Path(__file__).resolve().parent.parent
BASE = Path(__file__).resolve().parent
TARGET = BASE / 'Practica_3_1_Carlos_Chile.zip'
FILES = [
    (BASE / 'README_ASINCRONA.md', 'Practica_3_1/README_ASINCRONA.md'),
    (BASE / 'postman/Practica-3.1-Asincrona-ILIA.postman_collection.json', 'Practica_3_1/postman/Practica-3.1-Asincrona-ILIA.postman_collection.json'),
    (BASE / 'docs/flujo-asincrono.mmd', 'Practica_3_1/docs/flujo-asincrono.mmd'),
    (BASE / 'evidencias/Informe_Practica_3_1_Asincrona.pdf', 'Practica_3_1/evidencias/Informe_Practica_3_1_Asincrona.pdf'),
    (BASE / 'evidencias/resumen-pruebas.json', 'Practica_3_1/evidencias/resumen-pruebas.json'),
    (BASE / 'evidencias/queue-state.json', 'Practica_3_1/evidencias/queue-state.json'),
    (BASE / 'evidencias/benchmark-data.json', 'Practica_3_1/evidencias/benchmark-data.json'),
    (BASE / 'evidencias/postman-run.json', 'Practica_3_1/evidencias/postman-run.json'),
    (BASE / 'build_practica31_evidence.py', 'Practica_3_1/build_practica31_evidence.py'),
    (BASE / 'build_practica31_pdf.py', 'Practica_3_1/build_practica31_pdf.py'),
    (BASE / 'build_delivery_zip.py', 'Practica_3_1/build_delivery_zip.py'),
    (ROOT / 'app/Http/Controllers/Api/EnrollmentEventController.php', 'Practica_3_1/codigo/app/Http/Controllers/Api/EnrollmentEventController.php'),
    (ROOT / 'app/Jobs/ProcessEnrollmentEvent.php', 'Practica_3_1/codigo/app/Jobs/ProcessEnrollmentEvent.php'),
    (ROOT / 'app/Services/EnrollmentEvents/EnrollmentEventConsumer.php', 'Practica_3_1/codigo/app/Services/EnrollmentEvents/EnrollmentEventConsumer.php'),
    (ROOT / 'app/Services/EnrollmentEvents/EnrollmentEventFilter.php', 'Practica_3_1/codigo/app/Services/EnrollmentEvents/EnrollmentEventFilter.php'),
    (ROOT / 'app/Services/EnrollmentEvents/EnrollmentEventRouter.php', 'Practica_3_1/codigo/app/Services/EnrollmentEvents/EnrollmentEventRouter.php'),
    (ROOT / 'app/Services/EnrollmentEvents/EnrollmentCreatedConsumer.php', 'Practica_3_1/codigo/app/Services/EnrollmentEvents/EnrollmentCreatedConsumer.php'),
    (ROOT / 'app/Services/EnrollmentEvents/EnrollmentUpdatedConsumer.php', 'Practica_3_1/codigo/app/Services/EnrollmentEvents/EnrollmentUpdatedConsumer.php'),
    (ROOT / 'app/Services/EnrollmentEvents/EnrollmentCancelledConsumer.php', 'Practica_3_1/codigo/app/Services/EnrollmentEvents/EnrollmentCancelledConsumer.php'),
    (ROOT / 'app/Services/EnrollmentService.php', 'Practica_3_1/codigo/app/Services/EnrollmentService.php'),
    (ROOT / 'app/Http/Requests/RouteEnrollmentEventRequest.php', 'Practica_3_1/codigo/app/Http/Requests/RouteEnrollmentEventRequest.php'),
    (ROOT / 'app/Console/Commands/PreparePractica31Demo.php', 'Practica_3_1/codigo/app/Console/Commands/PreparePractica31Demo.php'),
    (ROOT / 'app/Console/Commands/ResetPractica31Demo.php', 'Practica_3_1/codigo/app/Console/Commands/ResetPractica31Demo.php'),
    (ROOT / 'app/Console/Commands/BenchmarkPractica31.php', 'Practica_3_1/codigo/app/Console/Commands/BenchmarkPractica31.php'),
    (ROOT / 'routes/api.php', 'Practica_3_1/codigo/routes/api.php'),
    (ROOT / 'tests/Feature/EnrollmentEventRoutingTest.php', 'Practica_3_1/codigo/tests/Feature/EnrollmentEventRoutingTest.php'),
    (ROOT / 'composer.json', 'Practica_3_1/codigo/composer.json'),
    (ROOT / 'composer.lock', 'Practica_3_1/codigo/composer.lock'),
    (ROOT / 'artisan', 'Practica_3_1/codigo/artisan'),
    (ROOT / 'bootstrap/app.php', 'Practica_3_1/codigo/bootstrap/app.php'),
    (ROOT / 'bootstrap/providers.php', 'Practica_3_1/codigo/bootstrap/providers.php'),
    (ROOT / 'routes/console.php', 'Practica_3_1/codigo/routes/console.php'),
    (ROOT / 'config/database.php', 'Practica_3_1/codigo/config/database.php'),
    (ROOT / 'config/queue.php', 'Practica_3_1/codigo/config/queue.php'),
    (ROOT / 'config/auth.php', 'Practica_3_1/codigo/config/auth.php'),
]
with ZipFile(TARGET, 'w', ZIP_DEFLATED, compresslevel=7) as archive:
    written = set()

    def add(path, destination):
        archive_name = str(destination).replace('\\', '/')
        if archive_name not in written:
            archive.write(path, archive_name)
            written.add(archive_name)

    for path, destination in FILES:
        add(path, destination)
    evidence_names = ['diagrama-flujo.png', 'postman-01.png', 'postman-02.png', 'postman-03.png', 'postman-04.png', 'cola-pendiente.png', 'cola-reanudada.png', 'traza-correlacion.png', 'comparacion-latencia.png']
    for name in evidence_names:
        add(BASE / 'evidencias' / name, Path('Practica_3_1/evidencias') / name)
    for path in sorted((ROOT / 'database/migrations').glob('*.php')):
        add(path, Path('Practica_3_1/codigo/database/migrations') / path.name)
    for path in sorted((ROOT / 'app').rglob('*.php')):
        add(path, Path('Practica_3_1/codigo') / path.relative_to(ROOT))

print(f'{TARGET} ({TARGET.stat().st_size} bytes; package files and selected evidence)')
