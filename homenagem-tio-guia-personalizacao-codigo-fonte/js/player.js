import { waitForMotion } from "./motion.js";

function formatTime(seconds) {
  if (!Number.isFinite(seconds) || seconds < 0) return "0:00";
  const minutes = Math.floor(seconds / 60);
  const remainder = Math.floor(seconds % 60).toString().padStart(2, "0");
  return `${minutes}:${remainder}`;
}

export function initializePlayer(audioController, playlist) {
  const elements = {
    title: document.querySelector("#player-track-title"),
    artist: document.querySelector("#player-track-artist"),
    cover: document.querySelector("#player-cover-image"),
    coverPlaceholder: document.querySelector("#player-cover-placeholder"),
    previous: document.querySelector("#player-prev"),
    play: document.querySelector("#player-play"),
    next: document.querySelector("#player-next"),
    expand: document.querySelector("#player-expand"),
    close: document.querySelector("#player-close"),
    panel: document.querySelector("#player-panel"),
    status: document.querySelector("#player-status"),
    current: document.querySelector("#player-current-time"),
    duration: document.querySelector("#player-duration"),
    progress: document.querySelector("#player-progress"),
    volume: document.querySelector("#player-volume"),
    list: document.querySelector("#player-playlist")
  };
  if (Object.values(elements).some((element) => !element)) throw new Error("Estrutura do player incompleta.");

  elements.cover.addEventListener("error", () => {
    elements.cover.hidden = true;
    elements.coverPlaceholder.hidden = false;
  });

  let lastTrigger = elements.expand;
  let panelState = "closed";
  let panelMotionToken = 0;
  function render(state) {
    const track = state.track;
    elements.title.textContent = track?.title || "[Faixa pendente]";
    elements.artist.textContent = track?.artist || "[Artista pendente]";
    if (track?.cover?.trim()) {
      if (elements.cover.getAttribute("src") !== track.cover) elements.cover.src = track.cover;
      elements.cover.hidden = false;
      if (elements.cover.complete && elements.cover.naturalWidth === 0) {
        elements.cover.hidden = true;
        elements.coverPlaceholder.hidden = false;
      } else {
        elements.coverPlaceholder.hidden = true;
      }
    } else {
      elements.cover.removeAttribute("src");
      elements.cover.hidden = true;
      elements.coverPlaceholder.hidden = false;
    }
    elements.previous.disabled = !state.availableTracks.some((available, index) => index < state.activeIndex && available);
    elements.next.disabled = !state.availableTracks.some((available, index) => index > state.activeIndex && available);
    elements.play.disabled = !state.canPlay;
    elements.play.textContent = state.playing ? "Ⅱ" : "▶";
    elements.play.setAttribute("aria-label", state.playing ? "Pausar" : "Reproduzir");
    elements.current.textContent = formatTime(state.currentTime);
    elements.duration.textContent = formatTime(state.duration);
    elements.progress.disabled = !(state.duration > 0);
    elements.progress.value = state.duration > 0 ? String(state.currentTime / state.duration * 100) : "0";
    elements.volume.value = String(state.volume);
    elements.status.textContent = state.error || (state.canPlay ? (state.playing ? "Reproduzindo" : "Pronto para reproduzir") : "Arquivos de áudio ainda não fornecidos.");

    elements.list.replaceChildren();
    playlist.forEach((item, index) => {
      const listItem = document.createElement("li");
      const button = document.createElement("button");
      button.type = "button";
      button.className = "playlist-item";
      button.setAttribute("aria-current", index === state.activeIndex ? "true" : "false");
      const number = document.createElement("span");
      number.className = "playlist-number";
      number.textContent = String(index + 1).padStart(2, "0");
      const text = document.createElement("span");
      text.className = "playlist-track-copy";
      const title = document.createElement("strong");
      title.textContent = item.title || "[Faixa pendente]";
      const artist = document.createElement("small");
      artist.textContent = item.artist || "[Artista pendente]";
      text.append(title, artist);
      const stateLabel = document.createElement("span");
      stateLabel.className = "playlist-item-state";
      stateLabel.textContent = state.availableTracks[index]
        ? (index === state.activeIndex && state.playing ? "TOCANDO" : "DISPONÍVEL")
        : (item.src?.trim() ? "CAMINHO INVÁLIDO" : "PENDENTE");
      button.append(number, text, stateLabel);
      button.addEventListener("click", () => {
        audioController.select(index);
        audioController.play();
      });
      listItem.append(button);
      elements.list.append(listItem);
    });
  }

  elements.play.addEventListener("click", () => {
    const state = audioController.snapshot();
    if (state.playing) audioController.pause();
    else audioController.play();
  });
  elements.previous.addEventListener("click", () => audioController.move(-1));
  elements.next.addEventListener("click", () => audioController.move(1));
  elements.volume.addEventListener("input", () => audioController.setVolume(elements.volume.value));
  elements.progress.addEventListener("input", () => audioController.seek(elements.progress.value));

  function openPanel() {
    if (panelState === "open" || panelState === "opening") return;
    const token = ++panelMotionToken;
    panelState = "opening";
    lastTrigger = elements.expand;
    elements.panel.hidden = false;
    elements.panel.setAttribute("aria-hidden", "false");
    elements.panel.classList.remove("is-closing");
    document.body.classList.add("player-panel-open");
    elements.expand.setAttribute("aria-expanded", "true");
    window.requestAnimationFrame(() => {
      if (token !== panelMotionToken) return;
      elements.panel.classList.add("is-open");
      panelState = "open";
    });
    elements.close.focus({ preventScroll: true });
  }
  async function closePanel({ restoreFocus = true } = {}) {
    if (panelState === "closed" || panelState === "closing") return;
    const token = ++panelMotionToken;
    panelState = "closing";
    elements.panel.setAttribute("aria-hidden", "true");
    elements.panel.classList.remove("is-open");
    elements.panel.classList.add("is-closing");
    document.body.classList.remove("player-panel-open");
    elements.expand.setAttribute("aria-expanded", "false");
    if (restoreFocus) lastTrigger.focus({ preventScroll: true });
    await waitForMotion(580);
    if (token !== panelMotionToken) return;
    elements.panel.hidden = true;
    elements.panel.classList.remove("is-closing");
    panelState = "closed";
  }
  elements.expand.addEventListener("click", () => {
    if (panelState === "closed" || panelState === "closing") openPanel();
    else closePanel({ restoreFocus: false });
  });
  elements.close.addEventListener("click", () => closePanel());
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && panelState !== "closed") closePanel();
  });

  audioController.subscribe(render);
  return { close: closePanel };
}
