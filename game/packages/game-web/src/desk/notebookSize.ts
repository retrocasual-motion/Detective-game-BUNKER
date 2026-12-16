/**
 * Размер почерка в блокноте (CT-A, T-41): три ступени, настройка игрока — как «мышь или тачпад»
 * (`input.ts`), хранится в `localStorage` и переживает перезапуск. Строки бумаги не меняются —
 * меняется только почерк, запись перетекает по страницам.
 */
import { useSyncExternalStore } from 'react';
import { SIZE_DEFAULT, SIZES } from './notebookPages.ts';

const KEY = 'bunker.notebookSize';

let size: number | null = null;
const listeners = new Set<() => void>();

const clamp = (n: number) => Math.min(SIZES.length - 1, Math.max(0, Math.round(n)));

function read(): number {
  try {
    const saved = localStorage.getItem(KEY);
    if (saved !== null && /^\d$/.test(saved)) return clamp(Number(saved));
  } catch {
    // Хранилище недоступно — обычный размер.
  }
  return SIZE_DEFAULT;
}

/** Ступень почерка: 0 — мелкий, 1 — обычный, 2 — крупный. */
export function notebookSize(): number {
  size ??= read();
  return size;
}

export function setNotebookSize(n: number): void {
  const next = clamp(n);
  if (next === notebookSize()) return;
  size = next;
  try {
    localStorage.setItem(KEY, String(next));
  } catch {
    // Хранилище недоступно — до перезагрузки.
  }
  for (const f of listeners) f();
}

export const useNotebookSize = (): number =>
  useSyncExternalStore(
    (f) => {
      listeners.add(f);
      return () => listeners.delete(f);
    },
    notebookSize,
    () => SIZE_DEFAULT,
  );
