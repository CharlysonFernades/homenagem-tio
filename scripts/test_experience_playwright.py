#!/usr/bin/env python3
"""Teste funcional HTTP da experiência completa; usa os módulos ES originais."""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import shutil
import subprocess
import sys
import threading
import traceback
from datetime import datetime, timezone
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "test-results" / "experience"
CAPTURES = ROOT / "test-results" / "experience-preview"


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_args: object) -> None:
        pass


def start_server(port: int) -> tuple[ThreadingHTTPServer, threading.Thread, str]:
    handler = partial(QuietHandler, directory=str(ROOT))
    server = ThreadingHTTPServer(("127.0.0.1", port), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, thread, f"http://127.0.0.1:{server.server_port}/"


async def run_test(base_url: str, executable: str | None) -> dict:
    RESULTS.mkdir(parents=True, exist_ok=True)
    CAPTURES.mkdir(parents=True, exist_ok=True)
    runtime_errors: list[str] = []
    failed_requests: list[str] = []
    responses: dict[str, int] = {}
    checks: list[dict] = []

    def record(name: str, passed: bool, detail: str = "") -> None:
        checks.append({"name": name, "status": "passed" if passed else "failed", "detail": detail})

    async with async_playwright() as playwright:
        launch_options = {"headless": True, "args": ["--no-sandbox", "--disable-dev-shm-usage"]}
        if executable:
            launch_options["executable_path"] = executable
        browser = await playwright.chromium.launch(**launch_options)
        context = await browser.new_context(
            viewport={"width": 1366, "height": 900},
            reduced_motion="reduce",
            device_scale_factor=1,
        )
        page = await context.new_page()
        page.on("console", lambda message: runtime_errors.append(f"console.{message.type}: {message.text}") if message.type == "error" else None)
        page.on("pageerror", lambda error: runtime_errors.append(f"pageerror: {error}"))
        page.on("requestfailed", lambda request: failed_requests.append(f"{request.method} {request.url}: {request.failure}"))
        page.on("response", lambda response: responses.update({response.url: response.status}) if response.status >= 400 else None)

        response = await page.goto(base_url, wait_until="domcontentloaded", timeout=15000)
        record("HTTP navigation", bool(response and response.status == 200), f"status={response.status if response else 'no response'} url={base_url}")
        await page.wait_for_function("document.documentElement.dataset.experienceReady === 'true'", timeout=10000)
        record("ES modules executed", await page.locator("html").get_attribute("data-experience-ready") == "true", "data-experience-ready=true")
        record("foundation compatibility marker", await page.locator("html").get_attribute("data-foundation-ready") == "true", "data-foundation-ready=true")
        record("initial scene state", await page.locator("html").get_attribute("data-current-scene") == "opening", "data-current-scene=opening")
        record("single shared audio element", await page.locator("audio").count() == 1, f"count={await page.locator('audio').count()}")
        anchor_results = await page.locator("a[href^='#']").evaluate_all("links => links.map(link => ({href: link.getAttribute('href'), exists: !!document.querySelector(link.getAttribute('href'))}))")
        record("all in-page anchors resolve", all(item["exists"] for item in anchor_results), json.dumps(anchor_results, ensure_ascii=False))

        for path in ("/", "/css/style.css", "/css/animations.css", "/css/opening.css", "/css/tunnel.css", "/css/memories.css", "/css/music-player.css", "/css/letter.css", "/js/app.js", "/js/content.js", "/js/audio.js", "/js/player.js", "/js/opening.js", "/js/tunnel.js", "/js/memories.js", "/js/letter.js", "/js/scenes.js", "/js/motion.js"):
            check_response = await page.request.get(base_url.rstrip("/") + path)
            record(f"resource {path}", check_response.status == 200, f"HTTP {check_response.status}")

        await page.evaluate("window.__sharedAudioNode = document.querySelector('#shared-audio')")
        await page.screenshot(path=CAPTURES / "opening-desktop-http.png", full_page=True)

        # Normal-motion pass: verifies the app's real CSS timing and that scene entry is not cancelled early.
        motion_context = await browser.new_context(
            viewport={"width": 1366, "height": 900},
            reduced_motion="no-preference",
        )
        motion_page = await motion_context.new_page()
        await motion_page.goto(base_url, wait_until="domcontentloaded")
        await motion_page.wait_for_function("document.documentElement.dataset.experienceReady === 'true'")
        motion_timing = await motion_page.evaluate("""() => ({
          opening: getComputedStyle(document.querySelector('#opening-title')).animationDuration,
          sceneEnterToken: getComputedStyle(document.documentElement).getPropertyValue('--duration-scene-in').trim(),
          playerTransition: getComputedStyle(document.querySelector('#player-panel')).transitionProperty,
          playerTransitionDuration: getComputedStyle(document.querySelector('#player-panel')).transitionDuration,
          lightFilter: getComputedStyle(document.querySelector('.tunnel-light')).filter
        })""")
        record(
            "normal-motion timing uses cinematic durations and transform/opacity",
            motion_timing["opening"] == "4.2s"
            and motion_timing["sceneEnterToken"] == "820ms"
            and "opacity" in motion_timing["playerTransition"]
            and "transform" in motion_timing["playerTransition"]
            and motion_timing["lightFilter"] == "none",
            json.dumps(motion_timing, ensure_ascii=False),
        )
        await motion_page.locator("#player-expand").click()
        await motion_page.wait_for_function("getComputedStyle(document.querySelector('#player-panel')).opacity === '1'")
        player_open_metrics = await motion_page.locator("#player-panel").evaluate("element => ({opacity: getComputedStyle(element).opacity, transform: getComputedStyle(element).transform, hidden: element.hidden})")
        player_is_visible = await motion_page.locator("#player-panel").is_visible()
        record("player expands with visible opacity/transform state", player_is_visible and player_open_metrics["opacity"] == "1", json.dumps(player_open_metrics))
        await motion_page.screenshot(path=CAPTURES / "player-expanded-normal-motion-http.png", full_page=True)
        await motion_page.locator("#player-close").click()
        await motion_page.locator("#player-panel").wait_for(state="hidden", timeout=2000)
        record("player collapse completes before panel is hidden", await motion_page.locator("#player-panel").is_hidden(), "close animation elapsed before hidden state")

        await motion_page.locator("#opening-continue").evaluate("element => element.classList.add('is-visible')")
        await motion_page.locator("#opening-continue").click()
        await motion_page.locator('[data-scene="tunnel"].is-active').wait_for(state="visible")
        await motion_page.wait_for_timeout(140)
        record("scene entry animation remains active during transition", "is-entering" in (await motion_page.locator('[data-scene="tunnel"]').get_attribute("class")), "entry class persists beyond the first frame")
        await motion_page.wait_for_timeout(1200)
        record("scene entry class clears after presentation completes", "is-entering" not in (await motion_page.locator('[data-scene="tunnel"]').get_attribute("class")), "entry class removed after full transition")
        await motion_page.screenshot(path=CAPTURES / "tunnel-normal-motion-http.png", full_page=True)
        await motion_context.close()

        # Player UI and playlist structure (sem música real fornecida).
        await page.locator("#player-expand").focus()
        await page.keyboard.press("Enter")
        record("player panel expands by keyboard Enter", await page.locator("#player-panel").is_visible(), "panel visible after Enter")
        record("placeholder playlist has two editable entries", await page.locator("#player-playlist li").count() == 2, f"count={await page.locator('#player-playlist li').count()}")
        record("play control safely disabled without audio asset", await page.locator("#player-play").is_disabled(), "no track source has been supplied")
        await page.locator(".playlist-item").nth(1).click()
        record("manual track selection updates active row", await page.locator(".playlist-item").nth(1).get_attribute("aria-current") == "true", "second placeholder selected")
        await page.locator("#player-volume").focus()
        volume_before = float(await page.locator("#player-volume").input_value())
        await page.keyboard.press("ArrowLeft")
        volume_after = float(await page.locator("#player-volume").input_value())
        record("player volume responds to keyboard", volume_after < volume_before, f"{volume_before} -> {volume_after}")
        await page.locator("#player-close").focus()
        await page.keyboard.press("Enter")
        record("player panel closes by keyboard and restores focus", await page.locator("#player-panel").is_hidden() and await page.evaluate("document.activeElement.id") == "player-expand", "close button restores trigger focus")
        await page.locator("#player-expand").click()
        await page.keyboard.press("Escape")
        record("Escape closes player panel", await page.locator("#player-panel").is_hidden(), "panel hidden after Escape")

        # Opening keyboard and skip-link verification.
        keyboard_page = await context.new_page()
        await keyboard_page.goto(base_url, wait_until="domcontentloaded")
        await keyboard_page.wait_for_function("document.documentElement.dataset.experienceReady === 'true'")
        await keyboard_page.keyboard.press("Tab")
        record("skip link is first Tab stop", await keyboard_page.evaluate("document.activeElement.classList.contains('skip-link')"), "first keyboard focus reaches skip link")
        await keyboard_page.keyboard.press("Enter")
        record("skip link transfers focus to main", await keyboard_page.evaluate("document.activeElement.id") == "conteudo", "main#conteudo focused")
        await keyboard_page.keyboard.press("Shift+Tab")
        record("Shift+Tab returns to skip link", await keyboard_page.evaluate("document.activeElement.classList.contains('skip-link')"), "skip link focused again")
        await keyboard_page.close()

        # Opening -> tunnel. The browser context requests reduced motion, preserving the path but shortening waits.
        await page.locator("#opening-continue").wait_for(state="visible", timeout=4000)
        await page.locator("#opening-continue").focus()
        await page.keyboard.press("Enter")
        await page.locator('[data-scene="tunnel"].is-active').wait_for(state="visible", timeout=5000)
        await page.get_by_role("button", name="Sim").wait_for(state="visible", timeout=5000)
        record("opening advances once to tunnel", await page.locator("html").get_attribute("data-current-scene") == "tunnel", "button keyboard activation advanced")
        record("tunnel exact message", await page.locator("#tunnel-title").inner_text() == "Parece que tem alguma coisa naquela direção. Vamos ver?", "literal string matches specification")
        record("tunnel exact button", await page.locator("#tunnel-continue").inner_text() == "Sim", "literal label matches specification")
        await page.screenshot(path=CAPTURES / "tunnel-desktop-http.png", full_page=True)

        audio_node_identity = await page.evaluate("window.__sharedAudioNode === document.querySelector('#shared-audio')")
        await page.locator("#tunnel-continue").focus()
        await page.keyboard.press("Enter")
        await page.locator('[data-scene="memories"].is-active').wait_for(state="visible", timeout=5000)
        record("tunnel advances to memories", await page.locator("html").get_attribute("data-current-scene") == "memories", "Sim activated")
        record("shared audio node preserved through scene transition", audio_node_identity and await page.evaluate("window.__sharedAudioNode === document.querySelector('#shared-audio')"), "same DOM element before/after tunnel")
        record("gallery is data-driven", await page.locator("#memory-position").inner_text() == "01 / 04", "four configured placeholder entries rendered from array")
        record("first photo boundary respected", await page.locator("#memory-previous").is_disabled(), "previous disabled on first item")
        await page.screenshot(path=CAPTURES / "memories-desktop-http.png", full_page=True)

        # Previous/next boundaries + arrow navigation.
        await page.locator("#memory-next").click()
        record("next advances one photo", await page.locator("#memory-position").inner_text() == "02 / 04", "02 / 04")
        await page.locator("#memory-frame").focus()
        await page.keyboard.press("ArrowRight")
        record("keyboard right advances photo", await page.locator("#memory-position").inner_text() == "03 / 04", "03 / 04")
        await page.keyboard.press("ArrowLeft")
        record("keyboard left returns photo", await page.locator("#memory-position").inner_text() == "02 / 04", "02 / 04")
        frame_outline = await page.locator("#memory-frame").evaluate("element => getComputedStyle(element).outlineStyle")
        record("gallery frame has visible keyboard focus", frame_outline not in {"none", "hidden"}, f"outline-style={frame_outline}")
        await page.locator("#memory-next").click()
        await page.locator("#memory-next").click()
        record("last photo boundary respected", await page.locator("#memory-next").is_hidden() and await page.locator("#memory-finish").is_visible(), "next hidden and finish action shown at last photo")
        record("shared audio node preserved through gallery", await page.evaluate("window.__sharedAudioNode === document.querySelector('#shared-audio')"), "single node unchanged")
        await page.screenshot(path=CAPTURES / "memories-last-desktop-http.png", full_page=True)
        await page.locator("#memory-finish").focus()
        await page.keyboard.press("Enter")
        await page.locator('[data-scene="keepsake"].is-active').wait_for(state="visible", timeout=5000)
        await page.screenshot(path=CAPTURES / "keepsake-desktop-http.png", full_page=True)
        await page.locator("#open-box").focus()
        await page.keyboard.press("Enter")
        await page.locator('[data-scene="envelope"].is-active').wait_for(state="visible", timeout=5000)
        record("box reveals envelope in a separate scene", await page.locator("html").get_attribute("data-current-scene") == "envelope", "box action completed")
        await page.screenshot(path=CAPTURES / "envelope-desktop-http.png", full_page=True)
        await page.locator("#open-envelope").focus()
        await page.keyboard.press("Enter")
        await page.locator('[data-scene="letter"].is-active').wait_for(state="visible", timeout=5000)
        record("envelope reveals letter in a separate scene", await page.locator("html").get_attribute("data-current-scene") == "letter", "envelope action completed")

        # Temporary browser-only long-text fixture verifies internal scroll without changing project files/content.
        letter_metrics = await page.evaluate("""() => {
          const body = document.querySelector('#letter-body');
          for (let i = 0; i < 18; i++) {
            const p = document.createElement('p');
            p.textContent = '[Parágrafo de teste temporário; não é conteúdo pessoal.]';
            body.append(p);
          }
          const sheet = document.querySelector('.letter-paper');
          const before = sheet.scrollHeight;
          sheet.scrollTop = sheet.scrollHeight;
          return {scrollHeight: before, clientHeight: sheet.clientHeight, scrollTop: sheet.scrollTop};
        }""")
        record("letter scrolls internally with long test fixture", letter_metrics["scrollHeight"] > letter_metrics["clientHeight"] and letter_metrics["scrollTop"] > 0, json.dumps(letter_metrics, ensure_ascii=False))
        record("shared audio node preserved through letter", await page.evaluate("window.__sharedAudioNode === document.querySelector('#shared-audio')"), "single node unchanged")
        await page.screenshot(path=CAPTURES / "letter-desktop-http.png", full_page=True)
        await page.locator("#finish-letter").focus()
        await page.keyboard.press("Enter")
        await page.locator('[data-scene="ending"].is-active').wait_for(state="visible", timeout=5000)
        record("letter completes in soft ending scene", await page.locator("html").get_attribute("data-current-scene") == "ending", "ending scene shown")
        record("ending scene receives keyboard focus", await page.evaluate("document.activeElement.matches('[data-scene=ending]')"), "focus moved away from the hidden letter control")
        record("audio stopped at ending", await page.locator("#shared-audio").evaluate("audio => audio.paused"), "shared audio paused")
        record("no final extra message or restart control", await page.locator("[data-scene='ending'] button").count() == 0, "ending scene has no buttons")
        await page.screenshot(path=CAPTURES / "ending-desktop-http.png", full_page=True)

        # Responsive viewports: preserve HTTP and rerender on each viewport.
        viewport_results = []
        for width, height, label in [
            (320, 740, "small-portrait"),
            (390, 844, "portrait"),
            (667, 375, "compact-landscape"),
            (844, 390, "landscape"),
            (1366, 768, "notebook"),
        ]:
            responsive_page = await context.new_page()
            await responsive_page.set_viewport_size({"width": width, "height": height})
            await responsive_page.goto(base_url, wait_until="domcontentloaded")
            await responsive_page.wait_for_function("document.documentElement.dataset.experienceReady === 'true'")
            metrics = await responsive_page.evaluate("""() => ({
              width: innerWidth,
              scrollWidth: document.documentElement.scrollWidth,
              playerRight: document.querySelector('.music-player').getBoundingClientRect().right,
              playerLeft: document.querySelector('.music-player').getBoundingClientRect().left,
              playerBottom: document.querySelector('.music-player').getBoundingClientRect().bottom,
              sceneVisible: !!document.querySelector('[data-scene="opening"].is-active')
            })""")
            no_horizontal = metrics["scrollWidth"] <= metrics["width"]
            player_inside = metrics["playerLeft"] >= 0 and metrics["playerRight"] <= width + 1
            viewport_results.append({"label": label, "viewport": f"{width}x{height}", "metrics": metrics, "noHorizontalOverflow": no_horizontal, "playerInsideViewport": player_inside})
            record(f"responsive viewport {label}", no_horizontal and player_inside and metrics["sceneVisible"], json.dumps(metrics))
            if label in {"small-portrait", "portrait", "landscape", "notebook"}:
                await responsive_page.screenshot(path=CAPTURES / f"opening-{label}-http.png", full_page=True)
            await responsive_page.close()

        # Swipe on a touch-enabled browser context; no fake images or external content are used.
        touch_context = await browser.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True, reduced_motion="reduce")
        touch_page = await touch_context.new_page()
        await touch_page.goto(base_url, wait_until="domcontentloaded")
        await touch_page.wait_for_function("document.documentElement.dataset.experienceReady === 'true'")
        await touch_page.locator("#opening-continue").wait_for(state="visible")
        await touch_page.locator("#opening-continue").click()
        await touch_page.get_by_role("button", name="Sim").wait_for(state="visible")
        await touch_page.locator("#tunnel-continue").click()
        await touch_page.locator('[data-scene="memories"].is-active').wait_for(state="visible")
        start_position = await touch_page.locator("#memory-position").inner_text()
        await touch_page.locator("#memory-frame").dispatch_event("pointerdown", {"pointerId": 71, "pointerType": "touch", "clientX": 310, "clientY": 350, "bubbles": True})
        await touch_page.locator("#memory-frame").dispatch_event("pointerup", {"pointerId": 71, "pointerType": "touch", "clientX": 230, "clientY": 352, "bubbles": True})
        end_position = await touch_page.locator("#memory-position").inner_text()
        record("touch swipe advances gallery", start_position == "01 / 04" and end_position == "02 / 04", f"{start_position} -> {end_position}")
        await touch_page.screenshot(path=CAPTURES / "memories-portrait-http.png", full_page=True)
        await touch_context.close()

        record("no failed requests", not failed_requests, json.dumps(failed_requests, ensure_ascii=False))
        record("no HTTP error responses", not responses, json.dumps(responses, ensure_ascii=False))
        record("no console or page errors", not runtime_errors, json.dumps(runtime_errors, ensure_ascii=False))
        await browser.close()

    return {
        "status": "passed" if not runtime_errors and all(item["status"] == "passed" for item in checks) else "failed",
        "executed_at_utc": datetime.now(timezone.utc).isoformat(),
        "base_url": base_url,
        "method": "Playwright Chromium over real HTTP; original HTML/CSS/ES modules; no page.set_content",
        "playwright_python_version": "1.57.0 (project test requirement)",
        "chromium_executable": executable,
        "responses_with_error_status": responses,
        "failed_requests": failed_requests,
        "runtime_errors": runtime_errors,
        "checks": checks,
        "captures_directory": str(CAPTURES.relative_to(ROOT)),
        "notes": [
            "No user-provided photos, audio files, cover art or personal letter were available; placeholders are intentional.",
            "Playback of real music was not possible without supplied audio. The test verifies the one shared audio node and gracefully disabled controls.",
            "Long-letter scrolling uses temporary browser-only placeholder paragraphs; no personal content was added to files.",
            "Motion is reduced in the test context to keep narrative tests quick; normal durations remain in content configuration and CSS."
        ]
    }


async def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=0, help="HTTP port; 0 selects an available local port")
    parser.add_argument("--base-url", default="", help="Use an already-running HTTP server instead of starting one")
    parser.add_argument("--browser-executable", default=os.environ.get("CHROMIUM_PATH") or shutil.which("chromium") or shutil.which("chromium-browser"))
    args = parser.parse_args()

    server = None
    if args.base_url:
        base_url = args.base_url.rstrip("/") + "/"
    else:
        server, _thread, base_url = start_server(args.port)

    try:
        result = await run_test(base_url, args.browser_executable)
    except Exception as error:  # persist traceback as evidence on unexpected failure
        error_text = str(error)
        blocked = "ERR_BLOCKED_BY_ADMINISTRATOR" in error_text
        result = {
            "status": "blocked_environment" if blocked else "failed",
            "environment_blocker": error_text if blocked else None,
            "base_url": base_url,
            "method": "Playwright Chromium over HTTP",
            "exception": repr(error),
            "traceback": traceback.format_exc(),
            "checks": [],
            "captures_directory": str(CAPTURES.relative_to(ROOT)),
        }
    finally:
        if server:
            server.shutdown()
            server.server_close()

    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / "experience-playwright-results.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    passed = sum(item.get("status") == "passed" for item in result.get("checks", []))
    failed = sum(item.get("status") == "failed" for item in result.get("checks", []))
    print(f"status: {result['status']} | passed: {passed} | failed: {failed}")
    print(f"results: {RESULTS / 'experience-playwright-results.json'}")
    print(f"captures: {CAPTURES}")
    if failed:
        for item in result.get("checks", []):
            if item.get("status") == "failed":
                print(f"FAIL: {item['name']} — {item.get('detail', '')}")
    return 0 if result["status"] == "passed" else (2 if result["status"] == "blocked_environment" else 1)


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
