#!/usr/bin/env python3
"""Complemento estático via Playwright page.set_content.

Usa o HTML e CSS da experiência atual, sem executar módulos ES nem servidor HTTP.
Serve apenas para conferir skip link, foco nativo, ativação Enter e amostragem
conservadora de contraste. Não substitui scripts/test_experience_playwright.py.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from io import BytesIO

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "test-results" / "inline-complement"
STYLE_FILES = [
    "style.css", "animations.css", "opening.css", "tunnel.css",
    "memories.css", "music-player.css", "letter.css",
]
TEXT_SELECTOR = "p, h1, h2, h3, span, small, label, button"


def luminance(rgb: tuple[int, int, int]) -> float:
    def linear(value: int) -> float:
        channel = value / 255
        return channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4
    return 0.2126 * linear(rgb[0]) + 0.7152 * linear(rgb[1]) + 0.0722 * linear(rgb[2])


def contrast_ratio(fg: tuple[int, int, int], bg: tuple[int, int, int]) -> float:
    lighter, darker = sorted((luminance(fg), luminance(bg)), reverse=True)
    return (lighter + 0.05) / (darker + 0.05)


def parse_rgb(value: str) -> tuple[int, int, int]:
    match = re.search(r"rgba?\((\d+),\s*(\d+),\s*(\d+)", value)
    if not match:
        raise ValueError(f"Cor computada não suportada: {value}")
    return tuple(int(match.group(index)) for index in range(1, 4))


def keyboard_test(page) -> dict[str, Any]:
    page.keyboard.press("Tab")
    first = page.evaluate("({className:document.activeElement.className, text:(document.activeElement.innerText||'').trim()})")
    assert first["className"] == "skip-link", f"Primeiro foco inesperado: {first}"
    focus_style = page.evaluate("({outline:getComputedStyle(document.activeElement).outlineStyle,width:getComputedStyle(document.activeElement).outlineWidth})")
    assert focus_style["outline"] not in {"none", "hidden"} and float(focus_style["width"].replace("px", "")) >= 2, focus_style
    page.keyboard.press("Enter")
    page.wait_for_function("location.hash === '#conteudo'")
    main_focus = page.evaluate("({id:document.activeElement.id, tag:document.activeElement.tagName})")
    assert main_focus["id"] == "conteudo", f"Skip link não focou o main: {main_focus}"

    page.keyboard.press("Tab")
    next_focus = page.evaluate("({id:document.activeElement.id, className:document.activeElement.className})")
    assert next_focus["id"] == "player-expand", f"Próximo controle focalizável inesperado: {next_focus}"
    page.evaluate("""() => {
      window.__nativeEnterClicks = 0;
      document.querySelector('#player-expand').addEventListener('click', () => window.__nativeEnterClicks++);
    }""")
    page.keyboard.press("Enter")
    enter_clicks = page.evaluate("window.__nativeEnterClicks")
    assert enter_clicks == 1, f"Enter não gerou ativação nativa de botão: {enter_clicks}"
    page.keyboard.press("Shift+Tab")
    reverse_focus = page.evaluate("({className:document.activeElement.className, text:(document.activeElement.innerText||'').trim()})")
    assert reverse_focus["className"] == "skip-link", f"Shift+Tab não retornou ao skip link: {reverse_focus}"

    anchors = page.locator("a[href]").evaluate_all("nodes => nodes.map(node => ({href:node.getAttribute('href'), exists:!!document.querySelector(node.getAttribute('href'))}))")
    assert anchors and all(anchor["href"].startswith("#") and anchor["exists"] for anchor in anchors), anchors

    unlabeled = page.locator("button").evaluate_all("nodes => nodes.filter(node => !node.disabled && node.checkVisibility({checkVisibilityCSS:true}) && !node.getAttribute('aria-label') && !(node.innerText||'').trim()).map(node => node.outerHTML)")
    assert not unlabeled, f"Controles sem nome acessível: {unlabeled}"
    return {
        "first_tab": first,
        "skip_link_focus": focus_style,
        "skip_link_enter_focus": main_focus,
        "next_focusable_control": next_focus,
        "native_button_enter_clicks": enter_clicks,
        "shift_tab_return": reverse_focus,
        "anchors": anchors,
        "interactive_buttons_without_accessible_name": unlabeled,
    }


def prepare_scene(page, name: str) -> None:
    page.evaluate("""name => {
      for (const scene of document.querySelectorAll('[data-scene]')) {
        scene.hidden = scene.dataset.scene !== name;
        scene.classList.toggle('is-active', scene.dataset.scene === name);
      }
      document.body.classList.remove('is-ending', 'player-panel-open');
      document.querySelector('#player-panel').hidden = true;
      document.querySelector('#player-expand').setAttribute('aria-expanded', 'false');
      if (name === 'opening') document.querySelector('#opening-continue').classList.add('is-visible');
      if (name === 'tunnel') {
        const scene = document.querySelector('[data-scene="tunnel"]');
        scene.classList.add('is-running');
        scene.style.setProperty('--tunnel-duration', '4800ms');
        const content = document.querySelector('.tunnel-content');
        content.style.opacity = '1';
        document.querySelector('#tunnel-continue').hidden = false;
        document.querySelector('#tunnel-continue').classList.add('is-visible');
      }
      if (name === 'memories') {
        document.querySelector('#memory-card-title').textContent = '[Título da memória pendente]';
        document.querySelector('#memory-card-caption').textContent = '[Legenda pendente]';
        document.querySelector('#memory-position').textContent = '01 / 04';
        const area = document.querySelector('#memory-image-area');
        area.innerHTML = '<div class="photo-placeholder"><span>FOTOGRAFIA PENDENTE</span><small>Conteúdo do responsável</small></div>';
      }
      if (name === 'letter') {
        document.querySelector('#letter-title').textContent = '[Título da carta pendente]';
        document.querySelector('#letter-body').innerHTML = '<p>[Texto da carta pendente]</p>';
        document.querySelector('#player-panel').hidden = false;
        document.querySelector('#player-expand').setAttribute('aria-expanded', 'true');
        document.body.classList.add('player-panel-open');
      }
      if (name === 'ending') document.body.classList.add('is-ending');
    }""", name)


def contrast_matrix(page) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    scenes = ["opening", "tunnel", "memories", "keepsake", "envelope", "letter", "ending"]
    page.add_style_tag(content="""
      body.contrast-sample * { color: transparent !important; -webkit-text-fill-color: transparent !important; text-shadow: none !important; }
      body.contrast-sample .skip-link { color: transparent !important; }
    """)
    for scene_name in scenes:
        prepare_scene(page, scene_name)
        if scene_name == "ending":
            page.wait_for_timeout(10)
        candidates = page.locator(f"[data-scene='{scene_name}'] {TEXT_SELECTOR}, .music-player {TEXT_SELECTOR}")
        count = candidates.count()
        samples: list[tuple[Any, str, dict[str, Any]]] = []
        for index in range(count):
            element = candidates.nth(index)
            meta = element.evaluate("""node => {
              const rect = node.getBoundingClientRect();
              const style = getComputedStyle(node);
              return {text:(node.innerText||node.textContent||'').trim().replace(/\\s+/g,' ').slice(0,100),
                color:style.color, fontSize:style.fontSize, fontWeight:style.fontWeight,
                width:rect.width, height:rect.height, visible:node.checkVisibility({checkOpacity:true,checkVisibilityCSS:true})};
            }""")
            if meta["text"] and meta["visible"] and meta["width"] > 0 and meta["height"] > 0:
                samples.append((element, scene_name, meta))
        page.evaluate("document.body.classList.add('contrast-sample')")
        for element, scene, meta in samples:
            screenshot = Image.open(BytesIO(element.screenshot())).convert("RGB")
            pixels = list(screenshot.get_flattened_data())
            if not pixels:
                continue
            brightest = max(pixels, key=luminance)
            foreground = parse_rgb(meta["color"])
            ratio = contrast_ratio(foreground, brightest)
            rows.append({
                "scene": scene,
                "text_sample": meta["text"],
                "foreground": meta["color"],
                "brightest_sampled_background": f"rgb({brightest[0]}, {brightest[1]}, {brightest[2]})",
                "contrast_ratio": round(ratio, 2),
                "wcag_aa_normal_4_5": ratio >= 4.5,
                "font_size": meta["fontSize"],
                "font_weight": meta["fontWeight"],
                "sampling_method": "page.set_content + CSS original; texto transparente; pixel mais luminoso na captura do retângulo do texto",
            })
        page.evaluate("document.body.classList.remove('contrast-sample')")
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--browser-executable", default=None, help="Caminho opcional para Chromium do sistema")
    args = parser.parse_args()
    RESULTS.mkdir(parents=True, exist_ok=True)
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    html = re.sub(r"\s*<link rel=\"stylesheet\" href=\"css/[^\"]+\">", "", html)
    html = re.sub(r"\s*<script type=\"module\" src=\"js/app.js\"></script>", "", html)
    report: dict[str, Any] = {
        "test_type": "page_set_content_complement_only",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "not_http_integration_evidence": True,
        "not_external_module_loading_evidence": True,
        "notes": [
            "Este teste não executa app.js nem módulos ES externos.",
            "Estados das cenas são preparados estaticamente para amostrar estilos e texto.",
            "A verificação Enter comprova o comportamento nativo de botão HTML, não a lógica dos módulos da experiência.",
            "A matriz de contraste é uma estimativa por captura de pixels; não substitui avaliação física ou auditoria perceptual.",
        ],
    }
    with sync_playwright() as playwright:
        executable = args.browser_executable or shutil.which("chromium") or shutil.which("chromium-browser")
        if not executable:
            candidate = Path(playwright.chromium.executable_path)
            headless_dir = candidate.parents[1]
            browser_dir_name = headless_dir.name.replace("chromium_headless_shell-", "chromium-")
            fallback = candidate.parents[2] / browser_dir_name / "chrome-linux64" / "chrome"
            if fallback.exists():
                executable = str(fallback)
        launch_options = {"headless": True}
        if executable:
            launch_options["executable_path"] = executable
        browser = playwright.chromium.launch(**launch_options)
        page = browser.new_page(viewport={"width": 1366, "height": 900})
        page.set_content(html, wait_until="load")
        for style_file in STYLE_FILES:
            page.add_style_tag(path=str(ROOT / "css" / style_file))
        keyboard = keyboard_test(page)
        page.screenshot(path=str(RESULTS / "keyboard-focus-current-site.png"), full_page=True)
        matrix = contrast_matrix(page)
        worst = min(matrix, key=lambda row: row["contrast_ratio"]) if matrix else None
        report["keyboard"] = {**keyboard, "screenshot": "keyboard-focus-current-site.png"}
        report["contrast"] = {
            "status": "measured_static_complement",
            "rows": matrix,
            "row_count": len(matrix),
            "minimum_ratio": worst["contrast_ratio"] if worst else None,
            "worst_pair": worst,
            "pass_all_normal_text": all(row["wcag_aa_normal_4_5"] for row in matrix),
            "notes": [
                "A medição foi feita em estados preparados para cada cena, incluindo o painel expandido do player na carta.",
                "Para cada retângulo de texto, foi amostrado o pixel mais luminoso; esta é uma aproximação conservadora, não um teste de dispositivo físico.",
                "As razões abaixo de 4,5:1, caso existam, são registradas sem serem ocultadas.",
            ],
        }
        browser.close()
    out = RESULTS / "inline-complement-results.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    csv_path = RESULTS / "contrast-matrix.csv"
    with csv_path.open("w", encoding="utf-8-sig", newline="") as handle:
        fields = ["scene", "text_sample", "foreground", "brightest_sampled_background", "contrast_ratio", "wcag_aa_normal_4_5", "font_size", "font_weight", "sampling_method"]
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(matrix)
    print(json.dumps({
        "output": str(out), "contrast_csv": str(csv_path), "keyboard": report["keyboard"],
        "contrast_rows": len(matrix), "contrast_minimum": report["contrast"]["minimum_ratio"],
        "contrast_pass_all": report["contrast"]["pass_all_normal_text"],
    }, ensure_ascii=False, indent=2))
    return 0 if report["keyboard"] and report["contrast"]["pass_all_normal_text"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
