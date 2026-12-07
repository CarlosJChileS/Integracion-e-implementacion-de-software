from pathlib import Path

from PIL import Image
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import Image as PDFImage
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

BASE = Path(__file__).parent
OUT = BASE / "Evidencias_Practica_3_1.pdf"
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="TitleX", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=25, leading=30, textColor=colors.HexColor("#173C3A"), alignment=TA_LEFT, spaceAfter=10))
styles.add(ParagraphStyle(name="HeadX", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=15, leading=19, textColor=colors.HexColor("#173C3A"), spaceBefore=9, spaceAfter=7))
styles.add(ParagraphStyle(name="BodyX", parent=styles["BodyText"], fontName="Helvetica", fontSize=10, leading=14, textColor=colors.HexColor("#344C45"), spaceAfter=7))
styles.add(ParagraphStyle(name="SmallX", parent=styles["BodyText"], fontName="Helvetica", fontSize=8.5, leading=12, textColor=colors.HexColor("#53665F"), spaceAfter=5))


def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#DCE3DD"))
    canvas.line(18 * mm, 14 * mm, 192 * mm, 14 * mm)
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#65776F"))
    canvas.drawString(18 * mm, 9 * mm, "Práctica 3.1 · Gestión de estado")
    canvas.drawRightString(192 * mm, 9 * mm, str(doc.page))
    canvas.restoreState()


doc = SimpleDocTemplate(str(OUT), pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=15 * mm, bottomMargin=20 * mm, title="Evidencias práctica 3.1 gestión de estado")
story = [
    Spacer(1, 8 * mm),
    Paragraph("Gestión de estado y actualización inmediata", styles["TitleX"]),
    Paragraph("Práctica 3.1 · Aplicación React Native con Expo", styles["BodyX"]),
    Paragraph("<b>Integrante documentado:</b> Carlos Chile<br/><b>Otros integrantes:</b> completar con los nombres oficiales del equipo antes de entregar.<br/><b>Repositorio:</b> <link href='https://github.com/CarlosJChileS/Integracion-e-implementacion-de-software/tree/main/3.1' color='#28645A'>Proyecto ILIA · práctica 3.1 en GitHub</link>", styles["BodyX"]),
    Paragraph("Objetivo y resultado", styles["HeadX"]),
    Paragraph("La app comparte una lista en memoria mediante SolicitudesProvider. El formulario, ListaSolicitudes y ResumenSolicitudes consumen el mismo contexto. Al agregar o completar una solicitud, la lista y los contadores se actualizan de inmediato sin recargar la pantalla.", styles["BodyX"]),
    Paragraph("Implementación", styles["HeadX"]),
    Paragraph("1. SolicitudesContext.jsx crea el contexto con dos solicitudes iniciales y expone agregarSolicitud y marcarCompletada.<br/>2. App.js envuelve la pantalla con SolicitudesProvider.<br/>3. FormularioSolicitud agrega texto validado mediante useSolicitudes().<br/>4. ListaSolicitudes y ResumenSolicitudes consumen la lista del mismo provider.<br/>5. El contador se calcula desde el estado compartido y cambia después de cada acción.", styles["BodyX"]),
    Paragraph("Qué se verificó", styles["HeadX"]),
    Paragraph("Estado inicial: 2 solicitudes y 2 pendientes. Al agregar “Comprobar documentos de ingreso”, ambos valores pasan a 3 y aparece una fila. Al completar una, la fila cambia y pendientes baja a 2.", styles["BodyX"]),
    PageBreak(),
    Paragraph("Provider compartido", styles["HeadX"]),
]
provider = Image.open(BASE / "evidencias/provider.png")
story.append(PDFImage(str(BASE / "evidencias/provider.png"), width=145 * mm, height=145 * mm * provider.height / provider.width))
story += [
    PageBreak(),
]

shots = [
    ("antes.png", "Estado inicial", "La app inicia con dos solicitudes pendientes."),
    ("despues-agregar.png", "Después de agregar", "La tercera solicitud aparece y total y pendientes cambian a 3."),
    ("despues-completar.png", "Después de completar", "La primera fila cambia a completada y pendientes baja a 2."),
]
for i, (filename, title, description) in enumerate(shots):
    if i:
        story.append(PageBreak())
    story += [Paragraph(title, styles["HeadX"]), Paragraph(description, styles["BodyX"])]
    screenshot = Image.open(BASE / "evidencias" / filename)
    width = 84 * mm
    story.append(PDFImage(str(BASE / "evidencias" / filename), width=width, height=width * screenshot.height / screenshot.width))
    story.append(Paragraph(f"Evidencia: evidencias/{filename}", styles["SmallX"]))
story += [
    PageBreak(),
    Paragraph("Reproducción y exposición", styles["HeadX"]),
    Paragraph("Requisitos: Node.js LTS y npm. Entra en la carpeta app, ejecuta npm install y luego npx expo start. Para navegador, usa npx expo start --web; para teléfono, escanea el QR con Expo Go.", styles["BodyX"]),
    Paragraph("Guion de 25 minutos", styles["HeadX"]),
]
table = Table([
    ["Tiempo", "Actividad"],
    ["5 min", "Problema, estado, Context y diferencia entre actualización local y sincronización entre dispositivos."],
    ["10 min", "Ejecutar el ejemplo, explicar el provider y agregar una solicitud observando lista y resumen."],
    ["7 min", "Guiar el ejercicio de completar una solicitud y observar la disminución de pendientes."],
    ["3 min", "Comprobar el resultado y responder preguntas."],
], colWidths=[25 * mm, 145 * mm], repeatRows=1)
table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#173C3A")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
    ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
    ("FONTSIZE", (0, 0), (-1, -1), 9),
    ("LEADING", (0, 0), (-1, -1), 12),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#D6DED8")),
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F3F5F1")]),
    ("LEFTPADDING", (0, 0), (-1, -1), 7),
    ("RIGHTPADDING", (0, 0), (-1, -1), 7),
    ("TOPPADDING", (0, 0), (-1, -1), 6),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
]))
story.append(table)
story += [
    Spacer(1, 8),
    Paragraph("Pruebas", styles["HeadX"]),
    Paragraph("Desde app, npm test ejecuta tres pruebas: creación y normalización de solicitudes, rechazo de entradas vacías y conteo de pendientes. Las tres pasaron en la verificación.", styles["BodyX"]),
    Paragraph("Actualización local frente a sincronización", styles["HeadX"]),
    Paragraph("El provider comparte estado en memoria solo dentro de esta ejecución. No persiste al cerrar la app ni transmite cambios a otros teléfonos. Para sincronizar dispositivos se necesitaría persistencia en un backend y un canal compartido, como WebSockets o eventos en tiempo real.", styles["BodyX"]),
    Paragraph("Entrega del equipo", styles["HeadX"]),
    Paragraph("El README y el PDF incluyen el enlace al repositorio. Solo está confirmado Carlos Chile en los archivos disponibles; añadan los nombres restantes del grupo antes de entregar en Moodle.", styles["BodyX"]),
]
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(OUT)
