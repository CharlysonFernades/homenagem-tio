import assert from "node:assert/strict";

class MockAudioElement extends EventTarget {
  constructor() {
    super();
    this.paused = true;
    this.ended = false;
    this.currentTime = 0;
    this.duration = 120;
    this.volume = 1;
    this.src = "";
    this.loadCount = 0;
    this.playCount = 0;
    this.pauseCount = 0;
    this.rejectPlayback = false;
  }
  load() { this.loadCount += 1; }
  removeAttribute(name) { if (name === "src") this.src = ""; }
  play() {
    this.playCount += 1;
    if (this.rejectPlayback) {
      const error = new Error("Playback blocked by mock browser policy");
      error.name = "NotAllowedError";
      return Promise.reject(error);
    }
    this.paused = false;
    this.ended = false;
    this.dispatchEvent(new Event("play"));
    return Promise.resolve();
  }
  pause() {
    this.pauseCount += 1;
    this.paused = true;
    this.dispatchEvent(new Event("pause"));
  }
}

globalThis.HTMLAudioElement = MockAudioElement;
globalThis.document = { baseURI: "http://127.0.0.1:8000/" };
const { createAudioController } = await import("../js/audio.js");

const playlist = [
  { id: "test-01", title: "[Faixa de teste]", artist: "[Artista de teste]", src: "assets/music/test-01.wav", cover: "" },
  { id: "test-02", title: "[Faixa de teste]", artist: "[Artista de teste]", src: "assets/music/test-02.wav", cover: "" }
];
const audioElement = new MockAudioElement();
const controller = createAudioController(audioElement, playlist);
assert.equal(audioElement instanceof HTMLAudioElement, true);
assert.equal(controller.snapshot().activeIndex, 0);

const initialResult = await controller.requestInitialPlayback();
assert.equal(initialResult, true);
assert.equal(audioElement.playCount, 1);
assert.equal(audioElement.src, "http://127.0.0.1:8000/assets/music/test-01.wav");

controller.setVolume(0.35);
assert.equal(audioElement.volume, 0.35);
audioElement.currentTime = 20;
controller.seek(50);
assert.equal(audioElement.currentTime, 60);

await controller.move(1, true);
assert.equal(controller.snapshot().activeIndex, 1);
assert.equal(audioElement.src, "http://127.0.0.1:8000/assets/music/test-02.wav");
assert.equal(audioElement.playCount, 2);

audioElement.dispatchEvent(new Event("ended"));
await new Promise((resolve) => setTimeout(resolve, 0));
assert.equal(audioElement.paused, true, "does not loop when there is no next track");
controller.stop();
assert.equal(audioElement.paused, true);
assert.equal(audioElement.currentTime, 0);

const autoNextAudio = new MockAudioElement();
const autoNextController = createAudioController(autoNextAudio, [
  { id: "auto-01", src: "assets/music/one.wav", title: "[Faixa de teste]", artist: "[Artista de teste]" },
  { id: "auto-02", src: "assets/music/two.wav", title: "[Faixa de teste]", artist: "[Artista de teste]" },
  { id: "auto-pending", src: "", title: "[Pendente]", artist: "[Pendente]" }
]);
assert.equal(await autoNextController.requestInitialPlayback(), true);
autoNextAudio.dispatchEvent(new Event("ended"));
await new Promise((resolve) => setTimeout(resolve, 0));
assert.equal(autoNextController.snapshot().activeIndex, 1, "ended advances to the next configured track");
assert.equal(autoNextAudio.paused, false, "the next configured track starts automatically");
assert.equal(autoNextAudio.playCount, 2);
autoNextAudio.dispatchEvent(new Event("ended"));
await new Promise((resolve) => setTimeout(resolve, 0));
assert.equal(autoNextController.snapshot().activeIndex, 1, "no loop when no further configured track exists");
assert.equal(autoNextAudio.paused, true);

const blockedAudio = new MockAudioElement();
blockedAudio.rejectPlayback = true;
const blockedController = createAudioController(blockedAudio, playlist);
const blockedResult = await blockedController.requestInitialPlayback();
assert.equal(blockedResult, false);
assert.match(blockedController.snapshot().error, /bloqueou a reprodução/i);


const skippedEmptyAudio = new MockAudioElement();
const skippedEmptyController = createAudioController(skippedEmptyAudio, [
  { id: "pending-first", src: "", title: "[Pendente]", artist: "[Pendente]" },
  { id: "configured-second", src: "assets/music/test-02.wav", title: "[Faixa de teste]", artist: "[Artista de teste]" }
]);
const skippedEmptyResult = await skippedEmptyController.requestInitialPlayback();
assert.equal(skippedEmptyResult, true, "initial gesture skips an unconfigured first slot when a later track exists");
assert.equal(skippedEmptyController.snapshot().activeIndex, 1);
assert.equal(skippedEmptyAudio.src, "http://127.0.0.1:8000/assets/music/test-02.wav");
assert.equal(skippedEmptyAudio.loadCount, 2, "one initial reset and one selected source load; no duplicate load");
assert.equal(skippedEmptyAudio.playCount, 1);


const fallbackEarlierAudio = new MockAudioElement();
const fallbackEarlierController = createAudioController(fallbackEarlierAudio, [
  { id: "configured-first", src: "assets/music/test-01.wav", title: "[Faixa de teste]", artist: "[Artista de teste]" },
  { id: "pending-second", src: "", title: "[Pendente]", artist: "[Pendente]" }
]);
fallbackEarlierController.select(1);
const fallbackEarlierResult = await fallbackEarlierController.requestInitialPlayback();
assert.equal(fallbackEarlierResult, true, "initial gesture falls back to a configured earlier track when selected slot is empty");
assert.equal(fallbackEarlierController.snapshot().activeIndex, 0);
assert.equal(fallbackEarlierAudio.playCount, 1);


const remoteAudio = new MockAudioElement();
const remoteController = createAudioController(remoteAudio, [
  { id: "remote", src: "https://example.invalid/track.mp3", title: "[Pendente]", artist: "[Pendente]" }
]);
assert.equal(remoteController.snapshot().canPlay, false, "remote audio URL is not treated as a local authorized asset");
assert.equal(remoteController.snapshot().availableTracks[0], false);
assert.equal(await remoteController.requestInitialPlayback(), false);
assert.equal(remoteAudio.playCount, 0);

const emptyAudio = new MockAudioElement();
const emptyController = createAudioController(emptyAudio, [{ id: "pending", src: "", title: "[Pendente]", artist: "[Pendente]" }]);
const emptyResult = await emptyController.requestInitialPlayback();
assert.equal(emptyResult, false);
assert.equal(emptyAudio.playCount, 0);

console.log("PASS shared audio controller mock tests: initial gesture, source selection, volume, seek, automatic ended-to-next, ended/no-loop, stop, autoplay rejection missing assets skipping unconfigured slots and rejecting remote media sources");
console.log("NOTE this is a unit mock; it does not prove real browser playback or actual audio file decoding.");
