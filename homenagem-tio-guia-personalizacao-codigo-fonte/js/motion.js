/** Durações narrativas: mantém o ritmo aprovado e respeita movimento reduzido. */
export function motionDuration(milliseconds) {
  const reduced = window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;
  return reduced ? Math.min(80, milliseconds) : milliseconds;
}

export function waitForMotion(milliseconds) {
  return new Promise((resolve) => window.setTimeout(resolve, motionDuration(milliseconds)));
}
