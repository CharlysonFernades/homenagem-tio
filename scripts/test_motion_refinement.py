#!/usr/bin/env python3
"""Benchmark complementar das animações CSS; não substitui teste HTTP da aplicação."""
from __future__ import annotations

import asyncio
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[1]
CSS_FILES = [
    "css/style.css",
    "css/animations.css",
    "css/opening.css",
    "css/tunnel.css",
    "css/memories.css",
    "css/music-player.css",
    "css/letter.css",
]
RESULT = ROOT / "test-results" / "motion-refinement" / "motion-profile-results.json"
CAPTURES = ROOT / "test-results" / "motion-refinement"


def build_document() -> str:
    styles = "\n".join((ROOT / name).read_text(encoding="utf-8") for name in CSS_FILES)
    return f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<style>{styles}</style></head><body class="experience-body">
<main class="experience-main">
  <section class="scene scene-opening is-active is-entering" data-scene="opening">
    <div class="opening-atmosphere"></div><div class="opening-content">
      <p class="scene-eyebrow">HOMENAGEM MEMORIAL</p><h1 class="opening-message">[Mensagem inicial pendente]</h1>
      <button class="button button-light opening-button is-visible">[Botão pendente]</button>
    </div>
  </section>
  <section class="scene scene-tunnel" data-scene="tunnel" hidden>
    <div class="tunnel-vignette"></div><div class="tunnel-light"></div><div class="tunnel-content">
      <p class="scene-eyebrow">UM CAMINHO DE LUZ</p><h1 class="tunnel-message">Parece que tem alguma coisa naquela direção. Vamos ver?</h1>
    </div>
  </section>
  <section class="scene scene-memories" data-scene="memories" hidden>
    <div class="memories-layout"><div class="polaroid-frame"><div class="photo-area"><div class="photo-placeholder">FOTOGRAFIA PENDENTE</div></div><div class="polaroid-caption"><p class="memory-card-title">[Título pendente]</p><p class="memory-card-caption">[Legenda pendente]</p></div></div></div>
  </section>
  <section class="scene scene-keepsake" data-scene="keepsake" hidden><div class="keepsake-content">
    <h1>Uma caixa</h1><div class="wooden-box"><div class="box-lid"></div><div class="box-body"></div></div>
  </div></section>
  <section class="scene scene-envelope" data-scene="envelope" hidden><div class="envelope-content">
    <h1>Um envelope</h1><div class="envelope-art"><div class="envelope-back"></div><div class="envelope-letter"></div><div class="envelope-front"></div><div class="envelope-flap"></div></div>
  </div></section>
  <section class="scene scene-letter" data-scene="letter" hidden><div class="letter-scene-content">
    <article class="letter-paper"><div class="letter-paper-inner"><p class="letter-overline">UMA CARTA</p><h1>[Título pendente]</h1><div class="letter-body">[Carta pendente]</div></div></article>
    <p class="letter-instruction">Texto ainda não fornecido.</p><button class="button button-paper">Concluir leitura</button>
  </div></section>
  <aside class="music-player"><div class="player-mini"><span>Player</span></div>
    <section class="player-panel" hidden><div class="player-panel-header"><h2>Trilha sonora</h2></div><p class="player-status">Arquivos pendentes</p><ol class="playlist-list"><li class="playlist-item">[Faixa pendente]</li></ol></section>
  </aside>
</main><section class="scene scene-ending" data-scene="ending" hidden><div class="ending-light"></div></section>
</body></html>"""


async def sample_frames(page, duration_ms: int = 700) -> dict:
    return await page.evaluate("""async (duration) => {
      const deltas = [];
      const start = performance.now();
      let previous = start;
      return await new Promise(resolve => {
        function tick(now) {
          const delta = now - previous;
          previous = now;
          if (now - start > 120) deltas.push(delta);
          if (now - start >= duration) {
            const sorted = [...deltas].sort((a, b) => a - b);
            const percentile = (p) => sorted[Math.min(sorted.length - 1, Math.floor(sorted.length * p))] || 0;
            resolve({
              frameCount: deltas.length,
              meanFrameMs: deltas.reduce((sum, value) => sum + value, 0) / Math.max(1, deltas.length),
              p95FrameMs: percentile(0.95),
              maxFrameMs: Math.max(...deltas),
              approximateFps: deltas.length / ((now - start - 120) / 1000)
            });
          } else requestAnimationFrame(tick);
        }
        requestAnimationFrame(tick);
      });
    }""", duration_ms)


async def activate_scenario(page, scenario: str) -> None:
    await page.evaluate("""scenario => {
      document.body.classList.remove('is-ending', 'player-panel-open');
      document.querySelectorAll('[data-scene]').forEach(scene => {
        scene.hidden = true;
        scene.classList.remove('is-active', 'is-entering', 'is-leaving', 'is-fading', 'is-running', 'is-expanding');
      });
      document.querySelector('.wooden-box').classList.remove('is-opening');
      document.querySelector('.envelope-art').classList.remove('is-opening');
      document.querySelector('.polaroid-frame').classList.remove('is-changing');
      document.querySelector('.player-panel').classList.remove('is-open', 'is-closing');
      document.querySelector('.player-panel').hidden = true;

      const scene = document.querySelector(`[data-scene="${scenario}"]`);
      if (scene) {
        scene.hidden = false;
        scene.classList.add('is-active', 'is-entering');
      }
      if (scenario === 'tunnel') scene.classList.add('is-running');
      if (scenario === 'memories') document.querySelector('.polaroid-frame').classList.add('is-changing');
      if (scenario === 'keepsake') document.querySelector('.wooden-box').classList.add('is-opening');
      if (scenario === 'envelope') document.querySelector('.envelope-art').classList.add('is-opening');
      if (scenario === 'ending') {
        document.body.classList.add('is-ending');
        const letter = document.querySelector('[data-scene=letter]');
        letter.hidden = false;
        letter.classList.add('is-active', 'is-fading');
      }
      if (scenario === 'player') {
        document.querySelector('[data-scene="opening"]').hidden = false;
        document.querySelector('[data-scene="opening"]').classList.add('is-active');
        const panel = document.querySelector('.player-panel');
        panel.hidden = false;
        panel.classList.add('is-open');
        document.body.classList.add('player-panel-open');
      }
    }""", scenario)
    await page.evaluate("() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))")


async def main() -> int:
    CAPTURES.mkdir(parents=True, exist_ok=True)
    results = {"status": "passed", "method": "CSS-only fixture via page.set_content; not an HTTP integration test", "executed_at_utc": datetime.now(timezone.utc).isoformat(), "viewports": []}
    html = build_document()
    async with async_playwright() as playwright:
        executable = shutil.which("chromium") or shutil.which("chromium-browser")
        if not executable:
            candidate = Path(playwright.chromium.executable_path)
            fallback = candidate.parents[2] / "chrome-linux64" / "chrome"
            if fallback.exists():
                executable = str(fallback)
        launch_options = {"headless": True, "args": ["--no-sandbox", "--disable-dev-shm-usage"]}
        if executable:
            launch_options["executable_path"] = executable
        browser = await playwright.chromium.launch(**launch_options)
        scenarios = ["opening", "tunnel", "memories", "keepsake", "envelope", "letter", "ending", "player"]
        for width, height, label in [(390, 844, "portrait"), (844, 390, "landscape"), (1366, 768, "notebook")]:
            page = await browser.new_page(viewport={"width": width, "height": height}, reduced_motion="no-preference")
            await page.set_content(html, wait_until="load")
            style_check = await page.evaluate("""() => {
              const get = selector => getComputedStyle(document.querySelector(selector));
              const transition = get('.player-panel');
              const light = get('.tunnel-light');
              return {
                openingDuration: get('.opening-message').animationDuration,
                sceneEnterDuration: get('.scene-opening').animationDuration,
                envelopeFlapTransition: get('.envelope-flap').transitionDuration,
                playerTransitionProperties: transition.transitionProperty,
                playerTransitionDuration: transition.transitionDuration,
                lightFilter: light.filter,
                lightShadow: light.boxShadow,
                playerBackdropFilter: get('.music-player').backdropFilter
              };
            }""")
            scenario_profiles = []
            for scenario in scenarios:
                await activate_scenario(page, scenario)
                pacing = await sample_frames(page)
                scenario_style = await page.evaluate("""scenario => {
                  const style = selector => getComputedStyle(document.querySelector(selector));
                  if (scenario === 'opening') return {
                    messageAnimation: style('.opening-message').animationName,
                    messageDuration: style('.opening-message').animationDuration,
                    buttonAnimation: style('.opening-button').animationName
                  };
                  if (scenario === 'tunnel') return {
                    lightAnimation: style('.tunnel-light').animationName,
                    lightDuration: style('.tunnel-light').animationDuration,
                    vignetteAnimation: style('.tunnel-vignette').animationName,
                    vignetteDuration: style('.tunnel-vignette').animationDuration,
                    filter: style('.tunnel-light').filter
                  };
                  if (scenario === 'memories') return {
                    frameAnimation: style('.polaroid-frame').animationName,
                    frameDuration: style('.polaroid-frame').animationDuration,
                    photoAnimation: style('.photo-placeholder').animationName
                  };
                  if (scenario === 'keepsake') return {
                    lidAnimation: style('.box-lid').animationName,
                    lidDuration: style('.box-lid').animationDuration
                  };
                  if (scenario === 'envelope') return {
                    flapTransition: style('.envelope-flap').transitionDuration,
                    letterTransition: style('.envelope-letter').transitionDuration
                  };
                  if (scenario === 'letter') return {
                    paperAnimation: style('.letter-paper').animationName,
                    paperDuration: style('.letter-paper').animationDuration
                  };
                  if (scenario === 'ending') return {
                    sceneTransition: style('.scene-letter').transitionDuration,
                    endingAnimation: style('.ending-light').animationName,
                    endingDuration: style('.ending-light').animationDuration
                  };
                  if (scenario === 'player') return {
                    panelTransition: style('.player-panel').transitionDuration,
                    panelProperties: style('.player-panel').transitionProperty,
                    panelOpacity: style('.player-panel').opacity
                  };
                  return {};
                }""", scenario)
                scenario_profiles.append({"scenario": scenario, "activeStyles": scenario_style, "framePacing": pacing})
                if label == "notebook":
                    await page.screenshot(path=str(CAPTURES / f"motion-{scenario}-notebook.png"), full_page=True)
            active = {item["scenario"]: item["activeStyles"] for item in scenario_profiles}
            checks = {
                "opening_message_fade_is_4_2s": active["opening"].get("messageAnimation") == "opening-reveal" and active["opening"].get("messageDuration") == "4.2s",
                "opening_button_has_arrival_motion": active["opening"].get("buttonAnimation") == "button-arrive",
                "scene_transition_is_820ms": style_check["sceneEnterDuration"] == "0.82s",
                "tunnel_light_and_vignette_are_4_8s": active["tunnel"].get("lightDuration") == "4.8s" and active["tunnel"].get("vignetteDuration") == "4.8s",
                "tunnel_light_has_no_blur_or_external_shadow": active["tunnel"].get("filter") == "none" and style_check["lightShadow"] == "none",
                "player_avoids_backdrop_filter": style_check["playerBackdropFilter"] == "none",
                "memory_frame_and_photo_animate": active["memories"].get("frameAnimation") == "memory-arrive" and active["memories"].get("photoAnimation") == "photo-settle",
                "box_lid_opens_over_4_8s": active["keepsake"].get("lidAnimation") == "box-lid-open" and active["keepsake"].get("lidDuration") == "4.8s",
                "envelope_motion_is_staggered": active["envelope"].get("flapTransition") == "2.8s" and active["envelope"].get("letterTransition") == "3.9s",
                "letter_paper_has_presentation_motion": active["letter"].get("paperAnimation") == "letter-present" and active["letter"].get("paperDuration") == "1.18s",
                "ending_keeps_4_8s_fade": all(value.strip() == "4.8s" for value in active["ending"].get("sceneTransition", "").split(",")) and active["ending"].get("endingDuration") == "4.8s",
                "player_uses_opacity_and_transform": "opacity" in active["player"].get("panelProperties", "") and "transform" in active["player"].get("panelProperties", ""),
            }
            passed = all(checks.values())
            results["viewports"].append({"label": label, "viewport": f"{width}x{height}", "checks": checks, "computedStyles": style_check, "scenarioFramePacing": scenario_profiles, "status": "passed" if passed else "failed"})
            if not passed:
                results["status"] = "failed"
            await page.close()

        reduced_context = await browser.new_context(viewport={"width": 390, "height": 844}, reduced_motion="reduce")
        reduced_page = await reduced_context.new_page()
        await reduced_page.set_content(html, wait_until="load")
        reduced = await reduced_page.evaluate("""() => ({
          opening: getComputedStyle(document.querySelector('.opening-message')).animationDuration,
          scene: getComputedStyle(document.querySelector('.scene-opening')).animationDuration,
          player: getComputedStyle(document.querySelector('.player-panel')).transitionDuration
        })""")
        reduced_pass = all(float(value.removesuffix("s")) <= 0.001 for value in reduced.values())
        results["reducedMotion"] = {"computed": reduced, "status": "passed" if reduced_pass else "failed"}
        if not reduced_pass:
            results["status"] = "failed"
        await reduced_context.close()
        await browser.close()

    RESULT.parent.mkdir(parents=True, exist_ok=True)
    RESULT.write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": results["status"], "result": str(RESULT.relative_to(ROOT)), "viewports": len(results["viewports"]), "reducedMotion": results["reducedMotion"]["status"]}, ensure_ascii=False))
    return 0 if results["status"] == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
