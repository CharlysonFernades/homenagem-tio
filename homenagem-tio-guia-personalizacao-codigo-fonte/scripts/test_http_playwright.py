#!/usr/bin/env python3
"""Teste de integração REAL via HTTP para a fundação Homenagem Memorial.

Pré-requisito: iniciar `python3 -m http.server 8000` na raiz do projeto.
Este teste navega para http://localhost:8000/ e carrega os arquivos originais,
sem page.set_content, conversão de módulos ou alterações de código de execução.

O teste de edição modifica temporariamente js/content.js e restaura os bytes
originais em um bloco finally, mesmo em caso de falha.
"""
from __future__ import annotations

import argparse
import json
import re
import hashlib
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from playwright.sync_api import Browser, BrowserContext, Page, sync_playwright
from playwright.sync_api import Error as PlaywrightError

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_URL = "http://localhost:8000/"
EXPECTED_PLAYWRIGHT = "1.57.0"
EXPECTED_TOKEN_COUNT = 6
ORIGINAL_TOKEN = b'hex: "#080D1A"'
TEMP_TOKEN = b'hex: "#123456"'
VIEWPORTS = [
    ("mobile_portrait", 390, 844),
    ("mobile_landscape", 844, 390),
    ("notebook", 1366, 768),
    ("small_portrait", 320, 740),
    ("compact_landscape", 667, 375),
]


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def assert_condition(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def active_element(page: Page) -> dict[str, str]:
    return page.evaluate(
        """() => ({tag: document.activeElement?.tagName || '',
                   id: document.activeElement?.id || '',
                   className: typeof document.activeElement?.className === 'string' ? document.activeElement.className : '',
                   text: (document.activeElement?.innerText || '').trim().slice(0, 80),
                   href: document.activeElement?.getAttribute?.('href') || ''})"""
    )


def assert_visible_focus(page: Page, label: str) -> dict[str, str]:
    details = page.evaluate(
        """() => {
          const s = getComputedStyle(document.activeElement);
          const r = document.activeElement.getBoundingClientRect();
          return {outlineStyle:s.outlineStyle, outlineWidth:s.outlineWidth,
                  outlineColor:s.outlineColor, rectTop:String(r.top),
                  transform:s.transform};
        }"""
    )
    width = float(details["outlineWidth"].replace("px", ""))
    assert_condition(details["outlineStyle"] != "none" and width >= 2, f"Foco não visível em {label}: {details}")
    return details


def run_keyboard_checks(page: Page) -> dict[str, Any]:
    page.goto(DEFAULT_URL, wait_until="networkidle")
    page.wait_for_function("document.documentElement.dataset.foundationReady === 'true'")

    anchors = page.locator("a[href]")
    anchor_data = anchors.evaluate_all(
        "els => els.map(e => ({text:(e.innerText || '').trim(), href:e.getAttribute('href'), className:e.className}))"
    )
    assert_condition(len(anchor_data) == 5, f"Esperados 5 links de navegação, encontrados {len(anchor_data)}")
    for item in anchor_data:
        href = item["href"]
        assert_condition(bool(href and href.startswith("#")), f"Âncora não interna: {item}")
        target_exists = page.locator(href).count() == 1
        assert_condition(target_exists, f"Destino inexistente para {href}")

    # Testa a ordem natural por Tab e o foco reverso por Shift+Tab.
    expected = ["skip-link", "brand", "Paleta", "Tipografia", "Atmosfera"]
    observed: list[str] = []
    focus_details: list[dict[str, str]] = []
    for index, label in enumerate(expected):
        page.keyboard.press("Tab")
        info = active_element(page)
        observed.append(info["className"] if index < 2 else info["text"])
        assert_visible_focus(page, label)
        focus_details.append({"step": label, "active": info["className"] or info["text"]})
    assert_condition(observed[0] == "skip-link", f"Primeiro foco não é o skip link: {observed}")
    assert_condition(observed[1] == "brand", f"Segundo foco não é a marca: {observed}")
    assert_condition(observed[2:] == expected[2:], f"Ordem de foco inesperada: {observed}")

    reverse: list[str] = []
    for label in ["Tipografia", "Paleta", "brand", "skip-link"]:
        page.keyboard.press("Shift+Tab")
        info = active_element(page)
        reverse.append(info["className"] if info["className"] in ("brand", "skip-link") else info["text"])
        assert_visible_focus(page, f"Shift+Tab para {label}")
    assert_condition(reverse == ["Tipografia", "Paleta", "brand", "skip-link"], f"Ordem reversa inesperada: {reverse}")

    # Ativa o skip link com Enter e exige foco programático no main.
    page.reload(wait_until="networkidle")
    page.keyboard.press("Tab")
    assert_condition(active_element(page)["className"] == "skip-link", "Skip link não recebeu primeiro foco")
    page.keyboard.press("Enter")
    page.wait_for_function("location.hash === '#conteudo'")
    skip_target = active_element(page)
    assert_condition(skip_target["id"] == "conteudo", f"Skip link não moveu foco para main: {skip_target}")

    # Ativa cada link de conteúdo por Enter e verifica a navegação real.
    activated: list[dict[str, str]] = []
    for href in ["#topo", "#paleta", "#tipografia", "#atmosfera"]:
        locator = page.locator(f'a[href="{href}"]')
        locator.focus()
        assert_visible_focus(page, href)
        page.keyboard.press("Enter")
        page.wait_for_function("expected => location.hash === expected", arg=href)
        activated.append({"href": href, "hash": page.evaluate("location.hash")})

    return {
        "status": "passed",
        "anchors": anchor_data,
        "tab_order": focus_details,
        "shift_tab_order": reverse,
        "skip_link_enter": {"hash": "#conteudo", "focused_target": skip_target},
        "enter_activation": activated,
        "all_anchor_targets_exist": True,
        "focus_visible": True,
    }


def run_http_test(url: str, results_dir: Path, browser_executable: str | None = None) -> dict[str, Any]:
    try:
        import importlib.metadata
        playwright_version = importlib.metadata.version("playwright")
    except Exception:
        playwright_version = "unknown"

    result: dict[str, Any] = {
        "test_type": "real_http_playwright",
        "started_at": datetime.now(timezone.utc).isoformat(),
        "url": url,
        "project_root": str(ROOT),
        "tool_versions": {"playwright_python": playwright_version},
        "browser_executable_override": browser_executable,
        "requirements": {
            "real_http_navigation": "required",
            "page_set_content_substitute": False,
            "original_external_es_modules": True,
            "expected_palette_tokens": EXPECTED_TOKEN_COUNT,
        },
        "checks": {},
        "errors": [],
        "request_failures": [],
        "http_responses": [],
        "screenshots": [],
    }

    if playwright_version != EXPECTED_PLAYWRIGHT:
        result["errors"].append(
            f"Versão Playwright divergente: esperado {EXPECTED_PLAYWRIGHT}, encontrado {playwright_version}"
        )

    content_path = ROOT / "js" / "content.js"
    app_path = ROOT / "js" / "app.js"
    original_content = content_path.read_bytes()
    app_sha_before = hashlib.sha256(app_path.read_bytes()).hexdigest()
    backup_path = results_dir / "http" / "content.js.before-token-edit.bak"
    token_edit_started = False
    browser: Browser | None = None
    try:
        with sync_playwright() as playwright:
            launch_options = {"headless": True}
            if browser_executable:
                launch_options["executable_path"] = browser_executable
            browser = playwright.chromium.launch(**launch_options)
            result["tool_versions"]["chromium"] = browser.version
            context = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=1)
            page = context.new_page()

            page.on("console", lambda msg: result["errors"].append(f"console.{msg.type}: {msg.text}") if msg.type == "error" else None)
            page.on("pageerror", lambda error: result["errors"].append(f"pageerror: {error}"))
            page.on("requestfailed", lambda request: result["request_failures"].append({"url": request.url, "failure": request.failure}))
            page.on("response", lambda response: result["http_responses"].append({"url": response.url, "status": response.status}))

            response = page.goto(url, wait_until="networkidle", timeout=15000)
            assert_condition(response is not None and response.status == 200, f"index.html não respondeu 200: {response.status if response else 'sem resposta'}")
            page.wait_for_function("document.documentElement.dataset.foundationReady === 'true'", timeout=8000)

            expected_resources = ["css/style.css", "js/app.js", "js/content.js"]
            requests = page.evaluate("performance.getEntriesByType('resource').map(e => e.name)")
            resource_results = {}
            for resource in expected_resources:
                matching = [entry for entry in result["http_responses"] if resource in entry["url"]]
                resource_results[resource] = {
                    "requested": any(resource in item for item in requests),
                    "responses": matching,
                    "all_200": bool(matching) and all(item["status"] == 200 for item in matching),
                }
                assert_condition(resource_results[resource]["requested"], f"Recurso original não solicitado: {resource}")
                assert_condition(resource_results[resource]["all_200"], f"Recurso não respondeu 200: {resource} ({matching})")

            tokens = page.locator(".palette-token").count()
            assert_condition(tokens == EXPECTED_TOKEN_COUNT, f"Esperados 6 .palette-token, encontrados {tokens}")
            assert_condition(page.locator("audio").count() == 0, "Etapa 01 não deve conter elemento audio")
            assert_condition(page.locator("html").get_attribute("lang") == "pt-BR", "lang não está em pt-BR")
            assert_condition(page.locator("main#conteudo").get_attribute("tabindex") == "-1", "main deve ter tabindex=-1 para receber foco do skip link")

            result["checks"]["http_integration"] = {
                "status": "passed",
                "index_status": response.status,
                "document_title": page.title(),
                "lang": page.locator("html").get_attribute("lang"),
                "data_foundation_ready": page.locator("html").get_attribute("data-foundation-ready"),
                "palette_token_count": tokens,
                "audio_element_count": page.locator("audio").count(),
                "external_resources": resource_results,
            }

            responsive: list[dict[str, Any]] = []
            for name, width, height in VIEWPORTS:
                page.set_viewport_size({"width": width, "height": height})
                page.wait_for_timeout(120)
                dimensions = page.evaluate(
                    """() => ({innerWidth, innerHeight, documentWidth:document.documentElement.scrollWidth,
                               bodyWidth:document.body.scrollWidth, ready:document.documentElement.dataset.foundationReady,
                               palette:document.querySelectorAll('.palette-token').length})"""
                )
                no_overflow = dimensions["documentWidth"] <= width and dimensions["bodyWidth"] <= width
                assert_condition(no_overflow, f"Overflow horizontal em {name}: {dimensions}")
                screenshot = results_dir / "http" / f"{name}.png"
                screenshot.parent.mkdir(parents=True, exist_ok=True)
                page.screenshot(path=str(screenshot), full_page=True)
                responsive.append({"name": name, "width": width, "height": height, "horizontal_overflow": not no_overflow, "screenshot": str(screenshot)})
            result["checks"]["responsive_http"] = {"status": "passed", "viewports": responsive}
            result["screenshots"].extend(item["screenshot"] for item in responsive)

            keyboard = run_keyboard_checks(page)
            result["checks"]["keyboard_http"] = keyboard

            # Teste de edição real de content.js por HTTP, isolado em novos contextos para evitar cache de módulos.
            assert_condition(original_content.count(ORIGINAL_TOKEN) == 1, "Token original esperado não encontrado exatamente uma vez")
            edited_content = original_content.replace(ORIGINAL_TOKEN, TEMP_TOKEN, 1)
            backup_path.parent.mkdir(parents=True, exist_ok=True)
            backup_path.write_bytes(original_content)
            result["checks"]["token_edit_backup"] = {
                "backup_file": str(backup_path),
                "sha256": hashlib.sha256(original_content).hexdigest(),
                "app_js_sha256_before": app_sha_before,
            }
            try:
                content_path.write_bytes(edited_content)
                token_edit_started = True
                edit_context = browser.new_context(viewport={"width": 390, "height": 844})
                edit_page = edit_context.new_page()
                edit_errors: list[str] = []
                edit_page.on("console", lambda msg: edit_errors.append(msg.text) if msg.type == "error" else None)
                edit_page.on("pageerror", lambda error: edit_errors.append(str(error)))
                edit_page.goto(url, wait_until="networkidle", timeout=15000)
                edit_page.wait_for_function("document.documentElement.dataset.foundationReady === 'true'", timeout=8000)
                first_token = edit_page.locator(".palette-token").first
                visible_hex = first_token.locator(".token-hex").first.inner_text()
                swatch_color = first_token.locator(".token-swatch").evaluate("el => getComputedStyle(el).backgroundColor")
                assert_condition(visible_hex == "#123456", f"Alteração do token não apareceu: {visible_hex}")
                assert_condition(swatch_color == "rgb(18, 52, 86)", f"Swatch não refletiu o token editado: {swatch_color}")
                edit_capture = results_dir / "http" / "token-edit-temporario.png"
                edit_capture.parent.mkdir(parents=True, exist_ok=True)
                edit_page.screenshot(path=str(edit_capture), full_page=True)
                edit_context.close()
            finally:
                content_path.write_bytes(original_content)

            restored_context = browser.new_context(viewport={"width": 390, "height": 844})
            restored_page = restored_context.new_page()
            restored_page.goto(url, wait_until="networkidle", timeout=15000)
            restored_page.wait_for_function("document.documentElement.dataset.foundationReady === 'true'", timeout=8000)
            restored_hex = restored_page.locator(".palette-token").first.locator(".token-hex").first.inner_text()
            assert_condition(restored_hex == "#080D1A", f"Conteúdo original não foi restaurado na interface: {restored_hex}")
            assert_condition(content_path.read_bytes() == original_content, "js/content.js não voltou aos bytes originais")
            restored_capture = results_dir / "http" / "token-original-restaurado.png"
            restored_page.screenshot(path=str(restored_capture), full_page=True)
            restored_context.close()
            result["checks"]["token_edit_http"] = {
                "status": "passed",
                "file_changed": "js/content.js",
                "logic_file_modified": False,
                "temporary_value": "#123456",
                "temporary_visible_hex": visible_hex,
                "temporary_computed_swatch": swatch_color,
                "restored_visible_hex": restored_hex,
                "original_bytes_restored": content_path.read_bytes() == original_content,
                "app_js_unchanged": hashlib.sha256(app_path.read_bytes()).hexdigest() == app_sha_before,
                "temporary_screenshot": str(edit_capture),
                "restored_screenshot": str(restored_capture),
            }
            assert_condition(result["checks"]["token_edit_http"]["app_js_unchanged"], "js/app.js foi alterado durante o teste de tokens")
            result["screenshots"].extend([str(edit_capture), str(restored_capture)])
            backup_path.unlink(missing_ok=True)

            assert_condition(not result["errors"], f"Erros de console/exceções: {result['errors']}")
            assert_condition(not result["request_failures"], f"Falhas de requisição: {result['request_failures']}")
            result["checks"]["console_and_requests"] = {"status": "passed", "console_errors": [], "request_failures": []}
            context.close()
            result["status"] = "passed"

    except Exception as exc:
        error_text = f"{type(exc).__name__}: {exc}"
        result["errors"].append(error_text)
        if "ERR_BLOCKED_BY_ADMINISTRATOR" in error_text or "ERR_CONNECTION_REFUSED" in error_text or "Timeout" in error_text:
            result["status"] = "blocked_or_unavailable"
        else:
            result["status"] = "failed"
    finally:
        if token_edit_started and content_path.read_bytes() != original_content:
            content_path.write_bytes(original_content)
            result["cleanup"] = "js/content.js restored in finally"
        if backup_path.exists():
            if content_path.read_bytes() != original_content:
                content_path.write_bytes(backup_path.read_bytes())
            backup_path.unlink(missing_ok=True)
        # O context manager sync_playwright encerra Chromium ao sair do bloco,
        # inclusive quando a navegação falha; não chamar browser.close após fechar o loop.
        result["finished_at"] = datetime.now(timezone.utc).isoformat()
        write_json(results_dir / "http" / "http-playwright-results.json", result)

    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default=DEFAULT_URL, help=f"URL do servidor HTTP (padrão: {DEFAULT_URL})")
    parser.add_argument("--results-dir", type=Path, default=ROOT / "test-results", help="Diretório de evidências")
    parser.add_argument("--browser-executable", default=None, help="Caminho opcional para Chromium instalado no sistema; normalmente desnecessário após playwright install chromium")
    args = parser.parse_args()
    args.results_dir.mkdir(parents=True, exist_ok=True)
    report = run_http_test(args.url, args.results_dir, args.browser_executable)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["status"] == "passed" else 2


if __name__ == "__main__":
    raise SystemExit(main())
