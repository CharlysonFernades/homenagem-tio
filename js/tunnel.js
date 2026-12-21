import { motionDuration, waitForMotion } from "./motion.js";

export function initializeTunnel({ content, onComplete }) {
  const stage = document.querySelector(".scene-tunnel");
  const message = document.querySelector("#tunnel-title");
  const button = document.querySelector("#tunnel-continue");
  if (!stage || !message || !button) throw new Error("Estrutura do túnel incompleta.");

  message.textContent = content.message;
  stage.style.setProperty("--tunnel-duration", `${content.durationMs}ms`);
  button.textContent = content.buttonLabel;
  let running = false;

  async function start() {
    if (running) return;
    running = true;
    stage.classList.remove("is-expanding");
    stage.classList.add("is-running");
    await waitForMotion(content.durationMs);
    button.hidden = false;
    button.classList.add("is-visible");
    button.focus({ preventScroll: true });
  }

  button.addEventListener("click", async () => {
    if (!running || button.disabled) return;
    button.disabled = true;
    stage.classList.add("is-expanding");
    await waitForMotion(content.durationMs);
    await onComplete();
  });

  return { start };
}
