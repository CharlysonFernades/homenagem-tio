import { experienceContent } from "./content.js";
import { createAudioController } from "./audio.js";
import { createSceneController } from "./scenes.js";
import { initializeOpening } from "./opening.js";
import { initializeTunnel } from "./tunnel.js";
import { initializeMemories } from "./memories.js";
import { initializePlayer } from "./player.js";
import { initializeLetterFlow } from "./letter.js";

function reportError(error) {
  console.error("Falha na experiência memorial:", error);
  const status = document.querySelector("#experience-status");
  if (status) status.textContent = "Ocorreu um problema ao preparar esta cena. Atualize a página ou consulte o responsável.";
  document.documentElement.dataset.experienceError = "true";
}

async function initializeExperience() {
  const sceneController = createSceneController();
  const audioElement = document.querySelector("#shared-audio");
  if (document.querySelectorAll("audio").length !== 1) throw new Error("A experiência deve conter exatamente um elemento de áudio.");
  const audioController = createAudioController(audioElement, experienceContent.playlist);
  initializePlayer(audioController, experienceContent.playlist);

  const tunnel = initializeTunnel({
    content: experienceContent.tunnel,
    onComplete: async () => {
      await sceneController.show("memories");
    }
  });

  initializeMemories({
    items: experienceContent.memories,
    onComplete: async () => sceneController.show("keepsake")
  });

  initializeLetterFlow({
    content: experienceContent.letter,
    audioController,
    onShowScene: (name, options) => sceneController.show(name, options)
  });

  initializeOpening({
    content: experienceContent.opening,
    audioController,
    onContinue: async () => {
      await sceneController.show("tunnel");
      await tunnel.start();
    }
  });

  document.documentElement.dataset.currentScene = "opening";
  document.documentElement.dataset.foundationReady = "true";
  document.documentElement.dataset.experienceReady = "true";
}

initializeExperience().catch(reportError);
window.addEventListener("unhandledrejection", (event) => reportError(event.reason));
