from pathlib import Path
import html
import json

base = Path(__file__).resolve().parents[1] / "evidencias"
cases = [
    ("P1", "Acceso permitido · token autorizado"),
    ("P2", "Acceso denegado · sin autenticación"),
    ("P3", "Acceso denegado · permiso insuficiente"),
    ("P4", "Configuración · endpoint protegido"),
]
cards = []
for case, title in cases:
    data = json.loads((base / f"local-http-{case}.json").read_text(encoding="utf-8-sig"))
    status = data["http_status"]
    color = "#176b58" if status == 200 else "#a3332e"
    body = html.escape(json.dumps(data["response"], ensure_ascii=False, indent=2))
    auth = "Bearer [REDACTED]" if data["authorization_header"] else "Authorization ausente"
    cards.append(
        f"<article><header><div><h2>{case} · {title}</h2>"
        f"<code>{data['method']} {data['path']}</code></div>"
        f"<strong style='background:{color}'>HTTP {status}</strong></header>"
        f"<p>{auth} · {data['observed_at']}</p><pre>{body}</pre>"
        "<small>Respuesta observada en el endpoint local. Credenciales ocultas.</small></article>"
    )

security = json.loads((base / "local-security-check.json").read_text(encoding="utf-8-sig"))
checks = "; ".join(
    [
        f".env ignorado: {'Sí' if security['env_ignored'] else 'No'}",
        f".env rastreado: {'Sí' if security['env_tracked'] else 'No'}",
        f"tokens locales ignorados: {'Sí' if security['local_demo_tokens_ignored'] else 'No'}",
    ]
)
document = """<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Evidencias · Práctica 2.4</title><style>*{box-sizing:border-box}body{margin:0;background:#edf2f5;color:#1c2d3b;font:15px/1.5 Segoe UI,Arial,sans-serif}.sheet{max-width:920px;margin:36px auto;padding:38px;background:white;border:1px solid #d5dee5}h1{margin:0;color:#15324b}header{display:flex;justify-content:space-between;gap:16px;align-items:flex-start;border-bottom:1px solid #d5dee5;padding-bottom:16px}article{margin:22px 0;padding:20px;border:1px solid #d5dee5;border-radius:8px}article header{align-items:center}h2{margin:0 0 8px;font-size:18px}strong{color:white;padding:8px 14px;border-radius:18px;white-space:nowrap}code,pre{font-family:Consolas,monospace}code{background:#f3f6f8;padding:8px 10px;display:inline-block}pre{white-space:pre-wrap;background:#f3f6f8;border:1px solid #e1e8ed;padding:14px;border-radius:6px}.checks{padding:14px;background:#eaf4ef;border-left:4px solid #176b58;margin-top:18px}small{color:#657989}@media print{body{background:white}.sheet{margin:0;border:0;padding:15mm}article{break-inside:avoid}}</style><main class="sheet"><header><div><h1>Práctica 2.4 · Evidencias de acceso</h1><p>ILIA · Carlos Chile · 20 de noviembre de 2026</p></div><span>Tokens redactados</span></header>"""
document += "".join(cards)
document += f"<div class='checks'><b>Revisión P4</b><br>{html.escape(checks)}</div></main></html>"
(base / "Evidencias_Practica_2_4.html").write_text(document, encoding="utf-8")
