import { motionDuration } from "./motion.js";

export function initializeOpening({ content, audioController, onContinue }) {
  const message = document.querySelector("#opening-title");
  const button = document.querySelector("#opening-continue");
  if (!message || !button) throw new Error("Estrutura da abertura incompleta.");

  message.textContent = content.message;
  message.style.animationDuration = `${content.fadeDurationMs}ms`;
  button.textContent = content.buttonLabel;
  const waitMs = motionDuration(content.fadeDurationMs + content.buttonDelayMs);
  window.setTimeout(() => button.classList.add("is-visible"), waitMs);

  let started = false;
  button.addEventListener("click", async () => {
    if (started) return;
    started = true;
    button.disabled = true;
    // A tentativa de áudio ocorre diretamente no gesto válido do usuário.
    audioController.requestInitialPlayback();
    await onContinue();
  });
}
