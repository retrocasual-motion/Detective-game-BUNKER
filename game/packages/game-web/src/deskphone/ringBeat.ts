/**
 * Такт входящего звонка (ART-118, RG-D; CALL_SIGNAL_TASK) — один на звук и на свет: звон и пауза.
 * Звук (`tones.ts`, `bell`) и свет (лампа вызова на телефоне, красный отсвет у края экрана, дрожь
 * трубки) считают от одного начала — `ringFrom` в `useCall`. Сменится звук — такт меняется здесь.
 */
export const BELL = { on: 1500, off: 2500 } as const;
const PERIOD = BELL.on + BELL.off;
/** Вспышка: нарастает, держится до конца звона, гаснет, мс. */
export const RING_RISE_MS = 150;
export const RING_FALL_MS = 400;

/** Дрожь трубки на рычаге, пока звенит, — на пробу (автор посмотрит; не понравится — `false`). */
export const RING_SHAKE = true;
/** Сколько раз в секунду дрожит трубка. */
export const SHAKE_HZ = 12;

/** Сила света лампы вызова через `ms` после начала звонка: 0…1. */
export function ringLevel(ms: number): number {
  if (!(ms >= 0)) return 0;
  const t = ms % PERIOD;
  if (t < BELL.on) return Math.min(1, t / RING_RISE_MS);
  return Math.max(0, 1 - (t - BELL.on) / RING_FALL_MS);
}

/** Звенит ли в этот момент (иначе — пауза). */
export const ringSounds = (ms: number) => ms >= 0 && ms % PERIOD < BELL.on;

/** Насколько трубка приподнята дрожью через `ms` после начала звонка: 0…1; в паузе — 0. */
export function ringShake(ms: number): number {
  if (!RING_SHAKE || !ringSounds(ms)) return 0;
  return 0.5 - 0.5 * Math.cos((2 * Math.PI * SHAKE_HZ * (ms % PERIOD)) / 1000);
}

/** Через сколько мс свет изменится снова: 0 — меняется прямо сейчас (вести по кадрам). */
export function nextChange(ms: number, shake: boolean): number {
  const t = ms % PERIOD;
  if (t < BELL.on) return shake || t < RING_RISE_MS ? 0 : BELL.on - t;
  return t < BELL.on + RING_FALL_MS ? 0 : PERIOD - t;
}
