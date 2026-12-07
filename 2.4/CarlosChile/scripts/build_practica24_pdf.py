from pathlib import Path
import json, html
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Preformatted, Spacer, Table, TableStyle, PageBreak, KeepTogether

root = Path.cwd()
base = root / '2.4' / 'CarlosChile'
out = base / 'Entrega_Practica_2_4_Carlos_Chile.pdf'
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name='Title2', parent=styles['Title'], fontName='Helvetica-Bold', fontSize=20, leading=25, textColor=colors.HexColor('#15324b'), alignment=TA_CENTER, spaceAfter=8))
styles.add(ParagraphStyle(name='Sub', parent=styles['Normal'], fontSize=10, leading=14, alignment=TA_CENTER, textColor=colors.HexColor('#516779'), spaceAfter=16))
styles.add(ParagraphStyle(name='H2x', parent=styles['Heading2'], fontSize=12.5, leading=15, textColor=colors.HexColor('#176b58'), spaceBefore=8, spaceAfter=4))
styles.add(ParagraphStyle(name='Bodyx', parent=styles['BodyText'], fontSize=8.7, leading=12.3, spaceAfter=4))
styles.add(ParagraphStyle(name='Smallx', parent=styles['BodyText'], fontSize=7.5, leading=10))
styles.add(ParagraphStyle(name='Jsonx', parent=styles['Code'], fontName='Courier', fontSize=6.8, leading=8.0, leftIndent=7, rightIndent=4, backColor=colors.HexColor('#f3f6f8'), borderColor=colors.HexColor('#e1e8ed'), borderWidth=.4, borderPadding=7, spaceAfter=7))

def para(text, style='Bodyx'):
    text = html.escape(text).replace('`','')
    return Paragraph(text, styles[style])

def header_footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor('#d6e0e8'))
    canvas.line(0.65*inch, 0.55*inch, 7.85*inch, 0.55*inch)
    canvas.setFont('Helvetica', 7)
    canvas.setFillColor(colors.HexColor('#617384'))
    canvas.drawString(0.68*inch, 0.37*inch, 'IS-803 · Práctica individual 2.4 · Sin credenciales')
    canvas.drawRightString(7.82*inch, 0.37*inch, f'{doc.page}')
    canvas.restoreState()

def draw_cover(canvas, doc):
    canvas.saveState()
    canvas.drawImage(str(base/'assets/cover-background.png'), 0, 0, width=letter[0], height=letter[1])
    canvas.setFillColor(colors.white)
    canvas.rect(0, 530, letter[0], 82, stroke=0, fill=1)
    canvas.drawImage(str(base/'assets/cover-emblem.png'), 36.8, 574, width=115.2, height=114, mask='auto')
    canvas.setFillColor(colors.HexColor('#303b40'))
    canvas.setFont('Helvetica-Bold', 18)
    canvas.drawCentredString(letter[0]/2, 582.6, 'Práctica 2.4 –')
    canvas.drawCentredString(letter[0]/2, 551.5, 'Seguridad de la información en tránsito')
    canvas.restoreState()

story = [PageBreak()]
story += [para('Propósito y alcance', 'H2x'), para('Se protegió el endpoint GET /api/resumen-solicitud/{solicitudId} con autenticación Laravel Sanctum y autorización por ability practica24:summary:read. El middleware detiene solicitudes anónimas con HTTP 401 y tokens válidos sin el permiso con HTTP 403 antes de contactar a los servicios de usuarios y estados. El CRUD de inscripciones conserva auth:sanctum y filtra recursos por el propietario autenticado; los recursos ajenos responden 404 para evitar revelar su existencia.')]
story += [para('Matriz de acceso', 'H2x')]
rows = [['Endpoint', 'Método', 'Público', 'Usuario autenticado', 'Permiso / resultado']]
for row in [
    ['/api/enrollments', 'GET', 'No', 'Solo propias', '401 sin token'],
    ['/api/enrollments', 'POST', 'No', 'Crea para sí mismo', '401 sin token'],
    ['/api/enrollments/{id}', 'GET/PATCH/DELETE', 'No', 'Solo recurso propio', '401 o 404 si ajeno'],
    ['/api/integrations/enrollments/normalize', 'POST', 'No', 'Sí', '401 sin token'],
    ['/api/resumen-solicitud/{id}', 'GET', 'No', 'No basta autenticarse', 'Ability practica24:summary:read; 401/403'],
]:
    rows.append([Paragraph(html.escape(x), styles['Smallx']) for x in row])
t=Table(rows, colWidths=[1.48*inch,1.05*inch,.55*inch,1.55*inch,2.45*inch], repeatRows=1)
t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#15324b')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),('FONTSIZE',(0,0),(-1,0),7.5),('GRID',(0,0),(-1,-1),.35,colors.HexColor('#ccd6df')),('VALIGN',(0,0),(-1,-1),'TOP'),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f3f7f9')]),('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]))
story += [t, para('Gestión de credenciales y configuración', 'H2x'), para('Sanctum almacena el hash del token en personal_access_tokens; el valor de texto plano solo se entrega al crearlo. El comando php artisan practica24:prepare-demo genera dos tokens de laboratorio con abilities separadas y los guarda en storage/app/private/practica24-demo.local.json, excluido de Git. El archivo .env también está ignorado y no rastreado; APP_DEBUG=false en .env.example. Variables documentadas: APP_KEY, APP_ENV, APP_DEBUG, APP_URL, DB_CONNECTION, DB_HOST, DB_PORT, DB_DATABASE, DB_USERNAME, DB_PASSWORD, PRACTICA33_USERS_URL y PRACTICA33_STATES_URL. No se incluyen sus valores secretos.')]
story += [para('Transporte y TLS', 'H2x'), para('La validación se realizó en localhost mediante HTTP y no cifra el tráfico. En despliegue, la API debe publicarse detrás de un proxy inverso con certificado TLS vigente, redirección de HTTP a HTTPS y APP_URL HTTPS; los servicios upstream deben usar HTTPS fuera de una red de confianza. No se verificó despliegue TLS en esta práctica.')]
results=[]
for case in ['P1','P2','P3','P4']:
    data=json.loads((base/'evidencias'/f'local-http-{case}.json').read_text(encoding='utf-8-sig'))
    results.append([case, str(data['http_status']), data['path'], '[REDACTED]' if data['authorization_header'] else 'Sin header'])
story += [PageBreak(), para('Evidencias de acceso', 'H2x'), para('Respuestas HTTP observadas en el servidor Laravel local con base SQLite de laboratorio y servicios simulados de la práctica 3.3. Los headers Authorization están redactados; los archivos JSON asociados conservan los cuerpos de respuesta observados.')]
rows=[['Caso','HTTP','Ruta','Autorización']] + results
t=Table(rows, colWidths=[.65*inch,.65*inch,3.3*inch,2.5*inch], repeatRows=1)
t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#15324b')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),('GRID',(0,0),(-1,-1),.4,colors.HexColor('#ccd6df')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f3f7f9')]),('FONTSIZE',(0,0),(-1,-1),8),('PADDING',(0,0),(-1,-1),6)]))
story += [t, Spacer(1,8)]
for case in ['P1','P2','P3','P4']:
    data=json.loads((base/'evidencias'/f'local-http-{case}.json').read_text(encoding='utf-8-sig'))
    body=json.dumps(data['response'],ensure_ascii=False,indent=2)
    story.append(KeepTogether([para(f"{case} · HTTP {data['http_status']} · {data['path']}",'H2x'),para('Authorization: '+('[REDACTED]' if data['authorization_header'] else 'ausente')),Preformatted(body, styles['Jsonx'])]))
story += [para('Verificación de secretos', 'H2x'), para('P4 confirmó .env ignorado, archivo local de tokens ignorado y .env no rastreado. La colección Postman referencia authorized_token y unauthorized_token mediante variables; no contiene valores de token. La evidencia de configuración está en evidencias/local-security-check.json.'), para('Resultados automatizados', 'H2x'), para('php artisan test: 32 pruebas aprobadas, 133 aserciones. Pint --test sobre los archivos PHP modificados: aprobado. El JSON de la colección Postman se validó correctamente.'), para('Reflexión individual', 'H2x'), para('El problema era permitir que cualquier consumidor accediera al resumen agregado de dos servicios. Elegí Sanctum con autenticación y una ability de mínimo privilegio para diferenciar identidad de autorización. Comprobé el acceso permitido, el rechazo 401, el rechazo 403 para token y sesión sin ability, el aislamiento de las inscripciones por propietario y la ausencia de llamadas upstream en los casos denegados.')]
SimpleDocTemplate(str(out),pagesize=letter,rightMargin=.65*inch,leftMargin=.65*inch,topMargin=.62*inch,bottomMargin=.72*inch,title='Práctica 2.4 - Seguridad ILIA',author='Carlos Chile').build(story,onFirstPage=draw_cover,onLaterPages=header_footer)
print(out)
