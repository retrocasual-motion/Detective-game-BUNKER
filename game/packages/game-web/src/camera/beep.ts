/**
 * Писк кнопок камеры (Settings → Mute: Off) — Web Audio, без файлов: короткий высокий тон, как у
 * компактных камер 2009 года. По умолчанию «Mute: On» — камера молчит.
 */
let ctx: AudioContext | null = null;
let beeps = 0;

export function beep(): void {
  beeps += 1;
  // Сколько раз пискнула — отметкой на странице (для автотестов; звук они не слышат).
  if (typeof document !== 'undefined') document.documentElement.dataset.cameraBeeps = String(beeps);
  const Ctx =
    typeof window === 'undefined'
      ? undefined
      : (window.AudioContext ??
        (window as unknown as { webkitAudioContext?: typeof AudioContext }).webkitAudioContext);
  if (!Ctx) return;
  try {
    ctx ??= new Ctx();
    if (ctx.state === 'suspended') void ctx.resume().catch(() => undefined);
    const a = ctx;
    const o = a.createOscillator();
    const g = a.createGain();
    o.type = 'square';
    o.frequency.value = 2400;
    g.gain.setValueAtTime(0.025, a.currentTime);
    g.gain.exponentialRampToValueAtTime(0.0005, a.currentTime + 0.07);
    o.connect(g);
    g.connect(a.destination);
    o.start();
    o.stop(a.currentTime + 0.08);
    o.onended = () => g.disconnect();
  } catch {
    // Звук недоступен — камера просто молчит.
  }
}
