from pathlib import Path
import json

from PIL import Image
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Image as PDFImage
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

BASE = Path(__file__).parent
EVIDENCE = BASE / 'evidencias'
OUT = EVIDENCE / 'Informe_Practica_3_1_Asincrona.pdf'
P = getSampleStyleSheet()
METRICS = json.loads((Path(__file__).parent / 'evidencias/queue-state.json').read_text(encoding='utf-8'))
BENCHMARK = json.loads((Path(__file__).parent / 'evidencias/benchmark-data.json').read_text(encoding='utf-8'))
RUN = json.loads((Path(__file__).parent / 'evidencias/postman-run.json').read_text(encoding='utf-8'))
VALID_MS = [item.get('responseTime', 0) for item in RUN['run']['executions'][:3]]
ASYNC_MS = sum(VALID_MS) / len(VALID_MS)
WORKER_MS = sum(job['duration_ms'] for job in METRICS['worker_jobs']) / len(METRICS['worker_jobs'])
P.add(ParagraphStyle(name='Title31', parent=P['Title'], fontName='Helvetica-Bold', fontSize=24, leading=29, textColor=colors.HexColor('#173C3A'), alignment=TA_LEFT, spaceAfter=9))
P.add(ParagraphStyle(name='Heading31', parent=P['Heading2'], fontName='Helvetica-Bold', fontSize=14, leading=18, textColor=colors.HexColor('#173C3A'), spaceBefore=8, spaceAfter=5))
P.add(ParagraphStyle(name='Body31', parent=P['BodyText'], fontName='Helvetica', fontSize=9.3, leading=12.5, textColor=colors.HexColor('#344C45'), spaceAfter=5))
P.add(ParagraphStyle(name='Small31', parent=P['BodyText'], fontName='Helvetica', fontSize=7.5, leading=9.5, textColor=colors.HexColor('#53665F'), spaceAfter=3, wordWrap='CJK'))


def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor('#DCE3DD'))
    canvas.line(18 * mm, 14 * mm, 192 * mm, 14 * mm)
    canvas.setFont('Helvetica', 8)
    canvas.setFillColor(colors.HexColor('#65776F'))
    canvas.drawString(18 * mm, 9 * mm, 'Práctica 3.1 · Comunicación asíncrona · ILIA')
    canvas.drawRightString(192 * mm, 9 * mm, str(doc.page))
    canvas.restoreState()


def screenshot(story, filename, caption, max_width=166):
    path = EVIDENCE / filename
    if path.exists():
        img = Image.open(path)
        width = max_width * mm
        story.append(PDFImage(str(path), width=width, height=width * img.height / img.width))
        story.append(Paragraph(caption, P['Small31']))


EVIDENCE.mkdir(parents=True, exist_ok=True)
doc = SimpleDocTemplate(str(OUT), pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=15 * mm, bottomMargin=20 * mm, title='Práctica 3.1 infraestructura de comunicación asíncrona ILIA')
story = [
    Spacer(1, 7 * mm),
    Paragraph('Infraestructura de comunicación asíncrona', P['Title31']),
    Paragraph('Práctica individual 3.1 · Integración e Implementación de Software · IS-803', P['Body31']),
    Paragraph('<b>Estudiante:</b> Carlos Chile &nbsp; <b>Nivel / paralelo:</b> 8.º / A &nbsp; <b>Proyecto de aula:</b> ILIA', P['Body31']),
    Paragraph('Objetivo y proceso seleccionado', P['Heading31']),
    Paragraph('Separa el ingreso de eventos de inscripción del trabajo de crear, actualizar o cancelar una inscripción. El productor Laravel acepta el evento sin esperar a la persistencia final; la cola de base de datos conserva el trabajo y un worker independiente lo procesa. El proyecto usa SQLite únicamente para el entorno local de laboratorio.', P['Body31']),
    Paragraph('Componentes y correlación', P['Heading31']),
    Paragraph('El productor es POST /api/enrollment-events, autenticado con Sanctum. Valida el contrato ILIA, aplica filtro y router, genera message_id, conserva o genera correlation_id y encola ProcessEnrollmentEvent en inscripciones. Devuelve 202 Accepted. El consumidor es php artisan queue:work sobre database; ejecuta EnrollmentEventConsumer y registra éxito o error en laravel.log. Laravel confirma el trabajo al terminar y lo reintenta hasta tres veces ante excepciones.', P['Body31']),
    Paragraph('message_id identifica un mensaje concreto. id identifica el evento de dominio; correlation_id enlaza la aceptación y el procesamiento final a través de logs del productor, cola y consumidor. El mismo valor se devuelve en X-Correlation-ID y el JSON.', P['Body31']),
    Paragraph('Flujo de comunicación', P['Heading31']),
]
screenshot(story, 'diagrama-flujo.png', 'Figura 1. Productor → cola persistente → consumidor; correlation_id acompaña el trabajo.', 168)
story += [
    Paragraph('Pruebas obligatorias y resultados', P['Heading31']),
]
rows = [
    ['Escenario', 'Ejecución y resultado', 'Evidencia'],
    ['Válidos (3)', '3 eventos recibidos con HTTP 202 y cursos ficticios distintos; el worker los procesó tras reanudarse.', 'Postman 01–03; logs'],
    ['Consumidor detenido', 'API aceptó los 3 mensajes válidos y jobs conservó 3 pendientes. Al reanudar el worker, procesó los tres y la cola quedó en 0.', 'Postman 03; cola antes/después'],
    ['Inválido', 'Falta data.course_slug: HTTP 422; no se publica el job.', 'Postman 04'],
    ['Correlación', 'async-31-offline aparece con el mismo message_id en productor, inicio y finalización del consumidor.', 'Traza del servidor'],
]
table = Table([[Paragraph(str(cell), P['Small31']) for cell in row] for row in rows], colWidths=[31 * mm, 101 * mm, 39 * mm], repeatRows=1)
table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#173C3A')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('GRID',(0,0),(-1,-1),0.4,colors.HexColor('#D6DED8')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#F3F5F1')]),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)]))
story += [table, Paragraph('Comparación síncrona y asíncrona', P['Heading31'])]
compare = [
    ['Aspecto', 'Síncrona', 'Asíncrona'],
    ['Respuesta inicial', 'Después de terminar la operación de inscripción.', '202 después de validar y encolar.'],
    ['Dependencia', 'El consumidor y operación ejecutan dentro de la petición.', 'El worker es independiente; jobs persiste mientras se detiene.'],
    ['Indisponibilidad', 'Error o espera bloquea/afecta la respuesta.', 'El productor puede aceptar y el mensaje queda pendiente.'],
    ['Trazabilidad', 'Correlación limitada al intercambio HTTP.', 'correlation_id se registra en productor y consumidor; message_id distingue el job.'],
]
table2 = Table([[Paragraph(str(cell), P['Small31']) for cell in row] for row in compare], colWidths=[32 * mm, 69 * mm, 70 * mm], repeatRows=1)
table2.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#173C3A')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('GRID',(0,0),(-1,-1),0.4,colors.HexColor('#D6DED8')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#F3F5F1')]),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)]))
story += [table2, Spacer(1, 5), Paragraph(f"La acción síncrona ejecutó y persistió la misma operación en {BENCHMARK['sync_ms']:.2f} ms. La petición asíncrona recibió HTTP 202 en un promedio de {ASYNC_MS:.2f} ms para tres mensajes mientras el worker estaba detenido; los tres jobs tardaron en promedio {WORKER_MS:.2f} ms cada uno al reanudarlo. La latencia HTTP incluye transporte y validación locales y no es una prueba de carga.", P['Body31']), Paragraph('Dificultad y resolución', P['Heading31']), Paragraph('El endpoint anterior ejecutaba el consumidor dentro de la petición. Se trasladó a un job ShouldQueue sobre la cola persistente database de Laravel. API y worker debían compartir la ruta SQLite; al detener el worker se verificaron 3 mensajes pendientes y 0 tras procesarlos. La guía menciona RabbitMQ como ejemplo; este laboratorio usa el driver de base de datos disponible y no un broker externo.', P['Body31']), Paragraph('Verificación automatizada', P['Heading31']), Paragraph('Postman CLI: 4/4 requests y assertions. PHPUnit: 9 pruebas / 42 aserciones de eventos (incluida la persistencia desde el job) y 14 / 63 del contrato. El worker procesó y persistió las inscripciones.', P['Body31']), PageBreak(), Paragraph('Evidencias Postman, cola y correlación', P['Heading31'])]
for fname, caption in [
    ('postman-01.png', 'Figura 2. Evento válido 1: aceptación 202 y correlation_id async-31-01.'),
    ('postman-02.png', 'Figura 3. Evento válido 2: aceptación 202 y correlation_id async-31-02.'),
    ('postman-03.png', 'Figura 4. Postman acepta el tercer evento con el consumidor detenido.'),
    ('postman-04.png', 'Figura 5. Mensaje incompleto rechazado con HTTP 422.'),
    ('cola-pendiente.png', 'Figura 6. Monitor Laravel demuestra 3 jobs pendientes en inscripciones.'),
    ('cola-reanudada.png', 'Figura 7. Worker procesa los tres jobs y la cola queda vacía.'),
    ('traza-correlacion.png', 'Figura 8. El correlation_id async-31-offline enlaza productor y consumidor.'),
    ('comparacion-latencia.png', 'Figura 9. Comparación observada del procesamiento síncrono y asíncrono.'),
]:
    screenshot(story, fname, caption, 86)
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(f'{OUT} ({OUT.stat().st_size} bytes)')
