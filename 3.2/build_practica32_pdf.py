from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Flowable, Image as ReportLabImage, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from reportlab.pdfgen import canvas as pdf_canvas
from pypdf import PdfReader, PdfWriter

BASE = Path(__file__).parent
OUT = BASE / 'entrega' / 'Informe_Practica_3_2.pdf'
BODY = OUT.with_name('Informe_Practica_3_2_body_tmp.pdf')
OUT_SIZE = A4
OUT.parent.mkdir(parents=True, exist_ok=True)
P = getSampleStyleSheet()
P.add(ParagraphStyle(name='TitleX', parent=P['Title'], fontName='Helvetica-Bold', fontSize=25, leading=30, textColor=colors.HexColor('#173C3A'), alignment=TA_LEFT, spaceAfter=10))
P.add(ParagraphStyle(name='HeadX', parent=P['Heading2'], fontName='Helvetica-Bold', fontSize=15, leading=19, textColor=colors.HexColor('#173C3A'), spaceBefore=8, spaceAfter=6))
P.add(ParagraphStyle(name='BodyX', parent=P['BodyText'], fontName='Helvetica', fontSize=9.5, leading=13, textColor=colors.HexColor('#344C45'), spaceAfter=6))
P.add(ParagraphStyle(name='SmallX', parent=P['BodyText'], fontName='Helvetica', fontSize=7.4, leading=9.5, textColor=colors.HexColor('#53665F'), spaceAfter=3, wordWrap='CJK'))


def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor('#DCE3DD'))
    canvas.line(18 * mm, 14 * mm, 192 * mm, 14 * mm)
    canvas.setFont('Helvetica', 8)
    canvas.setFillColor(colors.HexColor('#65776F'))
    canvas.drawString(18 * mm, 9 * mm, 'Práctica 3.2 · Enrutamiento y filtrado')
    canvas.drawRightString(192 * mm, 9 * mm, str(doc.page + 1))
    canvas.restoreState()


story = [
    Spacer(1, 7 * mm),
    Paragraph('Patrones de enrutamiento y distribución lógica', P['TitleX']),
    Paragraph('Práctica individual 3.2 · Integración e Implementación de Software', P['BodyX']),
    Paragraph('<b>Estudiante:</b> Carlos Chile &nbsp;&nbsp; <b>Nivel / paralelo:</b> 8.º / A &nbsp;&nbsp; <b>Fecha:</b> 20 de noviembre de 2026', P['BodyX']),
    Paragraph('<b>Repositorio GitHub:</b> <link href="https://github.com/CarlosJChileS/Integracion-e-implementacion-de-software/tree/main/3.2" color="#28645a">https://github.com/CarlosJChileS/Integracion-e-implementacion-de-software/tree/main/3.2</link>', P['SmallX']),
    Paragraph('Objetivo y resultado', P['HeadX']),
    Paragraph('Implementé Content-Based Router y Message Filter en el proceso ILIA de inscripciones. El cliente produce un evento JSON; la API lo valida, filtra prioridad baja antes de enrutar, publica los eventos válidos en una cola persistente y devuelve HTTP 202 con ID de correlación. Un worker Laravel ejecuta EnrollmentService después. Los seis casos Postman verifican aceptación, destinos, filtro y validación.', P['BodyX']),
    Paragraph('Alcance de la implementación', P['HeadX']),
    Paragraph('La solución amplía la API Laravel del proyecto de aula y opera sobre SQLite usando el usuario autenticado. El productor encola un job ShouldQueue en inscripciones sobre el driver database. El worker independiente llama a los consumidores Laravel y persiste los cambios. No se configura RabbitMQ; se aprovecha la cola persistente de base de datos que ya usa el proyecto.', P['BodyX']),
    Paragraph('Contrato JSON', P['HeadX']),
    Paragraph('<font name="Courier">{ "id": "11111111-1111-4111-8111-111111111111", "type": "enrollment.created",<br/>  "priority": "normal", "data": { "course_slug": "prompting-para-docentes" } }</font>', P['SmallX']),
    Paragraph('Se exige id, type, priority y data. Los identificadores usan UUID. created requiere course_slug; updated requiere enrollment_id y course_slug; cancelled requiere enrollment_id. priority acepta baja, normal o alta. La API conserva X-Correlation-ID o genera un UUID.', P['BodyX']),
    Paragraph('Tabla de reglas', P['HeadX']),
]
rows = [
    ['Condición', 'Destino / decisión', 'Justificación'],
    ['created · prioridad normal/alta', 'inscripciones', 'Crear inscripción al curso del evento.'],
    ['Cualquier tipo · prioridad baja', 'filtrados antes del router', 'No cumple la admisión; no llega a consumidor.'],
    ['updated · prioridad normal/alta', 'actualizaciones', 'Actualizar inscripción propia.'],
    ['cancelled · prioridad normal/alta', 'cancelaciones', 'Cancelar inscripción propia.'],
    ['Tipo desconocido · normal/alta', 'no_enrutables · HTTP 202', 'Registrar para revisión sin descartarlo.'],
    ['Campo requerido ausente/inválido', 'sin destino · HTTP 422', 'Validar antes de filtrar y enrutar.'],
]
table = Table([[Paragraph(str(cell), P['SmallX']) for cell in row] for row in rows], colWidths=[49 * mm, 55 * mm, 66 * mm], repeatRows=1)
table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#173C3A')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),('GRID',(0,0),(-1,-1),0.4,colors.HexColor('#D6DED8')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#F3F5F1')]),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]))
story += [table, PageBreak(), Paragraph('Flujo y pruebas', P['HeadX']), Paragraph('El productor envía el evento a la API protegida con Sanctum. Tras validar el contrato, Message Filter detiene la prioridad baja; si pasa, Content-Based Router elige al consumidor o marca el evento como no_enrutable. Las decisiones se correlacionan y se guardan en Laravel log.', P['BodyX'])]
cases = [
    ['Caso', 'Resultado esperado', 'HTTP'],
    ['01 Creada', 'inscripciones · job recibido', '202'],
    ['02 Actualizada', 'actualizaciones · job recibido', '202'],
    ['03 Cancelada', 'cancelaciones · job recibido', '202'],
    ['04 Desconocido', 'no_enrutables · no_enrutable', '202'],
    ['05 Prioridad baja', 'filtrados · el router no se ejecuta', '200'],
    ['06 Falta course_slug', 'error data.course_slug', '422'],
]
table2 = Table([[Paragraph(str(cell), P['SmallX']) for cell in row] for row in cases], colWidths=[36 * mm, 98 * mm, 36 * mm], repeatRows=1)
table2.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#173C3A')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('GRID',(0,0),(-1,-1),0.4,colors.HexColor('#D6DED8')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#F3F5F1')]),('VALIGN',(0,0),(-1,-1),'TOP')]))
story += [table2, Spacer(1, 8), Paragraph('Evidencia de ejecución', P['HeadX']), Paragraph('Ejecuté la colección con Postman CLI 1.90.0 contra Laravel y SQLite aislada. Los seis casos y seis assertions pasaron: tres eventos válidos respondieron 202; desconocido, filtro e inválido conservaron sus resultados esperados. La cola registró tres jobs pendientes; el worker los procesó en orden y vació inscripciones. La inscripción de laboratorio terminó cancelada. No se incluyen tokens.', P['BodyX']), Paragraph('PHPUnit: 9 pruebas y 42 aserciones de eventos, incluida la acción persistente desde el job. También pasan las 14 pruebas y 63 aserciones del contrato de inscripciones.', P['BodyX']), Paragraph('Implementación', P['HeadX'])]


class MessageFlow(Flowable):
    def __init__(self):
        super().__init__()
        self.width = 170 * mm
        self.height = 82 * mm

    def draw(self):
        from reportlab.pdfbase.pdfmetrics import stringWidth

        canvas = self.canv
        canvas.setStrokeColor(colors.HexColor('#173C3A'))
        canvas.setFillColor(colors.HexColor('#F3F5F1'))

        def box(x, y, w, h, lines, fill='#F3F5F1'):
            canvas.setFillColor(colors.HexColor(fill))
            canvas.roundRect(x, y, w, h, 5, fill=1, stroke=1)
            canvas.setFillColor(colors.HexColor('#173C3A'))
            canvas.setFont('Helvetica-Bold', 8)
            for index, line in enumerate(lines):
                canvas.drawCentredString(x + w / 2, y + h / 2 + (len(lines) - 1) * 5 - index * 11, line)

        def arrow(x1, y1, x2, y2):
            canvas.setStrokeColor(colors.HexColor('#607C70'))
            canvas.setFillColor(colors.HexColor('#607C70'))
            canvas.setLineWidth(1.2)
            canvas.line(x1, y1, x2, y2)
            angle = __import__('math').atan2(y2 - y1, x2 - x1)
            for delta in (-0.45, 0.45):
                canvas.line(x2, y2, x2 - 6 * __import__('math').cos(angle + delta), y2 - 6 * __import__('math').sin(angle + delta))

        box(0, 102, 50, 32, ['Productor', 'ILIA'])
        box(58, 102, 63, 32, ['API + Auth', 'validación'])
        box(130, 102, 70, 32, ['Filtro', 'prioridad'], '#E5EFE9')
        box(209, 102, 65, 32, ['Router', 'por type'])
        box(283, 102, 80, 32, ['Cola DB', 'inscripciones'])
        box(372, 102, 70, 32, ['Worker', 'queue:work'])
        arrow(50, 118, 58, 118)
        arrow(121, 118, 130, 118)
        arrow(200, 118, 209, 118)
        box(247, 48, 68, 38, ['created', 'consumer'])
        box(322, 48, 68, 38, ['updated', 'consumer'])
        box(397, 48, 68, 38, ['cancelled', 'consumer'])
        box(132, 0, 105, 32, ['No reconocido', 'no_enrutables · 202'], '#F7EEDC')
        box(0, 0, 95, 32, ['Baja prioridad', 'filtrado; sin destino'], '#F7EEDC')
        arrow(45, 102, 45, 86)
        canvas.setStrokeColor(colors.HexColor('#607C70'))
        canvas.setLineWidth(1.2)
        arrow(274, 118, 283, 118)
        canvas.setFont('Helvetica-Bold', 7)
        canvas.setFillColor(colors.HexColor('#C36E4B'))
        canvas.drawCentredString(323, 90, '202 + correlation_id')
        arrow(363, 118, 372, 118)
        canvas.line(407, 102, 407, 94)
        canvas.line(281, 94, 431, 94)
        arrow(281, 94, 281, 86)
        arrow(356, 94, 356, 86)
        arrow(431, 94, 431, 86)
        canvas.setFont('Helvetica', 7)
        canvas.setFillColor(colors.HexColor('#53665F'))
        canvas.drawString(300, 5, 'Cada job conserva message_id y correlation_id; operación final en SQLite.')


story += [Paragraph('Implementación y flujo', P['HeadX']), Paragraph('El código individual incluye el router, el filtro, el controlador productor y ProcessEnrollmentEvent, que implementa ShouldQueue. La cola database conserva mensajes en inscripciones; el worker invoca EnrollmentEventConsumer y sus tres consumidores, que llaman a EnrollmentService. El código y las pruebas se incluyen en el ZIP. El diagrama Mermaid refleja el flujo asíncrono.', P['BodyX']), MessageFlow(), Paragraph('Conclusión individual', P['HeadX']), Paragraph('Enrutar elige destino por contenido; filtrar detiene mensajes que no superan la regla. Los válidos se procesan en la cola database y los desconocidos quedan registrados como no_enrutables. No se usa un broker externo.', P['BodyX']), PageBreak(), Paragraph('Evidencias de las pruebas', P['HeadX']), Paragraph('Las seis capturas proceden del reporte Postman CLI saneado y muestran solicitudes, respuestas JSON, códigos HTTP y trazas correlacionadas. En la secuencia se verificó que los tres eventos válidos entraron en la cola, el worker procesó creación, actualización y cancelación y la cola terminó vacía.', P['BodyX'])]
for index, label in enumerate(['Creación', 'Actualización', 'Cancelación', 'Tipo desconocido', 'Prioridad baja filtrada', 'Campo obligatorio ausente', 'Cola y consumidor'], start=1):
    if index > 1:
        story.append(PageBreak())
    story.append(Paragraph(f'Caso {index:02d} · {label}', P['HeadX']))
    image_name = '07-cola-worker.png' if index == 7 else f'{index:02d}-captura.png'
    image_path = BASE / 'evidencias' / 'postman' / image_name
    evidence_image = ReportLabImage(str(image_path))
    evidence_image._restrictSize(155 * mm, 165 * mm)
    story.append(evidence_image)
doc = SimpleDocTemplate(str(BODY), pagesize=OUT_SIZE, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=15 * mm, bottomMargin=20 * mm, title='Práctica 3.2 patrones de enrutamiento y filtrado', author='Carlos Chile')
doc.build(story, onFirstPage=footer, onLaterPages=footer)

cover_path = BASE / 'assets' / 'Caratula_base_institucional.png'
cover_pdf = OUT.with_name('Informe_Practica_3_2_cover_tmp.pdf')
cover_canvas = pdf_canvas.Canvas(str(cover_pdf), pagesize=OUT_SIZE)
page_width, page_height = OUT_SIZE
cover_canvas.drawImage(str(cover_path), 0, 0, width=page_width, height=page_height)
cover_canvas.setFillColor(colors.HexColor('#29353A'))
cover_canvas.setFont('Helvetica-Bold', 17)
cover_canvas.drawCentredString(page_width / 2, page_height - 205, 'Práctica 3.2')
cover_canvas.setFont('Helvetica-Bold', 19)
cover_canvas.drawCentredString(page_width / 2, page_height - 232, 'Patrones de enrutamiento y distribución')
cover_canvas.drawCentredString(page_width / 2, page_height - 255, 'lógica')

cover_canvas.save()

writer = PdfWriter()
for source in (cover_pdf, BODY):
    for page in PdfReader(str(source)).pages:
        writer.add_page(page)
with OUT.open('wb') as result:
    writer.write(result)
BODY.unlink()
cover_pdf.unlink()
print(OUT)
