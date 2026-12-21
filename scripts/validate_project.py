#!/usr/bin/env python3
"""Valida estrutura, referências, módulos JS e invariantes da experiência sem dependências externas."""
from __future__ import annotations

import json
import re
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class MarkupInspector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.audio_count = 0
        self.lang = None
        self.links = []
        self.module_scripts = []
        self.ids = []
        self.tunnel_text = False

    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        if tag == "html": self.lang = data.get("lang")
        if tag == "audio": self.audio_count += 1
        if tag == "link" and data.get("rel") == "stylesheet": self.links.append(data.get("href"))
        if tag == "script" and data.get("type") == "module": self.module_scripts.append(data.get("src"))
        if data.get("id"): self.ids.append(data["id"])


def run(command: list[str]) -> tuple[bool, str]:
    proc = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
    return proc.returncode == 0, (proc.stdout + proc.stderr).strip()

results = []
def record(name: str, ok: bool, detail: str = ""):
    results.append({"name": name, "status": "passed" if ok else "failed", "detail": detail})

html_path = ROOT / "index.html"
html = html_path.read_text(encoding="utf-8")
parser = MarkupInspector(); parser.feed(html)
record("HTML lang pt-BR", parser.lang == "pt-BR", str(parser.lang))
record("exactly one shared audio element", parser.audio_count == 1, f"count={parser.audio_count}")
record("unique HTML ids", len(parser.ids) == len(set(parser.ids)), f"ids={len(parser.ids)} unique={len(set(parser.ids))}")
record("external CSS references exist", all((ROOT / ref).is_file() for ref in parser.links), json.dumps(parser.links, ensure_ascii=False))
record("external module entry point exists", bool(parser.module_scripts) and all((ROOT / ref).is_file() for ref in parser.module_scripts), json.dumps(parser.module_scripts, ensure_ascii=False))

js_files = sorted((ROOT / "js").glob("*.js"))
imports = []
for path in js_files:
    ok, output = run(["node", "--check", str(path)])
    record(f"Node syntax {path.relative_to(ROOT)}", ok, output)
    source = path.read_text(encoding="utf-8")
    for target in re.findall(r"(?:from\s*|import\s*)[\"'](\.{1,2}/[^\"']+)[\"']", source):
        resolved = (path.parent / target).resolve()
        imports.append({"source": str(path.relative_to(ROOT)), "target": target, "exists": resolved.is_file()})
record("all relative JS module imports resolve", all(item["exists"] for item in imports), json.dumps(imports, ensure_ascii=False))

content = (ROOT / "js/content.js").read_text(encoding="utf-8")
record("exact tunnel message preserved", 'Parece que tem alguma coisa naquela direção. Vamos ver?' in content and '>Parece que tem alguma coisa naquela direção. Vamos ver?' in html, "literal message checked in content and HTML mount")
record("exact tunnel button label preserved", 'buttonLabel: "Sim"' in content and '>Sim</button>' in html, "literal label checked in content and HTML mount")
record("no new Audio constructor", not any("new Audio(" in path.read_text(encoding="utf-8") for path in js_files), "audio controller must reuse the HTMLAudioElement")
record("no framework or remote runtime scripts", not re.search(r"<script[^>]+src=[\"']https?://", html, re.I), "no remote script tags")
record("required architecture docs exist", all((ROOT / "docs" / name).is_file() for name in ["ARQUITETURA.md", "GUIA-DE-EDICAO.md", "FLUXO-DA-EXPERIENCIA.md", "GUIA-DO-PLAYER.md"]), "four requested self-contained documents")
record("GitHub Actions not added", not (ROOT / ".github" / "workflows").exists(), "CI workflows remain out of scope")

payload = {"status": "passed" if all(x["status"] == "passed" for x in results) else "failed", "checks": results}
out = ROOT / "test-results" / "experience" / "project-validation.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
for item in results:
    print(f"{'PASS' if item['status']=='passed' else 'FAIL'} {item['name']} {item['detail']}")
print(f"Summary: {payload['status']} ({sum(x['status']=='passed' for x in results)}/{len(results)})")
print(f"Results: {out.relative_to(ROOT)}")
sys.exit(0 if payload["status"] == "passed" else 1)
