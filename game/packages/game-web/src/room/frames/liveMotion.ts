import { useEffect, useRef, useState } from 'react';
import { reducedMotion } from '../../motion.ts';
import { PHONE_KEYS, type PhoneKey } from './live.ts';

/**
 * Ход живых частей телефона (T-36; времена — из демо, `DESK_ROOM_TASK.md`, раздел 4): трубка
 * снимается и ложится за 260 мс и ещё по 2,2 мс на миллиметр подъёма; кнопка — 200 мс (вниз за 70,
 * вверх за 130). «Уменьшить движение» — без хода: трубка сразу на месте, кнопка утоплена, пока нажата.
 */

/** Подъём трубки в демо, м (по двум осям), если в `live.json` его нет. */
export const HANDSET_LIFT: readonly [number, number] = [0.012, 0.012];

/** Сколько идёт трубка, мс: `part` — какая часть полного хода (0…1). */
export const handsetMs = (part = 1, lift: readonly [number, number] = HANDSET_LIFT) =>
  260 + Math.hypot(lift[0], lift[1]) * Math.abs(part) * 2200;

/** Нажатие кнопки, мс. */
export const PRESS_MS = 200;
/** Насколько утоплена кнопка через `ms` после нажатия: 0…1…0. */
export function pressDepth(ms: number): number {
  const t = ms / PRESS_MS;
  if (t <= 0 || t >= 1) return 0;
  return t < 0.35 ? t / 0.35 : 1 - (t - 0.35) / 0.65;
}

const isKey = (k: string | null): k is PhoneKey =>
  !!k && (PHONE_KEYS as readonly string[]).includes(k);

/** Трубка: 0 — лежит, 1 — снята; между ними идёт ровно по времени (кадры листа сняты с плавным ходом). */
export function useHandset(offHook: boolean, lift?: readonly [number, number]): number {
  const [hs, setHs] = useState(offHook ? 1 : 0);
  const at = useRef(hs);
  at.current = hs;
  // biome-ignore lint/correctness/useExhaustiveDependencies: lift — постоянная из описания кадров
  useEffect(() => {
    const to = offHook ? 1 : 0;
    const from = at.current;
    if (from === to) return;
    if (reducedMotion()) {
      setHs(to);
      return;
    }
    const dur = handsetMs(to - from, lift);
    const start = performance.now();
    let raf = 0;
    const frame = (now: number) => {
      const t = Math.min(1, Math.max(0, (now - start) / dur));
      setHs(from + (to - from) * t);
      if (t < 1) raf = requestAnimationFrame(frame);
    };
    raf = requestAnimationFrame(frame);
    return () => cancelAnimationFrame(raf);
  }, [offHook]);
  return hs;
}

/**
 * Утопленные кнопки: `pressed` — какая нажата сейчас, `no` — номер нажатия (та же кнопка дважды
 * подряд — два хода).
 */
export function usePress(pressed: string | null, no: number): Partial<Record<PhoneKey, number>> {
  const [depth, setDepth] = useState<Partial<Record<PhoneKey, number>>>({});
  const started = useRef(new Map<PhoneKey, number>());
  const raf = useRef(0);
  // biome-ignore lint/correctness/useExhaustiveDependencies: no — новое нажатие той же кнопки
  useEffect(() => {
    if (reducedMotion()) {
      setDepth(isKey(pressed) ? { [pressed]: 1 } : {});
      return;
    }
    if (!isKey(pressed)) return;
    started.current.set(pressed, performance.now());
    if (raf.current) return;
    const frame = (now: number) => {
      const next: Partial<Record<PhoneKey, number>> = {};
      for (const [k, t0] of started.current) {
        if (now - t0 >= PRESS_MS) started.current.delete(k);
        else next[k] = pressDepth(now - t0);
      }
      setDepth(next);
      raf.current = started.current.size ? requestAnimationFrame(frame) : 0;
    };
    raf.current = requestAnimationFrame(frame);
  }, [pressed, no]);
  useEffect(() => () => cancelAnimationFrame(raf.current), []);
  return depth;
}
