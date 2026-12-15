import { useSyncExternalStore } from 'react';

/**
 * Чем показаны закрытые папки на столе (T-39): `model` — моделью на 3D-столе, `code` — по-старому,
 * гранями ровного цвета (`room/decor.ts`: нет карт или нет видеокарты), `wait` — ещё узнаём (тогда
 * их не рисует никто: папка не мигает нарисованной перед тем, как лечь моделью). Знает 3D-стол,
 * спрашивает кадр комнаты.
 */
export type PileLook = 'wait' | 'model' | 'code';

let look: PileLook = 'wait';
const subs = new Set<() => void>();

export function setPileLook(next: PileLook): void {
  if (next === look) return;
  look = next;
  for (const fn of subs) fn();
}

const subscribe = (fn: () => void) => {
  subs.add(fn);
  return () => {
    subs.delete(fn);
  };
};

export const usePileLook = (): PileLook => useSyncExternalStore(subscribe, () => look);
