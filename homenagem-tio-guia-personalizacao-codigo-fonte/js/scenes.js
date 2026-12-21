import { waitForMotion } from "./motion.js";

const SCENE_ENTER_MS = 1200;
const SCENE_EXIT_MS = 680;
const ENDING_FADE_MS = 4800;

/** Coordena as cenas sem recriar o DOM nem a única instância de áudio. */
export function createSceneController() {
  const scenes = new Map([...document.querySelectorAll("[data-scene]")].map((scene) => [scene.dataset.scene, scene]));
  let current = "opening";
  let transitionToken = 0;

  function focusScene(scene) {
    const heading = scene.querySelector("h1[tabindex='-1'], h1");
    const target = heading ?? scene;
    if (!target.hasAttribute("tabindex")) target.setAttribute("tabindex", "-1");
    target.focus({ preventScroll: true });
  }

  async function show(name, { focus = true, retainPrevious = false } = {}) {
    const next = scenes.get(name);
    if (!next) throw new Error(`Cena desconhecida: ${name}`);
    if (name === current) {
      if (focus) focusScene(next);
      return;
    }

    const token = ++transitionToken;
    const previous = scenes.get(current);
    if (previous && previous !== next) {
      previous.classList.remove("is-active", "is-entering", "is-leaving");
      previous.classList.add(retainPrevious ? "is-fading" : "is-leaving");
    }

    next.hidden = false;
    next.classList.remove("is-leaving", "is-fading");
    next.classList.add("is-active", "is-entering");
    current = name;
    document.documentElement.dataset.currentScene = name;

    if (focus) focusScene(next);

    if (retainPrevious && previous && previous !== next) {
      await Promise.all([
        waitForMotion(SCENE_ENTER_MS),
        waitForMotion(ENDING_FADE_MS)
      ]);
      if (token !== transitionToken) return;
      previous.hidden = true;
      previous.classList.remove("is-fading");
    } else {
      await waitForMotion(Math.max(SCENE_ENTER_MS, SCENE_EXIT_MS));
      if (token !== transitionToken) return;
      if (previous && previous !== next) {
        previous.hidden = true;
        previous.classList.remove("is-leaving");
      }
    }
    next.classList.remove("is-entering");
  }

  return { show, current: () => current };
}
