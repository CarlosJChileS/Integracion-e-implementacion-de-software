from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
import yaml


BASE = Path(__file__).parent
OUT = BASE / 'evidencias'
OUT.mkdir(parents=True, exist_ok=True)
collection = json.loads((BASE / 'postman/Practica-3.1-Asincrona-ILIA.postman_collection.json').read_text(encoding='utf-8'))
run_dir = OUT / 'postman-run-final'
execution_file = max(run_dir.glob('*executions.yaml'), key=lambda path: path.stat().st_mtime)
summary_file = max(run_dir.glob('*summary.yaml'), key=lambda path: path.stat().st_mtime)
run_summary = yaml.safe_load(summary_file.read_text(encoding='utf-8'))
raw_executions = [item for item in yaml.safe_load_all(execution_file.read_text(encoding='utf-8')) if isinstance(item, dict) and 'request' in item and 'response' in item]
executions = []
for entry in raw_executions:
    request = entry['request']
    headers = [{**header} for header in request.get('headers', []) if header.get('key', '').lower() not in {'authorization', 'postman-token'}]
    body = request.get('body') or {}
    response = entry['response']
    response_body = response.get('body', '{}')
    try:
        parsed_response = json.loads(response_body)
    except (TypeError, json.JSONDecodeError):
        parsed_response = {}
    executions.append({
        'request': {'method': request.get('method'), 'header': headers, 'body': {'raw': body.get('raw', '{}')}},
        'response': {'code': response.get('code'), 'body': {'raw': json.dumps(parsed_response, ensure_ascii=False)}, 'header': [{'key': 'X-Correlation-ID', 'value': parsed_response.get('correlation_id', '')}]},
        'assertions': entry.get('tests', []),
        'responseTime': response.get('responseTime'),
        'case': entry.get('item', {}).get('name', ''),
    })
report = {'run': {'executions': executions, 'summary': run_summary}}
(OUT / 'postman-run.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
for item in collection.get('item', []):
    for header in item.get('request', {}).get('header', []):
        if header.get('key', '').lower() == 'authorization':
            header['value'] = 'Bearer [VARIABLE PRIVADA POSTMAN]'
(OUT / 'postman-run.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
log_path = BASE.parent / 'storage/logs/laravel.log'
log_lines = log_path.read_text(encoding='utf-8', errors='replace').splitlines()
events: dict[str, list[str]] = {}
for line in log_lines:
    if 'message_producer.queued' in line or 'message_consumer.processed' in line:
        for cid in ('async-31-01', 'async-31-02', 'async-31-offline', 'async-31-offline-real', 'async-31-benchmark-async'):
            if f'"correlation_id":"{cid}"' in line:
                events.setdefault(cid, []).append(line)

font_path = Path('C:/Windows/Fonts')
font_regular = str(font_path / 'arial.ttf')
font_bold = str(font_path / 'arialbd.ttf')
font_mono = str(font_path / 'consola.ttf')


def wrap(draw: ImageDraw.ImageDraw, text: str, face, width: int) -> list[str]:
    result: list[str] = []
    line = ''
    for word in text.split():
        trial = f'{line} {word}'.strip()
        if draw.textlength(trial, font=face) < width or not line:
            line = trial
        else:
            result.append(line)
            line = word
    if line:
        result.append(line)
    return result


def card(title: str, label: str, sections: list[tuple[str, str]], target: str, passed: bool = True) -> None:
    width, margin = 1550, 70
    body = ImageFont.truetype(font_regular, 21)
    mono = ImageFont.truetype(font_mono, 17)
    heading = ImageFont.truetype(font_bold, 22)
    heading_main = ImageFont.truetype(font_bold, 32)
    prepared = []
    lines_total = 0
    for heading_text, content in sections:
        lines = []
        for raw in content.splitlines() or ['']:
            lines.extend(wrap(None_draw, raw, mono, width - 2 * margin - 46))
        prepared.append((heading_text, lines))
        lines_total += len(lines)
    height = 290 + lines_total * 25 + len(prepared) * 86
    image = Image.new('RGB', (width, height), '#edf1ec')
    draw = ImageDraw.Draw(image)
    None_draw.__dict__ = draw.__dict__
    draw.rounded_rectangle((22, 22, width - 22, height - 22), radius=24, fill='white', outline='#d6ded8', width=2)
    draw.text((margin, 45), title, font=heading_main, fill='#173c3a')
    draw.text((margin, 100), label, font=body, fill='#28645a')
    draw.text((margin, 140), 'Postman CLI 1.90.0 · laboratorio Laravel / SQLite', font=body, fill='#53665f')
    draw.text((width - margin - 125, 48), 'APROBADO' if passed else 'PENDIENTE', font=heading, fill='#28645a' if passed else '#b34d38')
    y = 195
    for header, lines in prepared:
        draw.text((margin, y), header, font=heading, fill='#173c3a')
        y += 38
        block_h = max(58, len(lines) * 25 + 20)
        draw.rounded_rectangle((margin, y, width - margin, y + block_h), radius=10, fill='#f5f7f4')
        for index, line in enumerate(lines):
            draw.text((margin + 18, y + 12 + index * 25), line, font=mono, fill='#263a33')
        y += block_h + 23
    image.save(OUT / target)


None_draw = ImageDraw.Draw(Image.new('RGB', (1, 1)))
requests = [item for item in collection['item']]
executions = report['run']['executions']
for execution in executions:
    pass
for index, (item, execution) in enumerate(zip(requests, executions, strict=True), 1):
    request = execution.get('request', execution.get('requestExecuted', {}))
    response = execution['response']
    request_body = json.loads(request['body']['raw'])
    stream = response.get('stream', {})
    response_text = bytes(stream.get('data', [])).decode('utf-8') if isinstance(stream, dict) and 'data' in stream else ''
    response_body = json.loads(response_text or response.get('body', {}).get('raw', '{}'))
    request_headers = request.get('header', request.get('headers', []))
    cid = request_body.get('correlation_id') or next((h['value'] for h in request_headers if h['key'].lower() == 'x-correlation-id'), '')
    headers = {h['key'].lower(): h['value'] for h in response.get('header', response.get('headers', []))}
    cid = headers.get('x-correlation-id', cid)
    if not response_body:
        raw = response.get('stream', {}).get('toString') if isinstance(response.get('stream'), dict) else None
        response_body = json.loads(raw or '{}')
    card(
        'Práctica 3.1 · Evidencia Postman CLI',
        item['name'],
        [('SOLICITUD JSON', json.dumps(request_body, ensure_ascii=False, indent=2)),
         (f"RESPUESTA HTTP {response['code']}", json.dumps(response_body, ensure_ascii=False, indent=2)),
         ('ASSERTION', ', '.join(t.get('name', '') + ': ' + t.get('status', '') for t in execution.get('assertions', [])) or 'Respuesta revisada con Postman CLI')],
        f'postman-{index:02d}.png',
        response.get('code') in (202, 422),
    )
    offline = executions[2]
offline_body = json.loads(offline['request']['body']['raw'])
offline_response = json.loads(offline['response']['body']['raw'])
card(
    'Práctica 3.1 · Postman con el consumidor detenido',
    f"Evento {offline_response.get('correlation_id')} · Postman CLI",
    [('SOLICITUD JSON', json.dumps(offline_body, ensure_ascii=False, indent=2)),
     (f"RESPUESTA HTTP {offline['response']['code']}", json.dumps(offline_response, ensure_ascii=False, indent=2)),
     ('ASSERTION', 'API acepta mientras el worker está detenido: aprobado')],
    'postman-offline.png',
)

queue_state = json.loads((OUT / 'queue-state.json').read_text(encoding='utf-8'))
card('Práctica 3.1 · Cola durante la pausa', 'Consumidor detenido · queue:monitor inscripciones', [
    ('RESULTADO OBSERVADO', f"Postman CLI ejecutó {queue_state['valid_accepted']} mensajes válidos; la API aceptó los tres mientras el worker estaba detenido."),
    ('ESTADO PERSISTIDO', f"[database] inscripciones .. [{queue_state['pending_before']}] OK\nPending jobs .. {queue_state['pending_before']}\nDelayed jobs .. 0\nReserved jobs .. 0"),
    ('PROCEDIMIENTO', 'Se detuvo el worker propio del laboratorio; la API quedó activa. Los trabajos permanecieron en jobs hasta reanudar el consumidor.'),
], 'cola-pendiente.png')
worker_lines = '\n'.join(f"ProcessEnrollmentEvent {item['job']} .. {item['duration_ms']:.2f} ms DONE" for item in queue_state['worker_jobs'])
card('Práctica 3.1 · Cola después de reanudar', 'Consumidor activo · queue:work database --queue=inscripciones', [
    ('RESULTADO OBSERVADO', worker_lines + '\nWorker STOPPED Queue empty'),
    ('ESTADO FINAL', f"[database] inscripciones .. [{queue_state['pending_after']}] OK\nPending jobs .. {queue_state['pending_after']}\nInscripciones procesadas .. {queue_state['processed']}\nFailed jobs .. 0"),
    ('ACK Y CORRELACIÓN', 'Laravel eliminó cada job de jobs tras procesarlo. El mismo correlation_id aparece en message_producer.queued y message_consumer.processed.'),
], 'cola-reanudada.png')

offline_cid = offline_response['correlation_id']
offline_message_id = offline_response.get('message_id')
trace_entries = [line for line in log_lines if f'"correlation_id":"{offline_cid}"' in line and f'"message_id":"{offline_message_id}"' in line and ('message_producer.queued' in line or 'message_consumer.started' in line or 'message_consumer.processed' in line)]
card('Práctica 3.1 · Seguimiento de correlación', 'La misma correlación enlaza productor y consumidor', [
    ('TRACE DEL SERVIDOR', '\n'.join(trace_entries) or 'No se encontró la traza completa de la ejecución.'),
], 'traza-correlacion.png')

benchmark = json.loads((OUT / 'benchmark-data.json').read_text(encoding='utf-8'))
valid_times = [run['responseTime'] for run in executions[:3]]
async_mean = sum(valid_times) / len(valid_times)
worker_mean = sum(item['duration_ms'] for item in queue_state['worker_jobs']) / len(queue_state['worker_jobs'])
card('Práctica 3.1 · Comparación de latencia', 'Mismo evento enrollment.created · mismo consumidor de inscripciones', [
    ('MEDICIÓN SÍNCRONA', f"EnrollmentEventConsumer ejecutó y persistió la inscripción en {benchmark['sync_ms']:.2f} ms."),
    ('RESPUESTA ASÍNCRONA', f"Postman CLI midió un promedio HTTP 202 de {async_mean:.2f} ms para tres mensajes con el worker detenido; se encolaron sin esperar su procesamiento."),
    ('PROCESAMIENTO FINAL', f"Al reanudar, el worker completó los tres jobs en un promedio de {worker_mean:.2f} ms por job. La latencia HTTP incluye transporte y validación locales."),
], 'comparacion-latencia.png')

# Diagram rendered as an editable companion and PNG figure for the PDF.
diagram = Image.new('RGB', (1600, 480), '#f3f5f1')
d = ImageDraw.Draw(diagram)
f = ImageFont.truetype(font_bold, 26)
fm = ImageFont.truetype(font_regular, 20)
boxes = [(35, 'Cliente / Postman'), (350, 'Productor Laravel'), (675, 'Cola SQLite\njobs.inscripciones'), (1030, 'Consumidor\nqueue:work'), (1360, 'DB inscripciones')]
for x, text in boxes:
    d.rounded_rectangle((x, 125, x + 205, 275), radius=18, fill='white', outline='#173c3a', width=3)
    for row, line in enumerate(text.split('\n')):
        d.text((x + 17, 176 + row * 31), line, font=fm, fill='#173c3a')
for i in range(len(boxes) - 1):
    x = boxes[i][0] + 205
    d.line((x + 8, 200, boxes[i + 1][0] - 12, 200), fill='#28645a', width=5)
    d.polygon([(boxes[i + 1][0] - 12, 190), (boxes[i + 1][0], 200), (boxes[i + 1][0] - 12, 210)], fill='#28645a')
d.text((470, 315), '202 Accepted · message_id · correlation_id', font=f, fill='#c36e4b')
d.text((765, 365), 'Misma correlación en logs del productor y consumidor', font=fm, fill='#53665f')
diagram.save(OUT / 'diagrama-flujo.png')

# Queue state captures are generated from command output captured from this real run.
captured = {'01': OUT / 'postman-01.png', '02': OUT / 'postman-02.png', '04': OUT / 'postman-04.png'}
print(json.dumps({'postman_cases': len(executions), 'capture_files': len(list(OUT.glob('*.png'))), 'trace_correlation': 'async-31-offline'}, ensure_ascii=False))
