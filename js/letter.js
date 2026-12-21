import { waitForMotion } from "./motion.js";

export function initializeLetterFlow({ content, audioController, onShowScene }) {
  const box = document.querySelector(".wooden-box");
  const openBox = document.querySelector("#open-box");
  const envelope = document.querySelector(".envelope-art");
  const openEnvelope = document.querySelector("#open-envelope");
  const letterTitle = document.querySelector("#letter-title");
  const letterBody = document.querySelector("#letter-body");
  const finishLetter = document.querySelector("#finish-letter");
  const status = document.querySelector("#experience-status");
  if (!box || !openBox || !envelope || !openEnvelope || !letterTitle || !letterBody || !finishLetter) {
    throw new Error("Estrutura da carta e dos elementos vintage incompleta.");
  }

  let boxStarted = false;
  let envelopeStarted = false;
  let endingStarted = false;
  letterTitle.textContent = content.title || "[Título da carta pendente]";
  letterBody.replaceChildren();
  (content.paragraphs ?? []).forEach((paragraph) => {
    const node = document.createElement("p");
    node.textContent = paragraph;
    letterBody.append(node);
  });

  openBox.addEventListener("click", async () => {
    if (boxStarted) return;
    boxStarted = true;
    openBox.disabled = true;
    box.classList.add("is-opening");
    await waitForMotion(4800);
    await onShowScene("envelope");
  });

  openEnvelope.addEventListener("click", async () => {
    if (envelopeStarted) return;
    envelopeStarted = true;
    openEnvelope.disabled = true;
    envelope.classList.add("is-opening");
    await waitForMotion(4450);
    await onShowScene("letter");
  });

  finishLetter.addEventListener("click", async () => {
    if (endingStarted) return;
    endingStarted = true;
    finishLetter.disabled = true;
    finishLetter.hidden = true;
    if (status) status.textContent = "";
    // Pausa temporária configurável: o tempo definitivo será definido pelo responsável.
    await waitForMotion(content.endingDelayMs ?? 8000);
    document.body.classList.add("is-ending");
    await onShowScene("ending", { retainPrevious: true });
    audioController.stop();
  });
}
