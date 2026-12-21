#!/usr/bin/env python3
"""Gera snapshots estáticos de layout; não executa nem testa o fluxo JavaScript/HTTP."""
from __future__ import annotations

import asyncio
import json
import os
import shutil
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "test-results" / "experience-preview" / "static-layout"


def source_with_inline_css() -> str:
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    styles = "\n".join((ROOT / "css" / name).read_text(encoding="utf-8") for name in [
        "style.css", "animations.css", "opening.css", "tunnel.css", "memories.css", "music-player.css", "letter.css"
    ])
    html = html.replace('    <link rel="stylesheet" href="css/style.css">', "")
    for name in ["animations.css", "opening.css", "tunnel.css", "memories.css", "music-player.css", "letter.css"]:
        html = html.replace(f'    <link rel="stylesheet" href="css/{name}">', "")
    html = html.replace('    <script type="module" src="js/app.js"></script>', "")
    html = html.replace("  </head>", f"    <style>{styles}</style>\n  </head>")
    return html


async def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    html = source_with_inline_css()
    layout_checks = []
    async with async_playwright() as p:
        executable = os.environ.get("CHROMIUM_PATH") or shutil.which("chromium") or shutil.which("chromium-browser")
        launch_options = {"headless": True, "args": ["--no-sandbox", "--disable-dev-shm-usage"]}
        if executable:
            launch_options["executable_path"] = executable
        browser = await p.chromium.launch(**launch_options)
        for width, height, label in [(1366, 900, "desktop"), (390, 844, "portrait"), (844, 390, "landscape")]:
            page = await browser.new_page(viewport={"width": width, "height": height}, reduced_motion="reduce")
            await page.set_content(html, wait_until="load")
            await page.add_style_tag(content="""
              body.preview-static .scene-tunnel .tunnel-content { opacity: 1 !important; animation: none !important; }
              body.preview-static .scene-tunnel .tunnel-light { opacity: 1 !important; transform: translate(-50%, -50%) scale(2.65) !important; }
              body.preview-static .scene-tunnel .tunnel-vignette { opacity: 1 !important; }
              body.preview-static .opening-message { opacity: 1 !important; animation: none !important; filter: none !important; transform: none !important; }
              body.preview-static .opening-button { opacity: 1 !important; visibility: visible !important; transform: none !important; animation: none !important; }
              body.preview-static .polaroid-frame { animation: none !important; }
              body.preview-static .ending-light { opacity: .42 !important; transform: scale(1) !important; }
              body.preview-static .wooden-box.is-opening .box-lid { transform: translateY(-58px) rotateX(62deg) rotateZ(-8deg) !important; }
              body.preview-static .envelope-art.is-opening .envelope-flap { transform: rotateX(180deg) !important; }
              body.preview-static .envelope-art.is-opening .envelope-letter { transform: translateY(-42%) !important; }
            """)
            await page.evaluate("""() => {
              document.body.classList.add('preview-static');
              for (const scene of document.querySelectorAll('[data-scene]')) {
                scene.classList.remove('is-active','is-entering','is-leaving','is-running','is-expanding');
                scene.hidden = true;
              }
              const memoryArea = document.querySelector('#memory-image-area');
              memoryArea.innerHTML = '<div class="photo-placeholder"><span class="photo-placeholder-symbol">◇</span><span>FOTOGRAFIA PENDENTE</span><small>Arquivo a ser inserido pelo responsável</small></div>';
              document.querySelector('#memory-card-title').textContent = '[Título da memória 01]';
              document.querySelector('#memory-card-caption').textContent = '[Legenda a ser fornecida]';
              document.querySelector('#memory-position').textContent = '01 / 04';
              document.querySelector('#player-track-title').textContent = '[Faixa pendente]';
              document.querySelector('#player-track-artist').textContent = '[Artista pendente]';
              document.querySelector('#letter-body').innerHTML = '<p>[O texto completo da carta será fornecido pelo responsável.]</p>';
              document.querySelector('#player-playlist').innerHTML = '<li><button class="playlist-item"><span class="playlist-number">01</span><span class="playlist-track-copy"><strong>[Nome da faixa pendente]</strong><small>[Artista pendente]</small></span><span class="playlist-item-state">PENDENTE</span></button></li><li><button class="playlist-item"><span class="playlist-number">02</span><span class="playlist-track-copy"><strong>[Nome da faixa pendente]</strong><small>[Artista pendente]</small></span><span class="playlist-item-state">PENDENTE</span></button></li>';
            }""")
            scenes = ["opening", "tunnel", "memories", "keepsake", "envelope", "letter", "ending"]
            for name in scenes:
                await page.evaluate("""(name) => {
                  const scene = document.querySelector(`[data-scene="${name}"]`);
                  scene.hidden = false;
                  scene.classList.add('is-active');
                  if (name === 'tunnel') {
                    scene.classList.add('is-running');
                    const button = document.querySelector('#tunnel-continue');
                    button.hidden = false;
                    button.classList.add('is-visible');
                  }
                  if (name === 'memories') {
                    document.querySelector('#memory-previous').disabled = true;
                  }
                  if (name === 'ending') document.body.classList.add('is-ending');
                }""", name)
                if name == "letter":
                    await page.evaluate("document.querySelector('#player-panel').hidden = false; document.querySelector('#player-panel').classList.add('is-open'); document.querySelector('#player-panel').setAttribute('aria-hidden','false'); document.querySelector('#player-expand').setAttribute('aria-expanded','true'); document.body.classList.add('player-panel-open')")
                    filename = f"{name}-{label}-player-expanded.png"
                else:
                    filename = f"{name}-{label}.png"
                await page.screenshot(path=OUT / filename, full_page=True)
                metrics = await page.evaluate("""() => {
                  const scene = document.querySelector('[data-scene].is-active');
                  const player = document.querySelector('.music-player').getBoundingClientRect();
                  return {
                    viewport: { width: innerWidth, height: innerHeight },
                    documentScrollWidth: document.documentElement.scrollWidth,
                    sceneClientWidth: scene.clientWidth,
                    sceneScrollWidth: scene.scrollWidth,
                    sceneOverflowX: getComputedStyle(scene).overflowX,
                    playerBounds: { left: player.left, right: player.right, bottom: player.bottom },
                    noHorizontalOverflow: document.documentElement.scrollWidth <= innerWidth && (scene.scrollWidth <= scene.clientWidth + 1 || ['hidden', 'clip'].includes(getComputedStyle(scene).overflowX)),
                    playerHorizontallyWithinViewport: player.left >= -1 && player.right <= innerWidth + 1
                  };
                }""")
                layout_checks.append({"scene": name, "viewport_label": label, "screenshot": filename, **metrics})
                if name == "memories":
                    await page.evaluate("""() => {
                      document.querySelector('#memory-position').textContent = '04 / 04';
                      document.querySelector('#memory-card-title').textContent = '[Título da memória 04]';
                      document.querySelector('#memory-previous').disabled = false;
                      document.querySelector('#memory-next').hidden = true;
                      document.querySelector('#memory-finish').hidden = false;
                    }""")
                    memory_filename = f"memories-last-{label}.png"
                    await page.screenshot(path=OUT / memory_filename, full_page=True)
                    memory_metrics = await page.evaluate("""() => {
                      const scene = document.querySelector('[data-scene].is-active');
                      const player = document.querySelector('.music-player').getBoundingClientRect();
                      return {
                        viewport: { width: innerWidth, height: innerHeight },
                        documentScrollWidth: document.documentElement.scrollWidth,
                        sceneClientWidth: scene.clientWidth,
                        sceneScrollWidth: scene.scrollWidth,
                        sceneOverflowX: getComputedStyle(scene).overflowX,
                        playerBounds: { left: player.left, right: player.right, bottom: player.bottom },
                        noHorizontalOverflow: document.documentElement.scrollWidth <= innerWidth && (scene.scrollWidth <= scene.clientWidth + 1 || ['hidden', 'clip'].includes(getComputedStyle(scene).overflowX)),
                        playerHorizontallyWithinViewport: player.left >= -1 && player.right <= innerWidth + 1
                      };
                    }""")
                    layout_checks.append({"scene": "memories-last", "viewport_label": label, "screenshot": memory_filename, **memory_metrics})
                if name == "keepsake":
                    await page.evaluate("document.querySelector('.wooden-box').classList.add('is-opening')")
                    await page.wait_for_timeout(20)
                    await page.screenshot(path=OUT / f"keepsake-opened-{label}.png", full_page=True)
                if name == "envelope":
                    await page.evaluate("document.querySelector('.envelope-art').classList.add('is-opening')")
                    await page.wait_for_timeout(20)
                    await page.screenshot(path=OUT / f"envelope-opened-{label}.png", full_page=True)
                await page.evaluate("""(name) => {
                  const scene = document.querySelector(`[data-scene="${name}"]`);
                  scene.classList.remove('is-active','is-running','is-expanding');
                  scene.hidden = true;
                  document.body.classList.remove('is-ending');
                  document.querySelector('#player-panel').hidden = true;
                  document.querySelector('#player-expand').setAttribute('aria-expanded','false');
                }""", name)
            await page.close()
        await browser.close()
    metrics_path = OUT / "static-layout-metrics.json"
    metrics_path.write_text(json.dumps({
        "method": "Playwright page.set_content with inlined project CSS and manually prepared scene states",
        "status": "passed" if all(item["noHorizontalOverflow"] and item["playerHorizontallyWithinViewport"] for item in layout_checks) else "failed",
        "checks": layout_checks,
        "limitations": [
            "Does not execute app.js or ES modules.",
            "Does not use the HTTP server.",
            "Does not validate scene transitions, audio playback, events or browser requests.",
            "Placeholder content is manually prepared for visual layout only."
        ]
    }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Static layout previews saved in {OUT}")
    print(f"Static layout metrics: {metrics_path}")
    print("These snapshots use page.set_content with inlined CSS and manually populated placeholders; they are not HTTP/runtime evidence.")


if __name__ == "__main__":
    asyncio.run(main())
