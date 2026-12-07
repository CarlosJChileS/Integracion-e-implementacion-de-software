from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, Preformatted, Image, KeepTogether
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.enums import TA_CENTER
import html

ROOT = Path(r'C:\Users\carlo\Music\Practicas Integracion\Integracion-e-implementacion-de-software')
BASE = ROOT/'4.4'
EVID = BASE/'evidencias'
ASSETS = ROOT/'3.4'/'assets'
OUT = BASE/'Evidencias_Practica_4_4_Carlos_Chile.pdf'
pdfmetrics.registerFont(TTFont('Arial','C:/Windows/Fonts/arial.ttf'))
pdfmetrics.registerFont(TTFont('Arial-Bold','C:/Windows/Fonts/arialbd.ttf'))
pdfmetrics.registerFont(TTFont('Arial-Italic','C:/Windows/Fonts/ariali.ttf'))
pdfmetrics.registerFontFamily('Arial',normal='Arial',bold='Arial-Bold',italic='Arial-Italic',boldItalic='Arial-Bold')
black=colors.black; ink=colors.black; muted=colors.black; pale=colors.white
navy=black; green=black
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='H1x',fontName='Arial-Bold',fontSize=18,leading=22,textColor=black,spaceAfter=8))
styles.add(ParagraphStyle(name='H2x',fontName='Arial-Bold',fontSize=12,leading=15,textColor=black,spaceBefore=7,spaceAfter=5))
styles.add(ParagraphStyle(name='Bodyx',fontName='Arial',fontSize=10.2,leading=14,textColor=black,spaceAfter=7))
styles.add(ParagraphStyle(name='Smallx',fontName='Arial',fontSize=8.5,leading=11,textColor=black))
styles.add(ParagraphStyle(name='Tinyx',fontName='Arial',fontSize=7.5,leading=9.5,textColor=black))
styles.add(ParagraphStyle(name='Codex',fontName='Courier',fontSize=8.1,leading=11,backColor=colors.white,textColor=colors.black,borderPadding=6,spaceAfter=7))
styles.add(ParagraphStyle(name='CenterCover',fontName='Arial-Bold',fontSize=12,leading=15,textColor=ink,alignment=TA_CENTER))
styles.add(ParagraphStyle(name='TableHeadx',fontName='Arial-Bold',fontSize=8.5,leading=11,textColor=colors.white))
def P(t,st='Bodyx'): return Paragraph(t,styles[st])
def code(t): return Preformatted(t,styles['Codex'])
def table(rows,widths,fontsize='Smallx'):
    cooked=[]
    for row_index,row in enumerate(rows):
        style='TableHeadx' if row_index == 0 else fontsize
        cooked.append([x if isinstance(x,Paragraph) else P(str(x),style) for x in row])
    t=Table(cooked,colWidths=widths,repeatRows=1,hAlign='LEFT')
    t.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(-1,0),colors.black),('TEXTCOLOR',(0,0),(-1,0),colors.white),('FONTNAME',(0,0),(-1,0),'Arial-Bold'),
        ('GRID',(0,0),(-1,-1),.55,colors.black),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.white]),
        ('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),4),('RIGHTPADDING',(0,0),(-1,-1),4),
        ('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),
    ])); return t
def footer(c,d):
    c.saveState(); c.setStrokeColor(colors.black); c.line(18*mm,14*mm,192*mm,14*mm); c.setFont('Arial',7.5); c.setFillColor(black); c.drawString(18*mm,9*mm,'IS-803 · Práctica 4.4 · Carlos Chile'); c.drawRightString(192*mm,9*mm,str(d.page)); c.restoreState()
def cover(c,d):
    c.saveState(); w,h=A4; c.setLineWidth(4)
    c.setStrokeColor(navy); c.line(10*mm,h-10*mm,68*mm,h-10*mm); c.line(10*mm,h-10*mm,10*mm,h-75*mm); c.line(10*mm,h-45*mm,52*mm,h-45*mm)
    c.setStrokeColor(green); c.line(w-68*mm,h-10*mm,w-10*mm,h-10*mm); c.line(w-10*mm,h-10*mm,w-10*mm,h-75*mm); c.line(w-52*mm,h-45*mm,w-10*mm,h-45*mm)
    c.line(10*mm,10*mm,68*mm,10*mm); c.line(10*mm,10*mm,10*mm,75*mm); c.line(10*mm,45*mm,52*mm,45*mm)
    c.setStrokeColor(navy); c.line(w-68*mm,10*mm,w-10*mm,10*mm); c.line(w-10*mm,10*mm,w-10*mm,75*mm); c.line(w-52*mm,45*mm,w-10*mm,45*mm)
    c.drawImage(str(ASSETS/'uleam-emblem.png'),16*mm,h-81*mm,width=29*mm,height=28*mm,mask='auto')
    c.setFillColor(ink); c.setFont('Arial-Bold',18); c.drawCentredString(w/2,h-35*mm,'Universidad Laica Eloy Alfaro de Manabí'); c.setFont('Arial-Bold',14); c.drawCentredString(w/2,h-45*mm,'Facultad Ciencias de la Vida y Tecnología'); c.setFont('Arial-Bold',13); c.drawCentredString(w/2,h-55*mm,'Carrera: Ingeniería de Software')
    y=h-75*mm
    def label(k,v):
        nonlocal y; c.setFont('Arial-Bold',12); c.drawCentredString(w/2,y,k); y-=8*mm; c.setFont('Arial',12); c.drawCentredString(w/2,y,v); y-=11*mm
    label('Tema:','Práctica 4.4 — Estabilidad operativa y observabilidad')
    label('Integrante:','Carlos Chile')
    label('Docente:','Ing. Junior José Zamora Mendoza')
    label('Asignatura:','Integración e Implementación de Software')
    label('Paralelo:','Octavo / A')
    c.restoreState()

def page_background(c,d):
    c.saveState(); w,h=A4
    c.setLineWidth(2.2); c.setStrokeColor(navy)
    c.line(10*mm,h-10*mm,30*mm,h-10*mm); c.line(10*mm,h-10*mm,10*mm,h-27*mm)
    c.line(w-30*mm,h-10*mm,w-10*mm,h-10*mm); c.line(w-10*mm,h-10*mm,w-10*mm,h-27*mm)
    c.setStrokeColor(green)
    c.line(10*mm,10*mm,30*mm,10*mm); c.line(10*mm,10*mm,10*mm,27*mm)
    c.line(w-30*mm,10*mm,w-10*mm,10*mm); c.line(w-10*mm,10*mm,w-10*mm,27*mm)
    c.restoreState()

story=[PageBreak(),
P('ARQUITECTURA Y CONFIGURACIÓN','H1x'),
P('Objetivo: diferenciar liveness y readiness con la base PostgreSQL detenida y restaurada, y medir la continuidad del servicio cuando NGINX pierde una de sus dos réplicas Laravel. Cada respuesta incluye una instancia y un ID de correlación que también aparece en los registros.','Bodyx'),
table([
 ['Flujo del laboratorio','Red y puertos'],
 [P('Cliente PowerShell / curl.exe → <b>NGINX</b> → <b>api-8001</b> o <b>api-8002</b> → <b>PostgreSQL</b>','Bodyx'),P('API: 8000 interno; host 8001 y 8002.<br/>NGINX: host 18090 → 8080.<br/>PostgreSQL: 5432 solo en red bridge; sin puerto publicado.','Bodyx')]
],[88*mm,87*mm]),
P('Endpoints y comportamiento','H2x'),
table([
 ['Ruta','Comprobación','Respuesta observada'],
 ['/api/health','Proceso Laravel vivo; no consulta PostgreSQL.','200 aun con DB detenida. Incluye `status`, `instance_id`, `correlation_id`.'],
 ['/api/ready','PDO ejecuta `SELECT 1` con límite de conexión de 2 s.','200 si DB responde; 503 genérico si no. Sin datos de conexión en la respuesta.']
],[31*mm,66*mm,78*mm]),
P('Configuración clave','H2x'),
code("# Compose: dos réplicas de la misma imagen, cada una identificada\napi1: INSTANCE_ID=api-8001  ports: 127.0.0.1:8001:8000\napi2: INSTANCE_ID=api-8002  ports: 127.0.0.1:8002:8000\n# NGINX upstream round-robin: api1:8000 + api2:8000\n# Liveness Docker: GET /api/health; PostgreSQL no publica 5432\nproxy_connect_timeout 1s; proxy_read_timeout 8s; proxy_next_upstream_tries 2;\nproxy_next_upstream error timeout http_502 http_504; # no reintenta 503"),
P('El middleware valida o genera `X-Correlation-ID`; la respuesta y el log Laravel comparten ese valor. NGINX registra también upstream, status y duración. `nginx -t` terminó con “syntax is ok” y “test is successful”.','Bodyx'),
P('Archivos principales: `4.4/compose.yaml`, `4.4/nginx/default.conf` y el proyecto autónomo `4.4/proyecto/` (Dockerfile, rutas, controladores, middleware y probe PDO). Compose carga `.env` solo en runtime; `.env` y credenciales quedan excluidos de Git, contexto e informe.','Smallx'),
PageBreak(),
P('PRUEBAS Y RESULTADOS','H1x'),
P('Prueba local previa: `/api/health` 200 y `/api/ready` 200. Luego el proxy recibió seis consultas por escenario normal y de base detenida/restaurada. Los registros Laravel/NGINX se buscaron por los mismos IDs.','Bodyx'),
table([
 ['Escenario','HTTP / tiempo','Instancias que respondieron','Evidencia'],
 ['Normal: 3 health + 3 ready','6 × 200; health 0,009–0,017 s; ready 0,015–0,033 s.','api-8001 atendió las seis primeras consultas.','`normal-health-1` … `normal-ready-3` en respuestas y logs.'],
 ['Balanceo normal: 10 health','10 × 200.','api-8001: 6; api-8002: 4.','IDs `balance-before-1..10`; ambos IDs de instancia observados.'],
 ['PostgreSQL detenido: 3 por ruta','health: 3 × 200, 0,008–0,011 s.<br/>ready: 3 × 503, 3,97–3,99 s.','Health: ambas réplicas.<br/>Ready: api-8001 y api-8002.','Correlaciones `db-down-health-*` / `db-down-ready-*`; logs HTTP 503.'],
 ['PostgreSQL restaurado: 3 por ruta','6 × 200; ready 0,014–0,016 s.','Ambas réplicas atendieron health y ready.','`db-restored-*`; ready volvió a `true`.'],
 ['api-8002 detenida','200 a través del proxy.','api-8001 (instancia sobreviviente).','`balance-api2-down-1`; NGINX registra upstream disponible.'],
 ['api-8002 restaurada','10 × 200; reparto 5/5.','api-8001: 5; api-8002: 5.','IDs `balance-restored-1..10`; healthcheck `healthy`.']
],[37*mm,49*mm,41*mm,48*mm]),
P('La correlación permite buscar una solicitud de extremo a extremo: por ejemplo, `db-down-ready-1` aparece en la respuesta, el log Laravel de `api-8001` y el access log NGINX con `status=503` y `upstream_status=503`. La tabla resume evidencia completa guardada en `4.4/evidencias/`.','Bodyx'),
P('Comandos ejecutados','H2x'),
code("php artisan serve --host=127.0.0.1 --port=8000\ncurl.exe -i http://127.0.0.1:8000/api/health\ndocker compose up -d --build --wait\ndocker compose exec -T nginx nginx -t\n# 3 GET por ruta y estado; cada una lleva X-Correlation-ID único\ndocker compose stop database   # health 200, ready 503\ndocker compose up -d --wait database   # ready vuelve a 200\n# 10 GET al proxy; parar api2, verificar, iniciar y esperar healthy"),
PageBreak(),
P('INTERPRETACIÓN Y VERIFICACIÓN','H1x'),
P('Fallo de la base: la API seguía viva, por eso `/api/health` conservó HTTP 200. La API no estaba lista para operaciones dependientes de PostgreSQL, por eso `/api/ready` devolvió 503 en cerca de cuatro segundos. Tras encender la DB, `SELECT 1` volvió a funcionar y readiness dio 200. El JSON 503 no filtró excepción, host ni contraseña.','Bodyx'),
P('Fallo de réplica: al parar `api-8002`, NGINX continuó entregando HTTP 200 desde `api-8001`. Tras iniciar `api-8002`, se esperó el healthcheck `healthy`; las diez llamadas siguientes llegaron a ambas instancias. El código final 200 puede ocultar un intento upstream fallido si NGINX reintenta un error de transporte. Por eso la evidencia incluye `$upstream_addr` y `$upstream_status`, no solo el status del cliente.','Bodyx'),
P('Ajuste observado','H2x'),
P('La primera versión de readiness usaba el conector Laravel: al apagar PostgreSQL, su ciclo de reintentos tardaba unos 16 s y excedía el timeout NGINX, produciendo 504. Se cambió el probe PostgreSQL a PDO directo con `connect_timeout=2`; además, el healthcheck del contenedor comprueba liveness y NGINX no reintenta 503 porque ambas réplicas comparten la misma DB. En la medición final, los 503 llegaron antes de 4 s y no hubo 504.','Bodyx'),
P('Decisiones y límites','H2x'),
P('El lote inicial de diez llamadas dio 6/4 y el lote de recuperación 5/5; round-robin distribuye solicitudes, pero una muestra pequeña no garantiza alternancia absoluta. NGINX reintenta de forma acotada fallos de transporte hasta dos intentos; el laboratorio solo envía GET. Repetir POST sin idempotencia podría duplicar efectos. PostgreSQL permanece en red bridge sin puerto del host, como se comprueba en `docker compose ps`.','Bodyx'),
P('La prueba cubre contenedores y proxy en un solo equipo: confirma continuidad ante la pérdida de una instancia y diferencia salud de disponibilidad de dependencia. No demuestra tolerancia a fallo del anfitrión, alta disponibilidad multi-nodo ni capacidad para producción.','Bodyx'),
P('Verificación de código','H2x'),
P('Pruebas dirigidas: `ReadinessDatabaseProbeTest` 1/1; `OperationalHealthTest` 4/4; `HealthEndpointTest` 1/1. Pint pasó para los archivos modificados; la imagen se reconstruyó y `nginx -t` aprobó. El 7 de diciembre se revalidó la copia autónoma: health 200 / ready 503 con la DB detenida, ready 200 al restaurarla y continuidad por api-8001 con api-8002 detenida. El Dockerfile construye solo desde `4.4/proyecto/`; las instrucciones y evidencias ampliadas están en `4.4/README.md` y `4.4/evidencias/`. Los primeros intentos diagnósticos están separados bajo `diagnostico-inicial/`.','Bodyx'),
]

doc=SimpleDocTemplate(str(OUT),pagesize=A4,rightMargin=18*mm,leftMargin=18*mm,topMargin=15*mm,bottomMargin=18*mm,title='Práctica 4.4 — Estabilidad operativa y observabilidad',author='Carlos Chile')
doc.build(story,onFirstPage=cover,onLaterPages=lambda c,d: (page_background(c,d),footer(c,d)))
print(OUT, OUT.stat().st_size)
