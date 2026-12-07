from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,PageBreak,Table,TableStyle,Preformatted,KeepTogether
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import html
base=Path(r'C:\Users\carlo\Music\Practicas Integracion\Integracion-e-implementacion-de-software\4.1');root=base.parent;ev=base/'evidencias';assets=root/'3.4'/'assets';out=base/'Evidencias_Practica_4_1_Carlos_Chile.pdf'
for name,path in [('Arial','C:/Windows/Fonts/arial.ttf'),('Arial-Bold','C:/Windows/Fonts/arialbd.ttf')]:pdfmetrics.registerFont(TTFont(name,path))
pdfmetrics.registerFontFamily('Arial',normal='Arial',bold='Arial-Bold',italic='Arial',boldItalic='Arial-Bold')
navy=colors.HexColor('#315A6B');green=colors.HexColor('#71998C');ink=colors.HexColor('#26343C');muted=colors.HexColor('#5E7079');pale=colors.HexColor('#EEF3F5');red=colors.HexColor('#A4483F')
s=getSampleStyleSheet();s.add(ParagraphStyle(name='H1x',fontName='Arial-Bold',fontSize=18,leading=22,textColor=navy,spaceAfter=6));s.add(ParagraphStyle(name='H2x',fontName='Arial-Bold',fontSize=12,leading=15,textColor=green,spaceBefore=6,spaceAfter=4));s.add(ParagraphStyle(name='Bodyx',fontName='Arial',fontSize=8.8,leading=12,textColor=ink,spaceAfter=4));s.add(ParagraphStyle(name='Smallx',fontName='Arial',fontSize=7.2,leading=9,textColor=ink));s.add(ParagraphStyle(name='Codex',fontName='Courier',fontSize=6.5,leading=7.7,backColor=pale,borderPadding=5,spaceAfter=4))
def P(t,st='Bodyx'):return Paragraph(t,s[st])
def footer(c,d):
 c.saveState();c.setStrokeColor(colors.HexColor('#D6E0E3'));c.line(18*mm,14*mm,192*mm,14*mm);c.setFont('Arial',7);c.setFillColor(muted);c.drawString(18*mm,9*mm,'IS-803 · Práctica 4.1 · Carlos Chile');c.drawRightString(192*mm,9*mm,str(d.page));c.restoreState()
def cover(c,d):
 c.saveState();w,h=A4;c.setLineWidth(4)
 c.setStrokeColor(navy);c.line(10*mm,h-10*mm,68*mm,h-10*mm);c.line(10*mm,h-10*mm,10*mm,h-75*mm);c.line(10*mm,h-45*mm,52*mm,h-45*mm)
 c.setStrokeColor(green);c.line(w-68*mm,h-10*mm,w-10*mm,h-10*mm);c.line(w-10*mm,h-10*mm,w-10*mm,h-75*mm);c.line(w-52*mm,h-45*mm,w-10*mm,h-45*mm)
 c.line(10*mm,10*mm,68*mm,10*mm);c.line(10*mm,10*mm,10*mm,75*mm);c.line(10*mm,45*mm,52*mm,45*mm)
 c.setStrokeColor(navy);c.line(w-68*mm,10*mm,w-10*mm,10*mm);c.line(w-10*mm,10*mm,w-10*mm,75*mm);c.line(w-52*mm,45*mm,w-10*mm,45*mm)
 c.drawImage(str(assets/'uleam-emblem.png'),16*mm,h-81*mm,width=29*mm,height=28*mm,mask='auto')
 c.setFillColor(ink);c.setFont('Arial-Bold',18);c.drawCentredString(w/2,h-35*mm,'Universidad Laica Eloy Alfaro de Manabí');c.setFont('Arial-Bold',14);c.drawCentredString(w/2,h-45*mm,'Facultad Ciencias de la Vida y Tecnología');c.setFont('Arial-Bold',13);c.drawCentredString(w/2,h-55*mm,'Carrera: Ingeniería de Software')
 y=h-72*mm
 def label(k,v):
  nonlocal y;c.setFont('Arial-Bold',13);c.drawCentredString(w/2,y,k);y-=9*mm;c.setFont('Arial',13);c.drawCentredString(w/2,y,v);y-=12*mm
 label('Tema:','Práctica 4.1 — Arquitecturas de ejecución y aislamiento')
 label('Integrante:','Carlos Chile')
 label('Docente:','Ing. Junior José Zamora Mendoza')
 label('Asignatura:','Integración e Implementación de Software')
 label('Paralelo:','Octavo / A')
 c.restoreState()
def table(rows,widths):
 t=Table(rows,colWidths=widths,repeatRows=1);t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),navy),('TEXTCOLOR',(0,0),(-1,0),colors.white),('FONTNAME',(0,0),(-1,0),'Arial-Bold'),('GRID',(0,0),(-1,-1),.4,colors.HexColor('#CCD9DD')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,pale]),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]));return t
Dockerfile=(base/'Dockerfile').read_text(encoding='utf-8').strip()
local=(ev/'curl-local.txt').read_text(encoding='utf-8',errors='replace')
a=(ev/'curl-contenedor-a.txt').read_text(encoding='utf-8',errors='replace')
b=(ev/'curl-contenedor-b.txt').read_text(encoding='utf-8',errors='replace')
aftera=(ev/'curl-a-despues-stop.txt').read_text(encoding='utf-8',errors='replace')
afterb=(ev/'curl-b-despues-stop.txt').read_text(encoding='utf-8',errors='replace')
def extract_http(text):
 lines=text.splitlines();out=[]
 for line in lines:
  if line.startswith(('HTTP/','Host:','Content-Type:','Date:','X-Powered-By:','Cache-Control:','Access-Control-Allow-Origin:','{','curl:')):out.append(line)
 return '\n'.join(out)
localx=extract_http(local);ax=extract_http(a);bx=extract_http(b);aax=extract_http(aftera);bbx=extract_http(afterb)
story=[PageBreak(),P('DESARROLLO DE LA PRÁCTICA','H1x'),P('Objetivo y endpoint de salud','H2x'),P('Se agregó GET /api/health a la API Laravel. Devuelve HTTP 200 y JSON {"status":"ok"} sin consultar la base de datos. Antes del build se comprobó el endpoint local; luego se consultó la misma ruta en dos contenedores distintos.'),P('Arquitectura y puertos','H2x'),table([[P('Equipo anfitrión','Smallx'),P('Contenedor','Smallx'),P('Instancia','Smallx')],[P('127.0.0.1:8000','Smallx'),P('8000/tcp','Smallx'),P('is803-api-a','Smallx')],[P('127.0.0.1:8001','Smallx'),P('8000/tcp','Smallx'),P('is803-api-b','Smallx')]], [55*mm,55*mm,65*mm]),P('Decisión de versión PHP','H2x'),P('La guía propone php:8.3-cli. El composer.lock de este proyecto fija Symfony 8, que requiere PHP >= 8.4; Composer rechazó la instalación con 8.3. Para mantener el lock y las dependencias sin cambios, la imagen usa php:8.4-cli. La evidencia del primer fallo está en evidencias/docker-build-php83-incompatibilidad.log; el build correcto está en docker-build-php84.log.'),P('Dockerfile comentado','H2x'),Preformatted(Dockerfile,s['Codex']),PageBreak(),P('CONSTRUCCIÓN Y VARIABLES','H1x'),P('Dependencias y contexto','H2x'),P('La imagen instala Composer y dependencias de producción en el build; no depende de vendor del host. Dom, mbstring y PDO SQLite se instalan para Laravel y la base local. Composer check-platform-reqs --no-dev aprobó los requisitos con PHP 8.4. artisan serve se usa como servidor de laboratorio, no como configuración de producción.'),P('Se excluyen .env, .env.* y nombres de secretos/credenciales con el .dockerignore de la raíz. También se excluyeron vendor, bases locales, logs y las carpetas de entregas de cursos previos; el contexto transferido fue de 526 KB. Tras inspeccionar la imagen, .env no está presente.'),P('Variables y ejecución','H2x'),P('La clave APP_KEY se generó en un archivo local 4.1/.env.docker, ignorado por Git y excluido del build. Docker la recibió con --env-file al arrancar; el archivo local se retiró tras la prueba. La imagen no contiene la clave. El ejemplo no tiene credenciales reales.'),Preformatted("# Local\nphp artisan serve --host=127.0.0.1 --port=8000\ncurl.exe -i http://127.0.0.1:8000/api/health\n\n# Construcción desde la raíz del proyecto\ndocker build -f 4.1/Dockerfile -t is803-api:v1 .\n\n# Instancias separadas: distinto puerto del host, mismo puerto del contenedor\ndocker run -d --name is803-api-a --env-file 4.1/.env.docker -p 8000:8000 is803-api:v1\ndocker run -d --name is803-api-b --env-file 4.1/.env.docker -p 8001:8000 is803-api:v1",s['Codex']),P('El listado e inspección de Docker registraron los nombres y mapeos; están guardados en evidencias/contenedores-antes.txt.','Smallx'),PageBreak(),P('RESPUESTAS OBSERVADAS','H1x'),P('Antes de detener contenedores, el endpoint local y los dos mapeos contestaron HTTP 200 con el mismo JSON. Extractos de curl.exe:','Bodyx'),P('Local · antes del build','H2x'),Preformatted(localx,s['Codex']),P('Contenedor A · localhost:8000','H2x'),Preformatted(ax,s['Codex']),P('Contenedor B · localhost:8001','H2x'),Preformatted(bx,s['Codex']),PageBreak(),P('AISLAMIENTO DE INSTANCIAS','H1x'),P('Se detuvo únicamente A con docker stop is803-api-a. Después se consultaron ambos puertos: 8000 no aceptó conexión (curl exit 7) y 8001 siguió respondiendo HTTP 200. El contenedor B aparecía como Up en docker ps; A figuraba detenido.','Bodyx'),P('Puerto 8000 · instancia A detenida','H2x'),Preformatted(aax,s['Codex']),P('Puerto 8001 · instancia B aún activa','H2x'),Preformatted(bbx,s['Codex']),P('Qué demuestra la prueba','H2x'),P('Los puertos del host y los nombres de contenedor identifican dos procesos independientes que ejecutan la misma imagen. El paro de A no detuvo B; la consulta en 8001 conservó respuesta saludable. Esto demuestra aislamiento de ciclo de vida y mapeo de puertos en Docker. No constituye por sí solo una evaluación de seguridad del motor ni de aislamiento entre usuarios.'),P('Verificación del proyecto','H2x'),P('Prueba local de health: 1 prueba aprobada, 2 aserciones. Suite completa del proyecto: 45 pruebas y 188 aserciones aprobadas. La imagen is803-api:v1 se construyó correctamente. Al final se detuvieron los dos contenedores; la imagen queda disponible para repetir los comandos.','Bodyx')]
SimpleDocTemplate(str(out),pagesize=A4,rightMargin=18*mm,leftMargin=18*mm,topMargin=16*mm,bottomMargin=19*mm,title='Práctica 4.1 — Arquitecturas de ejecución y aislamiento',author='Carlos Chile').build(story,onFirstPage=cover,onLaterPages=footer)
print(out,out.stat().st_size)
