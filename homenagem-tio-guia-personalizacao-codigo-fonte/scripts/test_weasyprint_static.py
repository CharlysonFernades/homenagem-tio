#!/usr/bin/env python3
"""Renderização estática complementar com WeasyPrint.

WeasyPrint não executa JavaScript nem módulos ES. O PDF/PNG gerado é somente
uma referência estática de layout e NÃO comprova funcionamento da aplicação.
"""
from __future__ import annotations
import json
import re
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from weasyprint import CSS, HTML, __version__

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "test-results" / "weasyprint-static"
OUT.mkdir(parents=True, exist_ok=True)
html = (ROOT / "index.html").read_text(encoding="utf-8")
html = re.sub(r'\s*<script type="module" src="js/app.js"></script>', "", html)
html = re.sub(r'\s*<link rel="stylesheet" href="css/style.css">', "", html)
html_path = OUT / "static-source.html"
html_path.write_text(html, encoding="utf-8")
pdf_path = OUT / "foundation-static-weasyprint.pdf"
HTML(string=html, base_url=str(ROOT)).write_pdf(
    str(pdf_path), stylesheets=[CSS(filename=str(ROOT / "css" / "style.css"))],
)
report = {
    "test_type": "weasyprint_static_render_only",
    "created_at": datetime.now(timezone.utc).isoformat(),
    "weasyprint_version": __version__,
    "javascript_executed": False,
    "external_es_modules_loaded": False,
    "palette_tokens_rendered": False,
    "pdf": str(pdf_path),
    "notes": [
        "Renderização estática complementar; não executa JS nem módulos ES.",
        "As amostras de paleta são montadas por JavaScript e não aparecem nesta renderização estática.",
        "Não usar este resultado como evidência de integração HTTP, interatividade ou execução real.",
    ],
}
pdftoppm = shutil.which("pdftoppm")
if pdftoppm:
    png_base = OUT / "foundation-static-weasyprint"
    subprocess.run([pdftoppm, "-png", "-singlefile", "-r", "110", str(pdf_path), str(png_base)], check=True)
    report["png"] = str(png_base) + ".png"
else:
    report["png"] = None
report_path = OUT / "weasyprint-results.json"
report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(report, ensure_ascii=False, indent=2))
