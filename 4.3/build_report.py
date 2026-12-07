from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Flowable, Image, PageBreak, Paragraph, Preformatted, SimpleDocTemplate,
    Spacer, Table, TableStyle,
)

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent
OUT = BASE / "Evidencias_Practica_4_3_Carlos_Chile.pdf"
LOGO = ROOT / "3.4" / "assets" / "uleam-emblem.png"

for name, path in (
    ("Arial", "C:/Windows/Fonts/arial.ttf"),
    ("Arial-Bold", "C:/Windows/Fonts/arialbd.ttf"),
):
    pdfmetrics.registerFont(TTFont(name, path))
pdfmetrics.registerFontFamily(
    "Arial", normal="Arial", bold="Arial-Bold",
    italic="Arial", boldItalic="Arial-Bold",
)

NAVY = colors.HexColor("#315A6B")
GREEN = colors.HexColor("#71998C")
INK = colors.HexColor("#26343C")
MUTED = colors.HexColor("#5E7079")
PALE = colors.HexColor("#EDF3F4")
WHITE = colors.white

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(
    name="TitleX", fontName="Arial-Bold", fontSize=17, leading=20,
    textColor=NAVY, spaceAfter=4,
))
styles.add(ParagraphStyle(
    name="SubtitleX", fontName="Arial", fontSize=8.2, leading=10,
    textColor=MUTED, spaceAfter=5,
))
styles.add(ParagraphStyle(
    name="SectionX", fontName="Arial-Bold", fontSize=11, leading=13,
    textColor=GREEN, spaceBefore=4, spaceAfter=3,
))
styles.add(ParagraphStyle(
    name="BodyX", fontName="Arial", fontSize=8.1, leading=10.2,
    textColor=INK, spaceAfter=3,
))
styles.add(ParagraphStyle(
    name="SmallX", fontName="Arial", fontSize=6.7, leading=8,
    textColor=INK,
))
styles.add(ParagraphStyle(
    name="CodeX", fontName="Courier", fontSize=6.2, leading=7.1,
    backColor=PALE, borderPadding=4, textColor=INK,
))
styles.add(ParagraphStyle(
    name="CodeSmallX", fontName="Courier", fontSize=6.0, leading=7.0,
    backColor=PALE, borderPadding=4, textColor=INK,
))
styles.add(ParagraphStyle(
    name="CellX", fontName="Arial", fontSize=6.6, leading=8,
    textColor=INK,
))
styles.add(ParagraphStyle(
    name="CellHeadX", fontName="Arial-Bold", fontSize=6.6, leading=8,
    textColor=WHITE,
))


def para(text, style="BodyX"):
    return Paragraph(text, styles[style])


def read(relative):
    return (BASE / relative).read_text(encoding="utf-8").strip()


def table(rows, widths, font=6.6):
    result = Table(rows, colWidths=widths, repeatRows=1, hAlign="LEFT")
    result.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#C9D7DB")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, PALE]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    return result


class Topology(Flowable):
    """Diagrama dibujado en vector: redes borde/privada y flujo de solicitudes."""

    def __init__(self, width=174 * mm, height=59 * mm):
        super().__init__()
        self.width = width
        self.height = height

    def draw(self):
        c = self.canv
        sx = self.width / 500
        sy = self.height / 168
        c.saveState()
        c.scale(sx, sy)
        # Red privada interior y red de borde; el proxy conecta ambas.
        c.setFillColor(colors.HexColor("#F0F5F5"))
        c.setStrokeColor(GREEN)
        c.setLineWidth(1.2)
        c.roundRect(205, 5, 290, 155, 9, fill=1, stroke=1)
        c.setFillColor(GREEN)
        c.setFont("Arial-Bold", 9)
        c.drawString(215, 146, "RED PRIVADA (internal)")
        c.setFillColor(colors.HexColor("#F6F7F3"))
        c.setStrokeColor(NAVY)
        c.setDash(4, 3)
        c.roundRect(5, 5, 225, 155, 9, fill=1, stroke=1)
        c.setDash()
        c.setFillColor(NAVY)
        c.setFont("Arial-Bold", 9)
        c.drawString(14, 146, "RED DE BORDE")

        def box(x, y, w, h, title, detail, accent=NAVY):
            c.setFillColor(WHITE)
            c.setStrokeColor(accent)
            c.setLineWidth(1.25)
            c.roundRect(x, y, w, h, 6, fill=1, stroke=1)
            c.setFillColor(accent)
            c.setFont("Arial-Bold", 9)
            c.drawCentredString(x + w / 2, y + h - 15, title)
            c.setFillColor(INK)
            c.setFont("Arial", 7.2)
            c.drawCentredString(x + w / 2, y + 10, detail)

        def arrow(points, label, lx, ly):
            c.setStrokeColor(NAVY)
            c.setFillColor(NAVY)
            c.setLineWidth(1.25)
            path = c.beginPath()
            path.moveTo(*points[0])
            for point in points[1:]:
                path.lineTo(*point)
            c.drawPath(path)
            x1, y1 = points[-2]
            x2, y2 = points[-1]
            import math
            angle = math.atan2(y2 - y1, x2 - x1)
            size = 5
            p = c.beginPath()
            p.moveTo(x2, y2)
            p.lineTo(x2 - size * math.cos(angle - .45), y2 - size * math.sin(angle - .45))
            p.lineTo(x2 - size * math.cos(angle + .45), y2 - size * math.sin(angle + .45))
            p.close()
            c.drawPath(p, fill=1, stroke=0)
            c.setFillColor(INK)
            c.setFont("Arial", 6.6)
            c.drawCentredString(lx, ly, label)

        box(18, 76, 76, 43, "CLIENTE", "172.24.0.3")
        box(117, 76, 78, 43, "NGINX", "8088 → 8080", GREEN)
        box(334, 105, 130, 38, "LARAVEL API", "172.23.0.4 · TCP 8000")
        box(334, 57, 130, 38, "POSTGRESQL", "172.23.0.2 · TCP 5432")
        box(334, 10, 130, 38, "ARCHIVOS", "172.23.0.3 · TCP 80", GREEN)
        arrow([(94, 98), (117, 98)], "HTTP :8088", 105, 108)
        arrow([(195, 103), (253, 103), (253, 124), (334, 124)], "/api/ :8000", 280, 135)
        arrow([(195, 91), (253, 91), (253, 29), (334, 29)], "/files/ :80", 278, 40)
        arrow([(399, 105), (399, 95)], "red privada", 432, 99)
        c.restoreState()


def cover(canvas, doc):
    canvas.saveState()
    w, h = A4
    canvas.setLineWidth(4)
    canvas.setStrokeColor(NAVY)
    canvas.line(10*mm, h-10*mm, 68*mm, h-10*mm)
    canvas.line(10*mm, h-10*mm, 10*mm, h-75*mm)
    canvas.line(10*mm, h-45*mm, 52*mm, h-45*mm)
    canvas.setStrokeColor(GREEN)
    canvas.line(w-68*mm, h-10*mm, w-10*mm, h-10*mm)
    canvas.line(w-10*mm, h-10*mm, w-10*mm, h-75*mm)
    canvas.line(w-52*mm, h-45*mm, w-10*mm, h-45*mm)
    canvas.line(10*mm, 10*mm, 68*mm, 10*mm)
    canvas.line(10*mm, 10*mm, 10*mm, 75*mm)
    canvas.line(10*mm, 45*mm, 52*mm, 45*mm)
    canvas.setStrokeColor(NAVY)
    canvas.line(w-68*mm, 10*mm, w-10*mm, 10*mm)
    canvas.line(w-10*mm, 10*mm, w-10*mm, 75*mm)
    canvas.line(w-52*mm, 45*mm, w-10*mm, 45*mm)
    if LOGO.exists():
        canvas.drawImage(str(LOGO), 16*mm, h-81*mm, width=29*mm, height=28*mm, mask="auto")
    canvas.setFillColor(INK)
    canvas.setFont("Arial-Bold", 17)
    canvas.drawCentredString(w/2, h-35*mm, "Universidad Laica Eloy Alfaro de Manabí")
    canvas.setFont("Arial-Bold", 13)
    canvas.drawCentredString(w/2, h-45*mm, "Facultad Ciencias de la Vida y Tecnología")
    canvas.setFont("Arial-Bold", 12)
    canvas.drawCentredString(w/2, h-55*mm, "Carrera: Ingeniería de Software")
    y = h - 75*mm

    def label(key, value):
        nonlocal y
        canvas.setFillColor(INK)
        canvas.setFont("Arial-Bold", 12)
        canvas.drawCentredString(w/2, y, key)
        y -= 8*mm
        canvas.setFont("Arial", 11)
        canvas.drawCentredString(w/2, y, value)
        y -= 12*mm

    label("Tema:", "Práctica 4.3 — Configuraciones y aprovisionamiento de entornos")
    label("Integrante:", "Carlos Chile")
    label("Docente:", "Ing. Junior José Zamora Mendoza")
    label("Asignatura:", "Integración e Implementación de Software")
    label("Paralelo:", "Octavo / A")
    canvas.restoreState()


def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#D6E0E3"))
    canvas.line(18*mm, 14*mm, 192*mm, 14*mm)
    canvas.setFont("Arial", 7)
    canvas.setFillColor(MUTED)
    canvas.drawString(18*mm, 9*mm, "IS-803 · Práctica 4.3 · Carlos Chile")
    canvas.drawRightString(192*mm, 9*mm, str(doc.page))
    canvas.restoreState()


def main():
    story = [PageBreak()]
    story += [
        para("ARQUITECTURA DE CINCO NODOS", "TitleX"),
        para("Proyecto Laravel autónomo · Docker Compose · revalidado el 7 de diciembre de 2026", "SubtitleX"),
        para("Topología y flujo", "SectionX"),
        para("El cliente usa el único puerto publicado del anfitrión. NGINX valida la entrada y reenvía únicamente los prefijos de API y archivos. El backend, PostgreSQL y el servidor de archivos permanecen en la red privada; la base de datos no publica puerto al anfitrión.", "BodyX"),
        Topology(),
        para("Roles, nombres e interfaces observadas", "SectionX"),
        table([
            [para("Nodo", "CellHeadX"), para("Nombre / IP de esta ejecución", "CellHeadX"), para("Puerto y acceso", "CellHeadX")],
            [para("Cliente", "CellX"), para("is803-cliente · 172.24.0.3 · red borde", "CellX"), para("Consulta el proxy por HTTP", "CellX")],
            [para("Proxy inverso", "CellX"), para("is803-proxy · 172.24.0.2 borde / 172.23.0.5 privada", "CellX"), para("Host 8088 → contenedor 8080; única publicación", "CellX")],
            [para("Backend Laravel", "CellX"), para("is803-backend · 172.23.0.4 · red privada", "CellX"), para("TCP 8000, solo red privada", "CellX")],
            [para("PostgreSQL", "CellX"), para("is803-postgres · 172.23.0.2 · red privada", "CellX"), para("TCP 5432; sin publicación al host", "CellX")],
            [para("Servidor de archivos", "CellX"), para("is803-archivos · 172.23.0.3 · red privada", "CellX"), para("HTTP TCP 80; servido bajo /files/", "CellX")],
        ], [29*mm, 91*mm, 55*mm]),
        para("proyecto/Dockerfile (comentado)", "SectionX"),
        Preformatted(read("proyecto/Dockerfile"), styles["CodeX"]),
        para("Composer instala dependencias de producción desde proyecto/composer.lock. El build usa únicamente proyecto/ como contexto; esa carpeta contiene el código Laravel propio de 4.3 y excluye .env. La extensión pdo_pgsql permite la conexión Laravel/PostgreSQL. El puerto 8000 queda expuesto en la red privada; Compose no lo publica al anfitrión.", "SmallX"),
        para("Compose · puertos y redes (extracto sin credenciales)", "SectionX"),
        Preformatted(
            "services: cliente: {networks: [borde]}\n"
            "  proxy: {ports: [8088:8080], networks: [borde, privado]}\n"
            "  backend: {build: {context: ./proyecto}, expose: [8000], env_file: [.env], networks: [privado]}\n"
            "  database: {env_file: [.env], networks: [privado]}  # sin ports\n"
            "  archivos: {expose: [80], networks: [privado]}\n"
            "networks: borde: {}; privado: {internal: true}\n"
            "Variables de ejecución: APP_KEY, APP_URL, DB_CONNECTION, DB_HOST,\n"
            "DB_PORT, DB_DATABASE, DB_USERNAME, DB_PASSWORD, POSTGRES_DB/USER/PASSWORD",
            styles["CodeX"],
        ),
        PageBreak(),
        para("CONFIGURACIÓN Y RESULTADOS", "TitleX"),
        para("El archivo .env contiene claves aleatorias locales y está ignorado por Git y por Docker. No se incorporan claves al PDF, Dockerfile ni imagen.", "SubtitleX"),
        para("NGINX · nginx/default.conf", "SectionX"),
        Preformatted(read("nginx/default.conf"), styles["CodeSmallX"]),
        para("Comandos ejecutados", "SectionX"),
        Preformatted(
            "php artisan serve --host=127.0.0.1 --port=8000\n"
            "curl.exe -i http://127.0.0.1:8000/api/health\n"
            "docker compose config --quiet\n"
            "docker compose build backend\n"
            "docker compose up -d --wait\n"
            "docker compose exec -T proxy nginx -t\n"
            "docker compose exec -T proxy nginx -s reload\n"
            "docker compose ps",
            styles["CodeSmallX"],
        ),
        para("Resultados observados", "SectionX"),
        table([
            [para("Comando / prueba", "CellHeadX"), para("Respuesta observada", "CellHeadX"), para("Lectura", "CellHeadX")],
            [para("curl.exe -i http://127.0.0.1:8000/api/health", "SmallX"), para("HTTP 200<br/>{&quot;status&quot;:&quot;ok&quot;}", "CellX"), para("Salud local antes de Docker", "CellX")],
            [para("docker compose exec -T proxy nginx -t<br/>docker compose exec -T proxy nginx -s reload", "SmallX"), para("Sintaxis correcta<br/>reload aceptado", "CellX"), para("Proxy validado y recargado", "CellX")],
            [para("curl.exe -i http://127.0.0.1:8088/api/health", "SmallX"), para("HTTP 200<br/>{&quot;status&quot;:&quot;ok&quot;}", "CellX"), para("Proxy → Laravel", "CellX")],
            [para("docker compose exec -T cliente curl -i<br/>http://proxy:8080/api/health", "SmallX"), para("HTTP 200<br/>{&quot;status&quot;:&quot;ok&quot;}", "CellX"), para("API permitida al cliente", "CellX")],
            [para("docker compose exec -T cliente curl -i<br/>http://proxy:8080/files/README.txt", "SmallX"), para("HTTP 200<br/>texto del nodo", "CellX"), para("Archivos permitidos", "CellX")],
            [para("docker compose exec -T cliente curl -i<br/>http://proxy:8080/ruta-no-permitida", "SmallX"), para("HTTP 404<br/>Not Found", "CellX"), para("Resto denegado", "CellX")],
            [para("docker compose exec -T cliente curl --connect-timeout 3 -sS -v<br/>http://172.23.0.4:8000/api/health", "SmallX"), para("Timeout<br/>(3 s)", "CellX"), para("Backend no accesible desde borde", "CellX")],
            [para("Test-NetConnection 127.0.0.1 -Port 5432 -InformationLevel Quiet<br/>docker compose exec -T cliente curl --connect-timeout 3 -sS -v telnet://172.23.0.2:5432", "SmallX"), para("TcpTestSucceeded=False<br/>cliente: timeout (3 s)", "CellX"), para("DB privada, sin puerto host", "CellX")],
            [para("docker run --rm is803-practica-4-3-backend sh -lc 'test ! -e /var/www/html/.env && test ! -e /var/www/html/4.3/.env && echo NO_ENV_IN_IMAGE'", "SmallX"), para("NO_ENV_IN_IMAGE", "CellX"), para("Sin archivo .env en la imagen", "CellX")],
        ], [86*mm, 39*mm, 50*mm]),
        Spacer(1, 3),
        para("<b>Conclusión:</b> los nombres de servicio e IP identifican cada instancia en la ejecución registrada; Compose conserva los nombres de servicio para resolverlas por DNS en otras ejecuciones. El proxy es el único punto de entrada publicado (8088). La prueba del cliente al backend/PostgreSQL falló porque este cliente solo está conectado a la red de borde; el puerto 5432 tampoco aparece como mapeo de host. Esto demuestra segmentación de red y límites de publicación entre nodos, no una auditoría completa de seguridad del host.", "SmallX"),
        para("Evidencia detallada sin credenciales: evidencias/01-configuracion-y-salud.txt, evidencias/02-pruebas-desde-cliente.txt y evidencias/03-salud-local-puertos-y-exclusion.txt.", "SmallX"),
    ]
    doc = SimpleDocTemplate(
        str(OUT), pagesize=A4, rightMargin=18*mm, leftMargin=18*mm,
        topMargin=14*mm, bottomMargin=18*mm,
        title="Práctica 4.3 — Configuraciones y aprovisionamiento de entornos",
        author="Carlos Chile",
    )
    doc.build(story, onFirstPage=cover, onLaterPages=footer)
    print(f"{OUT} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
