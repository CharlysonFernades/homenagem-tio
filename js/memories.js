export function initializeMemories({ items, onComplete }) {
  const section = document.querySelector('[data-scene="memories"]');
  const frame = document.querySelector("#memory-frame");
  const imageArea = document.querySelector("#memory-image-area");
  const title = document.querySelector("#memory-card-title");
  const caption = document.querySelector("#memory-card-caption");
  const position = document.querySelector("#memory-position");
  const previous = document.querySelector("#memory-previous");
  const next = document.querySelector("#memory-next");
  const finish = document.querySelector("#memory-finish");
  if (!section || !frame || !imageArea || !title || !caption || !position || !previous || !next || !finish) {
    throw new Error("Estrutura da galeria incompleta.");
  }
  if (!Array.isArray(items) || items.length === 0) throw new Error("A galeria precisa de ao menos um item configurado.");

  let index = 0;
  let pointerStart = null;
  let completed = false;

  function render() {
    const item = items[index];
    frame.classList.remove("is-changing");
    window.requestAnimationFrame(() => frame.classList.add("is-changing"));
    imageArea.replaceChildren();
    if (item.src?.trim()) {
      const image = document.createElement("img");
      image.src = item.src;
      image.alt = item.alt || item.title || "Fotografia de memória";
      image.loading = "eager";
      image.addEventListener("error", () => {
        imageArea.replaceChildren();
        imageArea.classList.add("is-placeholder");
        const placeholder = document.createElement("div");
        placeholder.className = "photo-placeholder";
        const label = document.createElement("span");
        label.textContent = "FOTOGRAFIA INDISPONÍVEL";
        const detail = document.createElement("small");
        detail.textContent = "Verifique o caminho do arquivo no conteúdo configurável.";
        placeholder.append(label, detail);
        imageArea.append(placeholder);
      }, { once: true });
      imageArea.append(image);
      imageArea.classList.remove("is-placeholder");
    } else {
      imageArea.classList.add("is-placeholder");
      const placeholder = document.createElement("div");
      placeholder.className = "photo-placeholder";
      placeholder.innerHTML = '<span class="photo-placeholder-symbol" aria-hidden="true">◇</span><span>FOTOGRAFIA PENDENTE</span><small>Arquivo a ser inserido pelo responsável</small>';
      imageArea.append(placeholder);
    }
    title.textContent = item.title || "[Título pendente]";
    caption.textContent = item.caption || "[Legenda pendente]";
    position.textContent = `${String(index + 1).padStart(2, "0")} / ${String(items.length).padStart(2, "0")}`;
    previous.disabled = index === 0;
    next.hidden = index === items.length - 1;
    finish.hidden = index !== items.length - 1;
    frame.setAttribute("aria-label", `Fotografia ${index + 1} de ${items.length}. Use as setas esquerda e direita para navegar.`);
  }

  function move(direction) {
    if (completed) return;
    const nextIndex = index + direction;
    if (nextIndex < 0 || nextIndex >= items.length) return;
    index = nextIndex;
    render();
  }

  previous.addEventListener("click", () => move(-1));
  next.addEventListener("click", () => move(1));
  finish.addEventListener("click", async () => {
    if (completed || index !== items.length - 1) return;
    completed = true;
    finish.disabled = true;
    await onComplete();
  });

  section.addEventListener("keydown", (event) => {
    if (event.altKey || event.ctrlKey || event.metaKey) return;
    if (event.key === "ArrowLeft") { event.preventDefault(); move(-1); }
    if (event.key === "ArrowRight") { event.preventDefault(); move(1); }
  });

  frame.addEventListener("pointerdown", (event) => {
    if (event.pointerType === "mouse") return;
    pointerStart = { x: event.clientX, y: event.clientY, id: event.pointerId };
  });
  frame.addEventListener("pointerup", (event) => {
    if (!pointerStart || pointerStart.id !== event.pointerId) return;
    const dx = event.clientX - pointerStart.x;
    const dy = event.clientY - pointerStart.y;
    pointerStart = null;
    if (Math.abs(dx) < 42 || Math.abs(dx) < Math.abs(dy) * 1.2) return;
    move(dx < 0 ? 1 : -1);
  });
  frame.addEventListener("pointercancel", () => { pointerStart = null; });

  render();
  return { render, currentIndex: () => index, length: items.length };
}
