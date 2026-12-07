from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

root = Path(__file__).resolve().parents[3]
module = root / "2.4" / "CarlosChile"
archive = module / "Entrega_Practica_2_4_Carlos_Chile.zip"
prefix = "Entrega_Practica_2_4_Carlos_Chile"
files = [
    (module / "Entrega_Practica_2_4_Carlos_Chile.pdf", "Entrega_Practica_2_4_Carlos_Chile.pdf"),
    (module / "evidencias/Evidencias_Practica_2_4.html", "Evidencias_Practica_2_4.html"),
    (module / "evidencias/Captura_Evidencias_Practica_2_4.png", "Captura_Evidencias_Practica_2_4.png"),
    (module / "postman/Practica-2.4-Seguridad.postman_collection.json", "Coleccion_Postman_Practica_2_4.json"),
    (module / "evidencias/local-security-check.json", "Evidencia_P4_configuracion.json"),
    *((module / "evidencias" / f"local-http-P{case}.json", f"Evidencia_P{case}_respuesta.json") for case in range(1, 5)),
    (module / "scripts/Capture-Practica24Evidence.ps1", "Capturar_Evidencias_Practica_2_4.ps1"),
    (module / "scripts/Run-Practica24.ps1", "Ejecutar_Laboratorio_Practica_2_4.ps1"),
    (module / "assets/cover-background.png", "Caratula_base_institucional.png"),
    (module / "assets/cover-emblem.png", "Caratula_emblema.png"),
    (root / "app/Http/Middleware/EnsurePractica24Ability.php", "EnsurePractica24Ability.php"),
    (root / "app/Console/Commands/PreparePractica24Demo.php", "PreparePractica24Demo.php"),
    (root / "bootstrap/app.php", "bootstrap_app.php"),
    (root / "routes/api.php", "api_routes.php"),
    (root / "tests/Feature/Practica24/CarlosChile/SecurityAccessTest.php", "SecurityAccessTest.php"),
    (root / ".env.example", "env_example.txt"),
    (root / ".gitignore", "gitignore.txt"),
]
missing = [str(source) for source, _ in files if not source.is_file()]
if missing:
    raise SystemExit("Faltan archivos requeridos: " + ", ".join(missing))
with ZipFile(archive, "w", ZIP_DEFLATED) as zf:
    for source, name in files:
        zf.write(source, f"{prefix}/{name}")
    manifest = """PRÁCTICA 2.4 · CARLOS CHILE

Esta carpeta reúne todos los archivos de entrega en un solo nivel, sin subcarpetas.

ENTREGA
- Entrega_Practica_2_4_Carlos_Chile.pdf: informe con carátula institucional.
- Captura_Evidencias_Practica_2_4.png: resultados P1–P4; tokens redactados.
- Evidencias_Practica_2_4.html: versión visual imprimible de los resultados.
- Coleccion_Postman_Practica_2_4.json: colección con variables para tokens locales.
- Evidencia_P1...P4_respuesta.json y Evidencia_P4_configuracion.json: respuestas HTTP y verificación de secretos.

CÓDIGO
- EnsurePractica24Ability.php: middleware que exige token personal con ability.
- PreparePractica24Demo.php: comando para generar tokens ficticios locales.
- bootstrap_app.php y api_routes.php: registro y aplicación del middleware.
- SecurityAccessTest.php: pruebas de acceso autorizado, no autorizado y sesión.
- env_example.txt y gitignore.txt: plantilla y exclusiones de secretos.

Los tokens, el archivo .env y la base SQLite no están incluidos.
"""
    zf.writestr(f"{prefix}/README_ENTREGA.txt", manifest)
print(archive)
