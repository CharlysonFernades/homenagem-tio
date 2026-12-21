/**
 * Controlador único de áudio. Recebe o único elemento <audio> do documento;
 * nunca cria elementos de áudio adicionais.
 */
export function createAudioController(audioElement, playlist) {
  if (!(audioElement instanceof HTMLAudioElement)) throw new TypeError("O elemento de áudio compartilhado não foi encontrado.");
  const tracks = Array.isArray(playlist) ? playlist : [];
  const listeners = new Set();
  let activeIndex = tracks.length ? 0 : -1;
  let lastError = "";

  const currentTrack = () => activeIndex >= 0 ? tracks[activeIndex] ?? null : null;
  const resolveLocalSource = (track) => {
    if (!track?.src?.trim()) return "";
    try {
      const base = new URL(document.baseURI);
      const source = new URL(track.src.trim(), base);
      if (source.origin !== base.origin || !["http:", "https:"].includes(source.protocol)) return "";
      return source.href;
    } catch {
      return "";
    }
  };
  const hasSource = (track) => Boolean(resolveLocalSource(track));
  const canPlay = () => hasSource(currentTrack());

  function snapshot() {
    return {
      tracks,
      availableTracks: tracks.map((track) => Boolean(resolveLocalSource(track))),
      activeIndex,
      track: currentTrack(),
      canPlay: canPlay(),
      playing: !audioElement.paused && !audioElement.ended,
      currentTime: Number.isFinite(audioElement.currentTime) ? audioElement.currentTime : 0,
      duration: Number.isFinite(audioElement.duration) ? audioElement.duration : 0,
      volume: audioElement.volume,
      error: lastError
    };
  }

  function notify() {
    const state = snapshot();
    listeners.forEach((listener) => listener(state));
  }

  function select(index, { load = true } = {}) {
    if (!Number.isInteger(index) || index < 0 || index >= tracks.length) return false;
    activeIndex = index;
    lastError = "";
    audioElement.pause();
    const track = currentTrack();
    const sourceUrl = resolveLocalSource(track);
    if (load && sourceUrl) {
      audioElement.src = sourceUrl;
      audioElement.load();
    } else if (load) {
      audioElement.removeAttribute("src");
      audioElement.load();
      if (track?.src?.trim()) lastError = "O caminho do arquivo de áudio deve ser local e válido.";
    }
    notify();
    return true;
  }

  function play() {
    if (!canPlay()) {
      lastError = "Arquivo de áudio ainda não configurado.";
      notify();
      return Promise.resolve(false);
    }
    const track = currentTrack();
    const sourceUrl = resolveLocalSource(track);
    if (!sourceUrl) {
      lastError = "O caminho do arquivo de áudio é inválido ou não é local.";
      notify();
      return Promise.resolve(false);
    }
    if (audioElement.src !== sourceUrl) {
      audioElement.src = sourceUrl;
      audioElement.load();
    }
    const result = audioElement.play();
    if (result?.then) {
      return result.then(() => { lastError = ""; notify(); return true; }).catch((error) => {
        lastError = error?.name === "NotAllowedError" ? "O navegador bloqueou a reprodução. Use o controle de reprodução." : "Não foi possível reproduzir este arquivo.";
        notify();
        return false;
      });
    }
    return Promise.resolve(true);
  }

  /** Chamado diretamente no primeiro clique da abertura para preservar a ativação do usuário. */
  function requestInitialPlayback() {
    if (activeIndex < 0 && tracks.length) activeIndex = 0;
    if (!canPlay()) {
      const start = Math.max(0, activeIndex);
      const firstConfigured = findPlayable(start, 1);
      const fallbackConfigured = firstConfigured < 0 ? findPlayable(start - 1, -1) : -1;
      const target = firstConfigured >= 0 ? firstConfigured : fallbackConfigured;
      if (target >= 0) select(target);
    }
    if (!canPlay()) {
      lastError = tracks.some((track) => track?.src?.trim())
        ? "O caminho do arquivo de áudio deve ser local e válido."
        : "A música será ativada quando os arquivos fornecidos forem cadastrados.";
      notify();
      return Promise.resolve(false);
    }
    return play();
  }

  function findPlayable(start, direction) {
    for (let index = start; index >= 0 && index < tracks.length; index += direction) {
      if (hasSource(tracks[index])) return index;
    }
    return -1;
  }

  async function move(direction, autoplay = true) {
    const start = activeIndex < 0 ? (direction > 0 ? 0 : tracks.length - 1) : activeIndex + direction;
    const target = findPlayable(start, direction);
    if (target < 0) {
      audioElement.pause();
      notify();
      return false;
    }
    select(target);
    return autoplay ? play() : true;
  }

  function pause() {
    audioElement.pause();
    notify();
  }

  function setVolume(value) {
    const volume = Math.min(1, Math.max(0, Number(value)));
    audioElement.volume = Number.isFinite(volume) ? volume : 0.7;
    notify();
  }

  function seek(percent) {
    if (!Number.isFinite(audioElement.duration) || audioElement.duration <= 0) return;
    audioElement.currentTime = Math.max(0, Math.min(100, Number(percent))) / 100 * audioElement.duration;
    notify();
  }

  function stop() {
    audioElement.pause();
    try { audioElement.currentTime = 0; } catch { /* mídia ainda não carregada */ }
    notify();
  }

  function subscribe(listener) {
    listeners.add(listener);
    listener(snapshot());
    return () => listeners.delete(listener);
  }

  ["play", "pause", "timeupdate", "durationchange", "ended", "volumechange", "loadedmetadata", "error"].forEach((eventName) => {
    audioElement.addEventListener(eventName, () => {
      if (eventName === "ended") move(1, true);
      if (eventName === "error") lastError = "O arquivo de áudio não pôde ser carregado.";
      notify();
    });
  });

  if (activeIndex >= 0) select(activeIndex);
  audioElement.volume = 0.7;
  return { snapshot, subscribe, select, play, pause, move, setVolume, seek, stop, requestInitialPlayback };
}
